"""Keep the manual exercises reproducible as the package evolves."""

from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import unittest


CREATE = Path(__file__).resolve().parents[1] / "evals" / "make_case.py"


class ExerciseTests(unittest.TestCase):
    def example(self, name):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name) / name
        result = self.python(folder.parent, CREATE, name, folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        return folder

    @staticmethod
    def python(folder, *args):
        return subprocess.run([sys.executable, "-B", *args], cwd=folder, capture_output=True,
                              text=True, timeout=10)

    def test_tiny_and_refuse_overwrite(self):
        folder = self.example("tiny")
        self.assertNotEqual(self.python(folder, "uppercase.py", "hello").returncode, 0)
        self.assertEqual(self.python(folder, "shout.py", "hello").stdout, "HELLO\n")
        guide = folder / "README.md"
        guide.write_text("local edits", encoding="utf-8")
        self.assertNotEqual(self.python(folder, CREATE, "holds", folder).returncode, 0)
        self.assertEqual(guide.read_text(encoding="utf-8"), "local edits")

    def test_two_entry_points_disagree_on_test_selection(self):
        folder = self.example("multi")
        counts = []
        for name in ("AGENTS.md", ".claude/rules/holds.md"):
            text = (folder / name).read_text(encoding="utf-8")
            command = shlex.split(re.search(r"`(python3 [^`]+)`", text).group(1))
            self.assertEqual(command[:5], ["python3", "-B", "-m", "unittest", "discover"])
            run = self.python(folder, *command[2:])
            counts.append(int(re.search(r"Ran (\d+) test", run.stderr).group(1)))
        self.assertEqual(counts, [0, 1])

    def test_holds_wrong_filter_and_real_case(self):
        folder = self.example("holds")
        command = ["-m", "unittest", "discover", "-s", "tests"]
        wrong = self.python(folder, *command, "-p", "spec_*.py")
        self.assertIn("Ran 0 tests", wrong.stderr)
        actual = self.python(folder, *command, "-v")
        self.assertEqual(actual.returncode, 0, actual.stderr)
        self.assertIn("test_cancel_then_expire", actual.stderr)
        self.assertIn("Ran 1 test", actual.stderr)
