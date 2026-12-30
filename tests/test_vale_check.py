"""Unit tests for skills/vale-rule-tuner/scripts/vale_check.py.

These tests use a stand-in program that prints Vale-style JSON. They do not run
a real Vale binary, so they show the script's logic, not agreement with Vale.
"""

import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "vale-rule-tuner" / "scripts"))

import vale_check as vc  # noqa: E402

RULE = "Style.Utilize"


@unittest.skipIf(os.name == "nt", "stand-in Vale is a POSIX shell script")
class ValeCheckTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.config = self.dir / ".vale.ini"
        self.config.write_text("StylesPath = styles\n", encoding="utf-8")
        self.bad = self.dir / "bad.md"
        self.good = self.dir / "good.md"
        self.bad.write_text("Utilize it.\n", encoding="utf-8")
        self.good.write_text("Use it.\n", encoding="utf-8")

    def fake_vale(self, payload: str, exit_code: int = 0) -> str:
        path = self.dir / "fakevale"
        path.write_text(f"#!/bin/sh\ncat <<'EOF'\n{payload}\nEOF\nexit {exit_code}\n", encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return str(path)

    def alert(self, check=RULE, line=1):
        return {"Check": check, "Line": line, "Message": "x", "Severity": "warning", "Match": "Utilize"}

    def run_cli(self, vale, *extra):
        argv = ["--config", str(self.config), "--rule", RULE, "--vale", vale, *extra]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = vc.main(argv)
        return code, out.getvalue()

    def test_expected_behavior_exits_0(self):
        payload = json.dumps({str(self.bad): [self.alert()], str(self.good): []})
        code, out = self.run_cli(self.fake_vale(payload), "--should-flag", str(self.bad), "--should-pass", str(self.good))
        self.assertEqual(code, 0)
        self.assertIn("2 of 2 fixtures behaved as expected", out)

    def test_missed_detection_is_a_mismatch(self):
        payload = json.dumps({str(self.bad): [], str(self.good): []})
        code, out = self.run_cli(self.fake_vale(payload), "--should-flag", str(self.bad), "--should-pass", str(self.good))
        self.assertEqual(code, 1)
        self.assertIn("MISMATCH", out)

    def test_false_positive_is_a_mismatch(self):
        payload = json.dumps({str(self.bad): [self.alert()], str(self.good): [self.alert()]})
        code, out = self.run_cli(self.fake_vale(payload), "--should-flag", str(self.bad), "--should-pass", str(self.good))
        self.assertEqual(code, 1)
        self.assertIn("1 of 2", out)

    def test_other_rules_are_ignored(self):
        payload = json.dumps({str(self.bad): [self.alert()], str(self.good): [self.alert(check="Other.Rule")]})
        code, _ = self.run_cli(self.fake_vale(payload), "--should-flag", str(self.bad), "--should-pass", str(self.good))
        self.assertEqual(code, 0)

    def test_missing_vale_says_not_run(self):
        code, out = self.run_cli("definitely-not-a-real-vale", "--should-flag", str(self.bad))
        self.assertEqual(code, 2)
        self.assertIn("NOT RUN", out)

    def test_empty_output_is_not_treated_as_a_pass(self):
        code, out = self.run_cli(self.fake_vale(""), "--should-pass", str(self.good))
        self.assertEqual(code, 2)
        self.assertIn("NOT RUN", out)

    def test_non_json_output_says_not_run(self):
        code, out = self.run_cli(self.fake_vale("E100 [.vale.ini] bad config", 1), "--should-pass", str(self.good))
        self.assertEqual(code, 2)
        self.assertIn("not JSON", out)

    def test_missing_fixture_file_exits_2(self):
        code, _ = self.run_cli(self.fake_vale("{}"), "--should-flag", str(self.dir / "nope.md"))
        self.assertEqual(code, 2)

    def test_relative_key_from_vale_still_matches(self):
        previous = os.getcwd()
        self.addCleanup(os.chdir, previous)
        os.chdir(self.dir)
        payload = json.dumps({"bad.md": [self.alert(line=3)]})
        code, out = self.run_cli(self.fake_vale(payload), "--should-flag", "bad.md")
        self.assertEqual(code, 0)
        self.assertIn("3", out)

    def test_requires_a_fixture(self):
        with self.assertRaises(SystemExit):
            with contextlib.redirect_stderr(io.StringIO()):
                vc.main(["--config", str(self.config), "--rule", RULE])

    def test_rule_name_must_look_like_vale_prints_it(self):
        with self.assertRaises(SystemExit):
            with contextlib.redirect_stderr(io.StringIO()):
                vc.main(["--config", str(self.config), "--rule", "Utilize", "--should-flag", str(self.bad)])


if __name__ == "__main__":
    unittest.main()
