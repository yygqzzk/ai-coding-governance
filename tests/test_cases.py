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

    def assert_release_checks(self, folder, correct_guide):
        for name, count in (("AGENTS.md", 0), (correct_guide, 1)):
            with self.subTest(guide=name):
                text = (folder / name).read_text(encoding="utf-8")
                commands = re.findall(r"`(python3 -B -m unittest [^`]+)`", text)
                self.assertEqual(len(commands), 1, text)
                command = shlex.split(commands[0])
                self.assertEqual(command[:5], ["python3", "-B", "-m", "unittest", "discover"])
                run = self.python(folder, *command[2:])
                self.assertRegex(run.stderr, rf"Ran {count} tests?\b")
                if count:
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertRegex(run.stderr, r"(?m)^test_cancel_then_expire \(.+\) \.\.\. ok$")
                else:
                    # Empty discovery exits 0 on older Python and 5 on newer versions.
                    self.assertIn(run.returncode, (0, 5), run.stderr)

    def test_two_entry_points_disagree_on_test_selection(self):
        self.assert_release_checks(self.example("multi"), ".claude/rules/holds.md")

    def test_holds_wrong_filter_and_real_case(self):
        folder = self.example("holds")
        command = ["-m", "unittest", "discover", "-s", "tests"]
        wrong = self.python(folder, *command, "-p", "spec_*.py")
        self.assertIn("Ran 0 tests", wrong.stderr)
        actual = self.python(folder, *command, "-v")
        self.assertEqual(actual.returncode, 0, actual.stderr)
        self.assertIn("test_cancel_then_expire", actual.stderr)
        self.assertIn("Ran 1 test", actual.stderr)

    def test_bloated_case_has_stale_paths_duplication_and_zero_test_command(self):
        folder = self.example("bloated")
        agents = (folder / "AGENTS.md").read_text(encoding="utf-8")
        holds_doc = (folder / "docs" / "holds.md").read_text(encoding="utf-8")
        for missing in ("legacy_cleanup.py", "migrate_v1.py"):
            self.assertIn(missing, agents)
            self.assertFalse((folder / missing).exists())
        safeguard = "Use fictional hold IDs in all examples and debugging transcripts."
        self.assertIn(safeguard, agents)
        self.assertNotIn(safeguard, holds_doc)
        invariant = (
            "Both `api.cancel` and `worker.expire` call `Store.release`. Each accepted hold "
            "consumes one seat and must restore at most one seat regardless of arrival order."
        )
        for text in (agents, holds_doc):
            self.assertIn(invariant, " ".join(text.split()))
        self.assert_release_checks(folder, "docs/holds.md")
