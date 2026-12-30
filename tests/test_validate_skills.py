"""Unit tests for scripts/validate_skills.py. Run: python -m unittest discover -s tests -v"""

import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate_skills  # noqa: E402


class LocalResultsTests(unittest.TestCase):
    def make_root(self) -> Path:
        root = Path(tempfile.mkdtemp())
        shutil.copytree(ROOT / "skills" / "doc-bug-triage", root / "skills" / "doc-bug-triage")
        return root

    def run_validator(self, root: Path) -> tuple[int, str]:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = validate_skills.main(["validate_skills.py", str(root)])
        return code, buffer.getvalue()

    def test_clean_skill_passes(self):
        code, _ = self.run_validator(self.make_root())
        self.assertEqual(code, 0)

    def test_crlf_in_local_live_results_is_ignored(self):
        root = self.make_root()
        results = root / "tests" / "results" / "20261218-150000" / "x" / "y"
        results.mkdir(parents=True)
        (results / "run1.md").write_bytes(b"line one\r\nline two")
        code, output = self.run_validator(root)
        self.assertEqual(code, 0, output)

    def test_crlf_elsewhere_is_still_an_error(self):
        root = self.make_root()
        (root / "notes.md").write_bytes(b"line one\r\nline two\n")
        code, output = self.run_validator(root)
        self.assertEqual(code, 1)
        self.assertIn("CRLF", output)


if __name__ == "__main__":
    unittest.main()
