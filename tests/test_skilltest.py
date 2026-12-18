"""Unit tests for scripts/skilltest.py. Run: python -m unittest discover -s tests -v"""

import json
import os
import stat
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import skilltest  # noqa: E402


class EvaluateTests(unittest.TestCase):
    def test_contains_is_case_insensitive_by_default(self):
        self.assertTrue(skilltest.evaluate({"type": "contains", "text": "Foo"}, "a foo b"))

    def test_contains_case_sensitive(self):
        a = {"type": "contains", "text": "Foo", "ignore_case": False}
        self.assertFalse(skilltest.evaluate(a, "a foo b"))
        self.assertTrue(skilltest.evaluate(a, "a Foo b"))

    def test_not_contains(self):
        self.assertTrue(skilltest.evaluate({"type": "not_contains", "text": "x"}, "abc"))
        self.assertFalse(skilltest.evaluate({"type": "not_contains", "text": "b"}, "abc"))

    def test_regex_multiline_and_dotall(self):
        self.assertTrue(skilltest.evaluate({"type": "regex", "pattern": r"^#+\s*Head"}, "x\n## Heading"))
        self.assertTrue(skilltest.evaluate({"type": "regex", "pattern": r"a.b"}, "a\nb"))

    def test_not_regex(self):
        a = {"type": "not_regex", "pattern": r"sk_\w+", "example": "sk_abc"}
        self.assertTrue(skilltest.evaluate(a, "clean"))
        self.assertFalse(skilltest.evaluate(a, "key sk_abc"))

    def test_before(self):
        a = {"type": "before", "first": "A", "second": "B"}
        self.assertTrue(skilltest.evaluate(a, "A then B"))
        self.assertFalse(skilltest.evaluate(a, "B then A"))
        self.assertFalse(skilltest.evaluate(a, "only A"))
        self.assertFalse(skilltest.evaluate(a, "only B"))

    def test_unknown_type_raises(self):
        with self.assertRaises(ValueError):
            skilltest.evaluate({"type": "nope"}, "x")


class MutationTests(unittest.TestCase):
    def test_each_type_mutates_to_failure(self):
        golden = "# Breaking changes\nfoo bar\n# New features\nbaz sk_1 end"
        cases = [
            {"type": "contains", "text": "foo bar"},
            {"type": "not_contains", "text": "secret"},
            {"type": "regex", "pattern": r"baz"},
            {"type": "not_regex", "pattern": r"sk_\d+", "example": "sk_9"},
            {"type": "before", "first": "Breaking changes", "second": "New features"},
        ]
        for assertion in cases:
            with self.subTest(assertion["type"]):
                good = golden if assertion["type"] != "not_contains" else golden
                if assertion["type"] == "not_regex":
                    good = "clean text"
                self.assertTrue(skilltest.evaluate(assertion, good))
                mutated = skilltest.mutate_to_fail(assertion, good)
                self.assertFalse(skilltest.evaluate(assertion, mutated))

    def test_weak_assertion_is_detected(self):
        # "contains" a one-letter string that stays present after removing one copy
        # is still removed entirely (re.sub replaces all), so use a pattern that
        # re-forms after deletion to confirm the check can report failure.
        case_dir = Path(tempfile.mkdtemp())
        (case_dir / "golden.md").write_text("aabb", encoding="utf-8")
        data = {
            "skill": "x", "description": "d", "prompt": "p", "inputs": [],
            "assertions": [{"id": "a1", "type": "regex", "pattern": r"(?=a)"}],
        }
        case = skilltest.Case("x", "c", case_dir, data)
        root = Path(tempfile.mkdtemp())
        (root / "skills" / "x").mkdir(parents=True)
        (root / "skills" / "x" / "SKILL.md").write_text("---\n---\n", encoding="utf-8")
        problems = skilltest.check_case(case, root)
        self.assertTrue(problems)  # zero-width pattern cannot be removed -> reported


class ValidateCaseTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        (self.root / "skills" / "s").mkdir(parents=True)
        (self.root / "skills" / "s" / "SKILL.md").write_text("x", encoding="utf-8")
        (self.root / "in.txt").write_text("data", encoding="utf-8")
        self.dir = self.root / "cases" / "s" / "c"
        self.dir.mkdir(parents=True)
        (self.dir / "golden.md").write_text("hello", encoding="utf-8")

    def make(self, **override):
        data = {
            "skill": "s", "description": "d", "prompt": "p",
            "inputs": [{"src": "in.txt", "dest": "in.txt"}],
            "assertions": [{"id": "a", "type": "contains", "text": "hello"}],
        }
        data.update(override)
        return skilltest.Case("s", "c", self.dir, data)

    def test_valid_case_has_no_problems(self):
        self.assertEqual(skilltest.check_case(self.make(), self.root), [])

    def test_missing_skill_dir(self):
        case = self.make()
        (self.root / "skills" / "s" / "SKILL.md").unlink()
        self.assertTrue(any("SKILL.md" in p for p in skilltest.validate_case(case, self.root)))

    def test_skill_mismatch(self):
        self.assertTrue(skilltest.validate_case(self.make(skill="other"), self.root))

    def test_missing_input_file(self):
        case = self.make(inputs=[{"src": "nope.txt", "dest": "n.txt"}])
        self.assertTrue(any("not found" in p for p in skilltest.validate_case(case, self.root)))

    def test_dest_must_be_relative_and_inside(self):
        for dest in ("/etc/x", "../x", "a/../../x", "C:\\x", "\\x"):
            case = self.make(inputs=[{"src": "in.txt", "dest": dest}])
            self.assertTrue(any("relative" in p for p in skilltest.validate_case(case, self.root)), dest)

    def test_duplicate_ids_and_unknown_type(self):
        a = {"id": "a", "type": "contains", "text": "hello"}
        problems = skilltest.validate_case(self.make(assertions=[a, dict(a), {"id": "b", "type": "zzz"}]), self.root)
        self.assertTrue(any("duplicate" in p for p in problems))
        self.assertTrue(any("unknown type" in p for p in problems))

    def test_bad_regex_and_bad_example(self):
        problems = skilltest.validate_case(
            self.make(assertions=[{"id": "r", "type": "regex", "pattern": "("}]), self.root)
        self.assertTrue(any("bad regex" in p for p in problems))
        problems = skilltest.validate_case(
            self.make(assertions=[{"id": "n", "type": "not_regex", "pattern": "x", "example": "y"}]), self.root)
        self.assertTrue(any("example" in p for p in problems))

    def test_run_bounds(self):
        self.assertTrue(skilltest.validate_case(self.make(runs=2, min_passes=3), self.root))

    def test_golden_that_fails_its_assertion(self):
        (self.dir / "golden.md").write_text("nothing", encoding="utf-8")
        self.assertTrue(any("golden output fails" in p for p in skilltest.check_case(self.make(), self.root)))

    def test_missing_golden(self):
        (self.dir / "golden.md").unlink()
        self.assertTrue(any("golden.md" in p for p in skilltest.validate_case(self.make(), self.root)))


class SplitCommandTests(unittest.TestCase):
    def test_posix_split(self):
        self.assertEqual(skilltest.split_command("claude -p {prompt} --max-turns 5", windows=False),
                         ["claude", "-p", "{prompt}", "--max-turns", "5"])

    def test_windows_paths_keep_backslashes(self):
        self.assertEqual(skilltest.split_command(r"C:\Tools\agent.exe {prompt}", windows=True),
                         [r"C:\Tools\agent.exe", "{prompt}"])

    def test_windows_quoted_path_with_spaces(self):
        self.assertEqual(skilltest.split_command(r'"C:\Program Files\agent.exe" -p {prompt}', windows=True),
                         [r"C:\Program Files\agent.exe", "-p", "{prompt}"])


class CoverageTests(unittest.TestCase):
    def test_flags_uncovered_skill(self):
        root = Path(tempfile.mkdtemp())
        (root / "skills" / "a").mkdir(parents=True)
        (root / "skills" / "b").mkdir()
        cases = [skilltest.Case("a", "c", root, {})]
        self.assertEqual(skilltest.check_coverage(cases, root), ["skill 'b' has no test case"])


