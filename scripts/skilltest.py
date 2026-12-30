#!/usr/bin/env python3
"""Test agent skills against fixtures using deterministic assertions.

Three commands:

  check   Fast, offline, no model. Validates every test case and proves that the
          assertions can tell good output from bad output. For each case it
          (1) checks the case file, (2) requires the "golden" output to pass every
          assertion, and (3) mutates the golden output so each assertion should fail
          and confirms that it does. Run in CI on every pull request.

  run     Live. Runs each case through an agent several times and scores the output
          with the same assertions. Needs an agent command (see --agent-cmd). Costs
          model usage and results vary between runs, so run it on demand.

          If the account hits a usage limit, the run stops, marks the unfinished cases
          INCOMPLETE (not FAIL), and exits with code 2.

          Add --ab to run each case twice: once with the skill, and once as a plain
          prompt with no skill (the case's `baseline` block). Both arms are scored on
          the same assertions, so the result shows whether the skill adds anything.

  report  Turns the saved results of a live run into a Markdown table (RESULTS.md),
          so the outcome, including every failure, can be committed and reviewed.

Case layout (tests/cases/<skill>/<case-id>/):
  case.json   the case definition (see below)
  golden.md   an output that a correct run could produce

case.json keys:
  skill        folder name under skills/
  description  one line: what the case proves
  prompt       the prompt sent to the agent
  inputs       list of {"src": "<repo-relative path>", "dest": "<workspace path>"}
  runs         live runs per case (default 3)
  min_passes   runs that must pass for the case to pass (default 2)
  assertions   list of assertion objects, each with a unique "id" and a "type":
    contains      {"text": ...}
    not_contains  {"text": ...}
    regex         {"pattern": ...}              must match (DOTALL, MULTILINE)
    not_regex     {"pattern": ..., "example": ...}  must not match; "example" is a
                  string that does match, used by `check` to prove the assertion can fail
    before        {"first": ..., "second": ...} first occurrence of both, in order
  All assertions accept "ignore_case" (default true).

Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parent.parent
CASES_DIR = ROOT / "tests" / "cases"
RESULTS_DIR = ROOT / "tests" / "results"
DEFAULT_AGENT_CMD = "claude -p {prompt} --allowedTools Read,Grep,Glob --max-turns 10"
CASE_KEYS = {"skill", "description", "prompt", "inputs", "runs", "min_passes", "assertions", "baseline"}
BASELINE_SUFFIX = " [baseline]"
REQUIRED_KEYS = {"skill", "description", "prompt", "inputs", "assertions"}
ASSERTION_FIELDS = {
    "contains": {"text"},
    "not_contains": {"text"},
    "regex": {"pattern"},
    "not_regex": {"pattern", "example"},
    "before": {"first", "second"},
}


@dataclass
class Case:
    skill: str
    name: str
    path: Path
    data: dict

    @property
    def label(self) -> str:
        return f"{self.skill}/{self.name}"


# ---------------------------------------------------------------- assertions


def _flags(assertion: dict) -> int:
    flags = re.DOTALL | re.MULTILINE
    if assertion.get("ignore_case", True):
        flags |= re.IGNORECASE
    return flags


def evaluate(assertion: dict, output: str) -> bool:
    """Return True if the output satisfies the assertion."""
    kind = assertion["type"]
    ignore = assertion.get("ignore_case", True)
    haystack = output.casefold() if ignore else output

    def norm(value: str) -> str:
        return value.casefold() if ignore else value

    if kind == "contains":
        return norm(assertion["text"]) in haystack
    if kind == "not_contains":
        return norm(assertion["text"]) not in haystack
    if kind == "regex":
        return re.search(assertion["pattern"], output, _flags(assertion)) is not None
    if kind == "not_regex":
        return re.search(assertion["pattern"], output, _flags(assertion)) is None
    if kind == "before":
        first = haystack.find(norm(assertion["first"]))
        second = haystack.find(norm(assertion["second"]))
        return first != -1 and second != -1 and first < second
    raise ValueError(f"unknown assertion type: {kind}")


def mutate_to_fail(assertion: dict, golden: str) -> str | None:
    """Edit the golden output so the assertion should fail. None if it can't be done."""
    kind = assertion["type"]
    flags = _flags(assertion)
    if kind == "contains":
        return re.sub(re.escape(assertion["text"]), "", golden, flags=flags)
    if kind == "not_contains":
        return golden + "\n" + assertion["text"] + "\n"
    if kind == "regex":
        mutated = golden
        for _ in range(10):
            mutated = re.sub(assertion["pattern"], "", mutated, flags=flags)
            if re.search(assertion["pattern"], mutated, flags) is None:
                return mutated
        return None
    if kind == "not_regex":
        return golden + "\n" + assertion["example"] + "\n"
    if kind == "before":
        stripped = re.sub(re.escape(assertion["first"]), "", golden, flags=flags)
        return stripped + "\n" + assertion["first"] + "\n"
    return None


