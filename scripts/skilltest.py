#!/usr/bin/env python3
"""Test agent skills against fixtures using deterministic assertions.

Two commands:

  check   Fast, offline, no model. Validates every test case and proves that the
          assertions can tell good output from bad output. For each case it
          (1) checks the case file, (2) requires the "golden" output to pass every
          assertion, and (3) mutates the golden output so each assertion should fail
          and confirms that it does. Run in CI on every pull request.

  run     Live. Runs each case through an agent several times and scores the output
          with the same assertions. Needs an agent command (see --agent-cmd). Costs
          model usage and results vary between runs, so run it on demand.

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
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

ROOT = Path(__file__).resolve().parent.parent
CASES_DIR = ROOT / "tests" / "cases"
RESULTS_DIR = ROOT / "tests" / "results"
DEFAULT_AGENT_CMD = "claude -p {prompt} --allowedTools Read,Grep,Glob --max-turns 10"
CASE_KEYS = {"skill", "description", "prompt", "inputs", "runs", "min_passes", "assertions"}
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
    if not (case.path / "golden.md").is_file():
        problems.append("golden.md is missing")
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


def build_workspace(case: Case, workspace: Path, root: Path = ROOT) -> None:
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


def run_agent(case: Case, agent_cmd: str, timeout: int, run_index: int) -> tuple[str, str | None]:
    """Run the agent once. Returns (output, error). error is None on success."""
    template = split_command(agent_cmd)
    argv = [case.data["prompt"] if token == "{prompt}" else token for token in template]
    if shutil.which(argv[0]) is None:
        return "", f"agent command not found: {argv[0]}"
    env = dict(
        os.environ,
        SKILLTEST_SKILL=case.skill,
        SKILLTEST_CASE=case.name,
        SKILLTEST_CASE_DIR=str(case.path),
        SKILLTEST_RUN=str(run_index),
    )
    with tempfile.TemporaryDirectory(prefix="skilltest-") as tmp:
        workspace = Path(tmp)
        build_workspace(case, workspace)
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


def score_run(case: Case, output: str, error: str | None) -> list[str]:
    """Return the ids of failed assertions (a single marker if the run errored)."""
    if error:
        return ["<run error>"]
    return [a["id"] for a in case.data["assertions"] if not evaluate(a, output)]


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
    out_root = RESULTS_DIR / time.strftime("%Y%m%d-%H%M%S")
    jobs = []
    for case in cases:
        runs = args.runs or case.data.get("runs", 3)
        for index in range(1, runs + 1):
            jobs.append((case, index))
    print(f"Running {len(jobs)} agent runs across {len(cases)} cases with {args.jobs} parallel jobs...")

    def work(job: tuple[Case, int]):
        case, index = job
        try:
            output, error = run_agent(case, args.agent_cmd, args.timeout, index)
        except Exception as exc:  # one broken run must not abort the whole suite
            output, error = "", f"harness error: {type(exc).__name__}: {exc}"
        return case, index, output, error, score_run(case, output, error)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(work, jobs))

    summary: dict[str, dict] = {}
    failed_cases = 0
    for case in cases:
        mine = [r for r in results if r[0] is case]
        passes = sum(1 for r in mine if not r[4])
        needed = min(case.data.get("min_passes", 2), len(mine))
        case_dir = out_root / case.skill / case.name
        case_dir.mkdir(parents=True, exist_ok=True)
        failures: dict[str, int] = {}
        run_errors: list[str] = []
        for _, index, output, error, failed in mine:
            (case_dir / f"run{index}.md").write_text(output or f"[{error}]", encoding="utf-8")
            if error:
                run_errors.append(" ".join((output or error).split())[:160])
            for ident in failed:
                failures[ident] = failures.get(ident, 0) + 1
        ok = passes >= needed
        failed_cases += 0 if ok else 1
        summary[case.label] = {
            "passes": passes,
            "runs": len(mine),
            "needed": needed,
            "failed_assertions": failures,
            "run_errors": run_errors,
        }
        detail = "" if not failures else "  failed: " + ", ".join(f"{k} x{v}" for k, v in sorted(failures.items()))
        print(f"{'PASS' if ok else 'FAIL'} {case.label}: {passes}/{len(mine)} runs passed (need {needed}){detail}")
        if run_errors:
            print(f"     first run error: {run_errors[0]}")
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Outputs and summary saved in {out_root}")
    print(f"{len(cases) - failed_cases}/{len(cases)} cases passed.")
    return 1 if failed_cases else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "run"):
        p = sub.add_parser(name)
        p.add_argument("--skill", help="only cases for this skill")
        p.add_argument("--case", help="only the case with this id")
    run = sub.choices["run"]
    run.add_argument("--runs", type=int, help="override runs per case")
    run.add_argument("--jobs", type=int, default=4, help="parallel agent runs (default 4)")
    run.add_argument("--timeout", type=int, default=300, help="seconds per run (default 300)")
    run.add_argument(
        "--agent-cmd",
        default=os.environ.get("SKILLTEST_AGENT_CMD", DEFAULT_AGENT_CMD),
        help="agent command; '{prompt}' becomes one argument (default: $SKILLTEST_AGENT_CMD or Claude Code)",
    )
    args = parser.parse_args(argv)
    return command_check(args) if args.command == "check" else command_run(args)


if __name__ == "__main__":
    sys.exit(main())