class RepositoryTests(unittest.TestCase):
    def test_every_real_case_passes_check(self):
        cases = skilltest.load_cases()
        self.assertTrue(cases)
        for case in cases:
            with self.subTest(case.label):
                self.assertEqual(skilltest.check_case(case), [])

    def test_every_skill_has_a_case(self):
        self.assertEqual(skilltest.check_coverage(skilltest.load_cases()), [])


@unittest.skipIf(os.name == "nt", "stub agent uses a POSIX shell script")
class RunTests(unittest.TestCase):
    def stub(self, body: str) -> str:
        path = Path(tempfile.mkdtemp()) / "agent.sh"
        path.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        path.chmod(path.stat().st_mode | stat.S_IEXEC)
        return str(path)

    def run_cli(self, agent: str, *extra: str) -> int:
        argv = ["run", "--agent-cmd", agent + " {prompt}", "--jobs", "4", "--runs", "2", *extra]
        return skilltest.main(argv)

    def setUp(self):
        self._results = skilltest.RESULTS_DIR
        skilltest.RESULTS_DIR = Path(tempfile.mkdtemp())

    def tearDown(self):
        skilltest.RESULTS_DIR = self._results

    def test_good_agent_passes_all(self):
        agent = self.stub('cat "$SKILLTEST_CASE_DIR/golden.md"\n')
        self.assertEqual(self.run_cli(agent), 0)

    def test_bad_agent_fails(self):
        agent = self.stub('echo "I did it. Done."\n')
        self.assertEqual(self.run_cli(agent), 1)

    def test_failing_agent_command_fails(self):
        agent = self.stub('echo boom >&2\nexit 3\n')
        self.assertEqual(self.run_cli(agent), 1)

    def test_missing_agent_command_fails(self):
        self.assertEqual(skilltest.main(["run", "--agent-cmd", "no-such-agent-xyz {prompt}", "--runs", "1"]), 1)

    def test_workspace_has_skill_and_inputs(self):
        # The agent must see the skill under .claude/skills/<name>/ and the inputs.
        agent = self.stub(
            'test -f ".claude/skills/$SKILLTEST_SKILL/SKILL.md" || exit 9\n'
            'test -f bugs.md || exit 8\n'
            'cat "$SKILLTEST_CASE_DIR/golden.md"\n'
        )
        self.assertEqual(self.run_cli(agent, "--skill", "doc-bug-triage"), 0)

    def test_non_utf8_and_non_ascii_output_does_not_crash(self):
        # Invalid UTF-8 byte (0x8f) plus a valid em dash; the harness must not crash.
        agent = self.stub("printf '\\217 \\342\\200\\224 ok\\n'\n")
        case = skilltest.load_cases("doc-bug-triage", "no-map")[0]
        output, error = skilltest.run_agent(case, agent + " {prompt}", 30, 1)
        self.assertIsNone(error)
        self.assertIn("\u2014", output)

    def test_crash_in_one_run_does_not_abort_suite(self):
        original = skilltest.run_agent
        def boom(*args, **kwargs):
            raise RuntimeError("boom")
        skilltest.run_agent = boom
        try:
            code = skilltest.main(["run", "--agent-cmd", "x {prompt}", "--runs", "1", "--skill", "doc-bug-triage"])
        finally:
            skilltest.run_agent = original
        self.assertEqual(code, 1)

    def test_run_errors_are_reported_in_summary(self):
        agent = self.stub('echo "You have hit your usage limit"\nexit 1\n')
        self.run_cli(agent, "--skill", "fix-doc-issues")
        summary = next(skilltest.RESULTS_DIR.glob("*/summary.json"))
        data = json.loads(summary.read_text(encoding="utf-8"))
        self.assertIn("usage limit", data["fix-doc-issues/rate-limit"]["run_errors"][0])

    def test_results_are_saved(self):
        agent = self.stub('cat "$SKILLTEST_CASE_DIR/golden.md"\n')
        self.run_cli(agent, "--skill", "fix-doc-issues")
        summaries = list(skilltest.RESULTS_DIR.glob("*/summary.json"))
        self.assertEqual(len(summaries), 1)
        data = json.loads(summaries[0].read_text(encoding="utf-8"))
        self.assertEqual(data["fix-doc-issues/rate-limit"]["passes"], 2)


if __name__ == "__main__":
    unittest.main()