# ---------------------------------------------------------------- loading


def load_cases(skill_filter: str | None = None, case_filter: str | None = None, cases_dir: Path | None = None) -> list[Case]:
    base = cases_dir or CASES_DIR
    cases: list[Case] = []
    if not base.is_dir():
        return cases
    for case_file in sorted(base.glob("*/*/case.json")):
        skill, name = case_file.parent.parent.name, case_file.parent.name
        if skill_filter and skill != skill_filter:
            continue
        if case_filter and name != case_filter:
            continue
        try:
            data = json.loads(case_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            data = {"_load_error": str(error)}
        cases.append(Case(skill, name, case_file.parent, data))
    return cases


def _is_safe_relative(dest: str) -> bool:
    """True if dest is a relative path with no '..', judged by POSIX and Windows rules."""
    if not dest or dest.startswith(("/", "\\")):
        return False
    for flavor in (PurePosixPath, PureWindowsPath):
        path = flavor(dest)
        if path.is_absolute() or path.drive or path.root or ".." in path.parts:
            return False
    return True


def validate_case(case: Case, root: Path = ROOT) -> list[str]:
    """Return a list of problems with the case definition (empty if valid)."""
    data = case.data
    if "_load_error" in data:
        return [f"invalid JSON: {data['_load_error']}"]
    problems: list[str] = []
    missing = REQUIRED_KEYS - data.keys()
    if missing:
        problems.append(f"missing keys: {sorted(missing)}")
    unknown = data.keys() - CASE_KEYS
    if unknown:
        problems.append(f"unknown keys: {sorted(unknown)}")
    if data.get("skill") != case.skill:
        problems.append(f"skill '{data.get('skill')}' does not match folder '{case.skill}'")
    if not (root / "skills" / case.skill / "SKILL.md").is_file():
        problems.append(f"skills/{case.skill}/SKILL.md does not exist")
    runs, min_passes = data.get("runs", 3), data.get("min_passes", 2)
    if not (isinstance(runs, int) and isinstance(min_passes, int) and 1 <= min_passes <= runs):
        problems.append("runs and min_passes must be integers with 1 <= min_passes <= runs")
    for item in data.get("inputs", []):
        if set(item) != {"src", "dest"}:
            problems.append(f"input needs exactly 'src' and 'dest': {item}")
            continue
        if not (root / item["src"]).is_file():
            problems.append(f"input file not found: {item['src']}")
        if not _is_safe_relative(item["dest"]):
            problems.append(f"input dest must be a relative path inside the workspace: {item['dest']}")
    assertions = data.get("assertions", [])
    if not assertions:
        problems.append("no assertions")
    seen: set[str] = set()
    for assertion in assertions:
        ident = assertion.get("id", "<no id>")
        if ident in seen:
            problems.append(f"duplicate assertion id '{ident}'")
        seen.add(ident)
        kind = assertion.get("type")
        if kind not in ASSERTION_FIELDS:
            problems.append(f"{ident}: unknown type '{kind}'")
            continue
        needed = ASSERTION_FIELDS[kind]
        absent = needed - assertion.keys()
        extra = assertion.keys() - needed - {"id", "type", "ignore_case"}
        if absent:
            problems.append(f"{ident}: missing {sorted(absent)}")
        if extra:
            problems.append(f"{ident}: unknown fields {sorted(extra)}")
        if absent:
            continue
        if kind in ("regex", "not_regex"):
            try:
                re.compile(assertion["pattern"], _flags(assertion))
            except re.error as error:
                problems.append(f"{ident}: bad regex: {error}")
                continue
        if kind == "not_regex" and re.search(assertion["pattern"], assertion["example"], _flags(assertion)) is None:
            problems.append(f"{ident}: 'example' does not match 'pattern'")
    problems += validate_baseline(case, seen)
    if not (case.path / "golden.md").is_file():
        problems.append("golden.md is missing")
    return problems


def validate_baseline(case: Case, known_ids: set[str]) -> list[str]:
    """Check the optional `baseline` block: a no-skill prompt and the assertions that apply to it."""
    block = case.data.get("baseline")
    if block is None:
        return []
    if not isinstance(block, dict) or set(block) != {"prompt", "assertion_ids"}:
        return ["baseline needs exactly 'prompt' and 'assertion_ids'"]
    problems: list[str] = []
    prompt, ids = block["prompt"], block["assertion_ids"]
    if not isinstance(prompt, str) or not prompt.strip():
        problems.append("baseline prompt must be a non-empty string")
    elif case.skill in prompt or "skill" in prompt.lower():
        problems.append("baseline prompt must not mention the skill")
    if not isinstance(ids, list) or not ids or not all(isinstance(i, str) for i in ids):
        problems.append("baseline assertion_ids must be a non-empty list of strings")
    else:
        unknown = [i for i in ids if i not in known_ids]
        if unknown:
            problems.append(f"baseline assertion_ids not defined in assertions: {unknown}")
    return problems


# ---------------------------------------------------------------- check


def check_case(case: Case, root: Path = ROOT) -> list[str]:
    problems = validate_case(case, root)
    if problems:
        return problems
    golden = (case.path / "golden.md").read_text(encoding="utf-8")
    for assertion in case.data["assertions"]:
        if not evaluate(assertion, golden):
            problems.append(f"{assertion['id']}: golden output fails its own assertion")
            continue
        mutated = mutate_to_fail(assertion, golden)
        if mutated is None:
            problems.append(f"{assertion['id']}: could not build a failing example from the golden output")
        elif evaluate(assertion, mutated):
            problems.append(f"{assertion['id']}: assertion still passes on a deliberately broken output (it can't fail)")
    return problems


def check_coverage(cases: list[Case], root: Path = ROOT) -> list[str]:
    covered = {case.skill for case in cases}
    skills = sorted(p.name for p in (root / "skills").iterdir() if p.is_dir())
    return [f"skill '{skill}' has no test case" for skill in skills if skill not in covered]


def command_check(args: argparse.Namespace) -> int:
    cases = load_cases(args.skill, args.case)
    errors: list[str] = []
    for case in cases:
        problems = check_case(case)
        count = len(case.data.get("assertions", []))
        print(f"{'FAIL' if problems else 'ok  '} {case.label} ({count} assertions)")
        errors += [f"{case.label}: {problem}" for problem in problems]
    if not args.skill and not args.case:
        errors += check_coverage(cases)
    for error in errors:
        print(f"ERROR {error}")
    print(f"Checked {len(cases)} cases: {len(errors)} error(s).")
    return 1 if errors else 0


# ---------------------------------------------------------------- run


def build_workspace(case: Case, workspace: Path, root: Path = ROOT, with_skill: bool = True) -> None:
    if with_skill:
        skill_target = workspace / ".claude" / "skills" / case.skill
        shutil.copytree(root / "skills" / case.skill, skill_target)
    for item in case.data["inputs"]:
        destination = workspace / item["dest"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / item["src"], destination)


def split_command(command: str, windows: bool | None = None) -> list[str]:
    """Split an agent command into arguments.

    POSIX rules treat a backslash as an escape, which corrupts Windows paths such as
    C:\\Tools\\agent.exe. On Windows, split without escapes and strip the outer quotes.
    """
    windows = os.name == "nt" if windows is None else windows
    if not windows:
        return shlex.split(command)
    tokens = shlex.split(command, posix=False)
    return [t[1:-1] if len(t) >= 2 and t[0] == t[-1] and t[0] in "\"'" else t for t in tokens]


USAGE_LIMIT_RE = re.compile(r"hit your .{0,30}limit|usage limit|limit .{0,20}resets", re.IGNORECASE)
LIMIT_ID = "<usage limit>"


def run_agent(case: Case, agent_cmd: str, timeout: int, run_index: int, arm: str = "skill") -> tuple[str, str | None]:
    """Run the agent once. Returns (output, error). error is None on success.

    arm "baseline" sends the case's no-skill prompt and leaves the skill out of the workspace.
    """
    prompt = case.data["baseline"]["prompt"] if arm == "baseline" else case.data["prompt"]
    template = split_command(agent_cmd)
    argv = [prompt if token == "{prompt}" else token for token in template]
    if shutil.which(argv[0]) is None:
        return "", f"agent command not found: {argv[0]}"
    env = dict(
        os.environ,
        SKILLTEST_SKILL=case.skill,
        SKILLTEST_CASE=case.name,
        SKILLTEST_CASE_DIR=str(case.path),
        SKILLTEST_RUN=str(run_index),
        SKILLTEST_ARM=arm,
    )
    with tempfile.TemporaryDirectory(prefix="skilltest-") as tmp:
        workspace = Path(tmp)
        build_workspace(case, workspace, with_skill=(arm == "skill"))
        try:
            done = subprocess.run(
                argv,
                cwd=workspace,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",  # not the Windows locale code page (cp1252)
                errors="replace",
                timeout=timeout,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return "", f"timed out after {timeout}s"
    stdout, stderr = done.stdout or "", done.stderr or ""
    if done.returncode != 0:
        return stdout, f"agent exited {done.returncode}: {stderr.strip()[:300]}"
    if not stdout.strip():
        return "", "agent produced no output"
    return stdout, None


def score_run(case: Case, output: str, error: str | None, only_ids: list[str] | None = None) -> list[str]:
    """Return the ids of failed assertions (a single marker if the run errored).

    only_ids limits scoring to those assertions, which is how the baseline arm is scored.
    """
    if error:
        return ["<run error>"]
    assertions = case.data["assertions"]
    if only_ids is not None:
        assertions = [a for a in assertions if a["id"] in only_ids]
    return [a["id"] for a in assertions if not evaluate(a, output)]


def command_run(args: argparse.Namespace) -> int:
    cases = load_cases(args.skill, args.case)
    if not cases:
        print("No cases matched.")
        return 1
    for case in cases:
        problems = validate_case(case)
        if problems:
            print(f"ERROR {case.label}: {'; '.join(problems)}")
            return 1
    ab = bool(getattr(args, "ab", False))
    if ab:
        without = [c for c in cases if "baseline" not in c.data]
        cases = [c for c in cases if "baseline" in c.data]
        if not cases:
            print("No matching case defines a baseline.")
            return 1
        if without:
            print(f"Skipping {len(without)} case(s) that have no baseline block.")
    arms = ("skill", "baseline") if ab else ("skill",)
    started = time.strftime("%Y-%m-%dT%H:%M:%S")
    out_root = RESULTS_DIR / time.strftime("%Y%m%d-%H%M%S")
    jobs = []
    for case in cases:
        runs = args.runs or case.data.get("runs", 3)
        for arm in arms:
            for index in range(1, runs + 1):
                jobs.append((case, index, arm))
    mode = " (skill and no-skill baseline)" if ab else ""
    print(f"Running {len(jobs)} agent runs across {len(cases)} cases{mode} with {args.jobs} parallel jobs...")

    limit_hit = threading.Event()
    limit_text: list[str] = []

    def work(job: tuple[Case, int, str]):
        case, index, arm = job
        only_ids = case.data["baseline"]["assertion_ids"] if ab else None
        if limit_hit.is_set():  # don't burn more runs once the account limit is reached
            return case, index, arm, "", "not run: usage limit reached earlier in this run", [LIMIT_ID]
        try:
            output, error = run_agent(case, args.agent_cmd, args.timeout, index, arm)
        except Exception as exc:  # one broken run must not abort the whole suite
            output, error = "", f"harness error: {type(exc).__name__}: {exc}"
        if error and USAGE_LIMIT_RE.search(f"{output} {error}"):
            if not limit_hit.is_set():
                limit_text.append(" ".join((output or error).split())[:160])
            limit_hit.set()
            return case, index, arm, output, error, [LIMIT_ID]
        return case, index, arm, output, error, score_run(case, output, error, only_ids)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(work, jobs))

    summary: dict[str, dict] = {}
    failed_cases = 0
    incomplete_cases: list[Case] = []
    for case in cases:
        for arm in arms:
            mine = [r for r in results if r[0] is case and r[2] == arm]
            passes = sum(1 for r in mine if not r[5])
            needed = min(case.data.get("min_passes", 2), len(mine))
            label = case.label if arm == "skill" else case.label + BASELINE_SUFFIX
            case_dir = out_root / case.skill / (case.name if arm == "skill" else case.name + ".baseline")
            case_dir.mkdir(parents=True, exist_ok=True)
            failures: dict[str, int] = {}
            run_errors: list[str] = []
            for _, index, _, output, error, failed in mine:
                (case_dir / f"run{index}.md").write_text(output or f"[{error}]", encoding="utf-8", newline="\n")
                if error:
                    run_errors.append(" ".join((output or error).split())[:160])
                for ident in failed:
                    failures[ident] = failures.get(ident, 0) + 1
            limited = failures.pop(LIMIT_ID, 0)
            ok = passes >= needed
            incomplete = limited > 0 and not ok
            if arm == "skill":
                if incomplete:
                    incomplete_cases.append(case)
                elif not ok:
                    failed_cases += 1
            summary[label] = {
                "passes": passes,
                "runs": len(mine),
                "needed": needed,
                "failed_assertions": failures,
                "run_errors": run_errors,
                "limited": limited,
            }
            detail = "" if not failures else "  failed: " + ", ".join(f"{k} x{v}" for k, v in sorted(failures.items()))
            if arm == "baseline":
                status = "BASELINE"  # information only; a baseline miss is not a test failure
            else:
                status = "INCOMPLETE" if incomplete else ("PASS" if ok else "FAIL")
            note = f"  ({limited} not run: usage limit)" if limited else ""
            print(f"{status} {label}: {passes}/{len(mine)} runs passed (need {needed}){detail}{note}")
            if run_errors and not limited:
                print(f"     first run error: {run_errors[0]}")
    if ab:
        print("\nSkill vs no-skill baseline (same assertions):")
        for case in cases:
            print("  " + compare_line(case.label, summary[case.label], summary[case.label + BASELINE_SUFFIX]))
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    meta = {
        "started": started,
        "agent_cmd": args.agent_cmd,
        "runs_override": args.runs,
        "git_commit": git_commit(),
        "mode": "ab" if ab else "skill",
    }
    (out_root / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Outputs and summary saved in {out_root}")
    print(f"{len(cases) - failed_cases - len(incomplete_cases)}/{len(cases)} cases passed.")
    if incomplete_cases:
        print(f"Stopped early: {limit_text[0] if limit_text else 'usage limit reached'}")
        print(f"{len(incomplete_cases)} case(s) didn't finish. This is not a test failure. Run them again after the limit resets:")
        for skill in sorted({c.skill for c in incomplete_cases}):
            print(f"  python scripts/skilltest.py run --skill {skill}")
        return 2
    return 1 if failed_cases else 0


def compare_line(label: str, skill: dict, baseline: dict) -> str:
    """One line comparing the skill arm with the no-skill baseline arm of a case."""
    if skill.get("limited") or baseline.get("limited"):
        verdict = "incomplete (usage limit)"
    elif skill["passes"] > baseline["passes"]:
        verdict = "skill better"
    elif skill["passes"] < baseline["passes"]:
        verdict = "baseline better"
    else:
        verdict = "no difference"
    return f"{label}: skill {skill['passes']}/{skill['runs']}, baseline {baseline['passes']}/{baseline['runs']} -> {verdict}"


def git_commit() -> str | None:
    """Return the short commit hash of the repository, or None if it can't be read."""
    try:
        done = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=ROOT, capture_output=True, text=True, timeout=10, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        return None
    return done.stdout.strip() or None


# ---------------------------------------------------------------- report


def latest_results_dir(results_dir: Path | None = None) -> Path | None:
    base = results_dir or RESULTS_DIR
    if not base.is_dir():
        return None
    runs = sorted(p for p in base.iterdir() if (p / "summary.json").is_file())
    return runs[-1] if runs else None


def render_report(run_dir: Path) -> str:
    """Build the Markdown report for one saved live run. Failures are never hidden."""
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    meta_path = run_dir / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    skill_rows = {k: v for k, v in summary.items() if not k.endswith(BASELINE_SUFFIX)}
    passed = sum(1 for r in skill_rows.values() if r["passes"] >= r["needed"])
    incomplete = sum(1 for r in skill_rows.values() if r.get("limited") and r["passes"] < r["needed"])
    lines = [
        "# Live test results",
        "",
        "These results come from one live run of `scripts/skilltest.py run`. They are coarse "
        "checks: a pass means the output didn't make the mistakes the assertions look for, "
        "not that the output is good. See the limits in the README.",
        "",
        f"- **Run folder:** `{run_dir.name}`",
        f"- **Started:** {meta.get('started', 'not recorded')}",
        f"- **Repository commit:** {meta.get('git_commit') or 'not recorded'}",
        f"- **Agent command:** `{meta.get('agent_cmd', 'not recorded')}`",
        f"- **Cases passed:** {passed} of {len(skill_rows)}" + (f" ({incomplete} not finished because of the usage limit)" if incomplete else ""),
        "",
        "| Case | Runs passed | Needed | Result | Failed assertions |",
        "| :--- | ---: | ---: | :--- | :--- |",
    ]
    errors: list[str] = []
    for label in sorted(summary):
        row = summary[label]
        ok = row["passes"] >= row["needed"]
        unfinished = bool(row.get("limited")) and not ok
        failed = ", ".join(f"`{k}` x{v}" for k, v in sorted(row["failed_assertions"].items())) or "None"
        lines.append(f"| `{label}` | {row['passes']} of {row['runs']} | {row['needed']} | {'Baseline' if label.endswith(BASELINE_SUFFIX) else ('Incomplete' if unfinished else ('Pass' if ok else 'Fail'))} | {failed} |")
        if row.get("run_errors") and not row.get("limited"):
            errors.append(f"- `{label}`: {row['run_errors'][0]}")
    if len(skill_rows) != len(summary):
        lines += ["", "## Skill vs no-skill baseline", ""]
        lines += [
            "- " + compare_line(label, row, summary[label + BASELINE_SUFFIX])
            for label, row in sorted(skill_rows.items())
            if label + BASELINE_SUFFIX in summary
        ]
    if errors:
        lines += ["", "## Run errors", "", *errors]
    lines.append("")
    return "\n".join(lines)


def command_report(args: argparse.Namespace) -> int:
    run_dir = Path(args.dir) if args.dir else latest_results_dir()
    if run_dir is None or not (run_dir / "summary.json").is_file():
        print("No saved live run found. Run `python scripts/skilltest.py run` first, or pass --dir.")
        return 1
    text = render_report(run_dir)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
        print(f"Wrote {args.out} from {run_dir}")
    else:
        print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "run"):
        p = sub.add_parser(name)
        p.add_argument("--skill", help="only cases for this skill")
        p.add_argument("--case", help="only the case with this id")
    report = sub.add_parser("report")
    report.add_argument("--dir", help="results folder to report on (default: the latest in tests/results)")
    report.add_argument("--out", help="write the report to this file (default: print it)")
    run = sub.choices["run"]
    run.add_argument("--runs", type=int, help="override runs per case")
    run.add_argument("--ab", action="store_true", help="also run each case with no skill and compare (only cases with a baseline block)")
    run.add_argument("--jobs", type=int, default=4, help="parallel agent runs (default 4)")
    run.add_argument("--timeout", type=int, default=300, help="seconds per run (default 300)")
    run.add_argument(
        "--agent-cmd",
        default=os.environ.get("SKILLTEST_AGENT_CMD", DEFAULT_AGENT_CMD),
        help="agent command; '{prompt}' becomes one argument (default: $SKILLTEST_AGENT_CMD or Claude Code)",
    )
    args = parser.parse_args(argv)
    if args.command == "report":
        return command_report(args)
    return command_check(args) if args.command == "check" else command_run(args)


if __name__ == "__main__":
    sys.exit(main())
