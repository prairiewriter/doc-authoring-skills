#!/usr/bin/env python3
"""Run Vale on fixture files and report whether one rule fired where you expect.

Usage:
    python vale_check.py --config .vale.ini --rule Style.Rule \
        --should-flag bad.md [bad2.md ...] --should-pass good.md [good2.md ...]

A "should flag" file must produce at least one alert from the rule.
A "should pass" file must produce none from that rule. Alerts from other rules
are ignored, so the check isolates the rule you are tuning.

This script runs the real Vale program (`vale --output=JSON`). If Vale is not
installed, it prints "NOT RUN" and exits with code 2. It never guesses.

Exit codes: 0 every fixture behaved as expected, 1 at least one did not,
2 Vale could not be run or its output could not be read.

Status of this script: tested against a stand-in program that prints Vale's
JSON output format. It has not been tested against a real Vale binary.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

TIMEOUT_SECONDS = 120


class ValeError(Exception):
    """Vale could not be run, or its output was not understood."""


def run_vale(vale: str, config: Path, files: list[Path]) -> dict[str, list[dict]]:
    """Run Vale once over all files and return its parsed JSON: {file: [alerts]}."""
    command = [vale, f"--config={config}", "--output=JSON", "--no-exit", *map(str, files)]
    try:
        done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS, check=False)
    except FileNotFoundError as error:
        raise ValeError(f"cannot run '{vale}': {error}") from error
    except subprocess.TimeoutExpired as error:
        raise ValeError(f"Vale did not finish within {TIMEOUT_SECONDS} seconds") from error
    text = done.stdout.strip()
    if not text:
        detail = done.stderr.strip().splitlines()[-1] if done.stderr.strip() else f"exit code {done.returncode}"
        # No alerts can legitimately print "{}", so empty output means a problem.
        raise ValeError(f"Vale printed no JSON ({detail})")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValeError(f"Vale output was not JSON: {error}") from error
    if not isinstance(data, dict):
        raise ValeError("Vale JSON was not an object keyed by file name")
    return data


def alerts_for(data: dict[str, list[dict]], path: Path, rule: str) -> list[dict]:
    """Return alerts from `rule` for `path`. Vale may key by the path as given or normalized."""
    wanted = path.resolve()
    matches: list[dict] = []
    for key, alerts in data.items():
        try:
            same = Path(key).resolve() == wanted
        except OSError:
            same = False
        if same or key == str(path):
            matches += [a for a in alerts if isinstance(a, dict) and a.get("Check") == rule]
    return matches


def evaluate(data: dict, rule: str, should_flag: list[Path], should_pass: list[Path]) -> list[dict]:
    rows = []
    for path in should_flag:
        hits = alerts_for(data, path, rule)
        rows.append({"file": str(path), "expected": "flag", "lines": sorted({a.get("Line") for a in hits if a.get("Line") is not None}), "ok": bool(hits)})
    for path in should_pass:
        hits = alerts_for(data, path, rule)
        rows.append({"file": str(path), "expected": "pass", "lines": sorted({a.get("Line") for a in hits if a.get("Line") is not None}), "ok": not hits})
    return rows


def render(rule: str, rows: list[dict]) -> str:
    lines = [f"Rule: {rule}", "", "| File | Expected | Result | Lines | Status |", "| --- | --- | --- | --- | --- |"]
    for row in rows:
        fired = bool(row["lines"])
        lines.append(f"| {row['file']} | {row['expected']} | {'flagged' if fired else 'passed'} | {', '.join(map(str, row['lines'])) or '-'} | {'ok' if row['ok'] else 'MISMATCH'} |")
    bad = sum(1 for r in rows if not r["ok"])
    lines += ["", f"{len(rows) - bad} of {len(rows)} fixtures behaved as expected."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--config", type=Path, required=True, help="path to .vale.ini")
    parser.add_argument("--rule", required=True, help="rule name as Vale prints it, such as Style.Rule")
    parser.add_argument("--should-flag", nargs="*", default=[], type=Path, metavar="FILE")
    parser.add_argument("--should-pass", nargs="*", default=[], type=Path, metavar="FILE")
    parser.add_argument("--vale", default="vale", help="Vale program (default: vale on PATH)")
    args = parser.parse_args(argv)

    if not args.should_flag and not args.should_pass:
        parser.error("give at least one --should-flag or --should-pass file")
    if "/" not in args.rule and "." not in args.rule:
        parser.error("--rule must look like Style.Rule, the way Vale prints it")
    for path in [args.config, *args.should_flag, *args.should_pass]:
        if not path.is_file():
            print(f"error: file not found: {path}", file=sys.stderr)
            return 2
    if shutil.which(args.vale) is None and not Path(args.vale).is_file():
        print(f"NOT RUN: '{args.vale}' is not installed or not on PATH. No rule results exist.")
        return 2
    try:
        data = run_vale(args.vale, args.config, [*args.should_flag, *args.should_pass])
    except ValeError as error:
        print(f"NOT RUN: {error}")
        return 2
    rows = evaluate(data, args.rule, args.should_flag, args.should_pass)
    sys.stdout.write(render(args.rule, rows))
    return 0 if all(r["ok"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
