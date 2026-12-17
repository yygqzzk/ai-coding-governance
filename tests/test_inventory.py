import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] / "skills" / "ai-coding-governance"
          / "scripts" / "inventory.py")


class InventoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "project with spaces"
        self.root.mkdir()

    def put(self, name, text=""):
        file = self.root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
        return file

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True,
                       env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def run_cli(self, *args, root=None, **env):
        return subprocess.run(
            [sys.executable, "-I", "-B", SCRIPT, root or self.root, *args],
            cwd=self.root.parent, capture_output=True, text=True, timeout=10,
            env={**os.environ, **env},
        )

    def scan(self, *args, **options):
        result = self.run_cli(*args, **options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_empty_tree(self):
        result = self.scan()
        self.assertEqual(result["source"], "filesystem")
        self.assertTrue(all(g == {"count": 0, "sample": []} for g in result["groups"].values()))

    def test_multi_package_layout_and_non_execution(self):
        self.put("AGENTS.md", "internal body")
        self.put("web/AGENTS.md")
        self.put(".agents/skills/review/SKILL.md")
        self.put("go.mod")
        self.put("web/package.json", "not even json")
        self.put("Makefile", "all:\n\ttouch should-never-run\n")
        self.put(".github/workflows/check.yml")
        self.put("web/ui.spec.tsx")
        self.put("unit_test.go")
        self.put("tests/.env", "fake value")
        self.put("vendor/tests/test_vendor.py")
        self.put("node_modules/dep/AGENTS.md")
        self.put("docs/adr/001.md")
        before = set(self.root.rglob("*"))
        groups = self.scan()["groups"]
        self.assertEqual(set(self.root.rglob("*")), before)
        self.assertEqual(groups["instructions"]["sample"], ["AGENTS.md", "web/AGENTS.md"])
        self.assertEqual(groups["skills"]["sample"], [".agents/skills/review/SKILL.md"])
        self.assertEqual(groups["guides"]["sample"], ["docs/adr/001.md"])
        self.assertEqual(groups["ci"]["sample"], [".github/workflows/check.yml"])
        self.assertEqual(groups["build"]["sample"], ["Makefile", "go.mod", "web/package.json"])
        self.assertEqual(groups["test_candidates"]["sample"], ["unit_test.go", "web/ui.spec.tsx"])
        for value in ("internal body", "fake value", ".env", "not even json", str(self.root)):
            self.assertNotIn(value, json.dumps(groups))

    def test_rule_candidates_include_scoped_and_nested_guidance(self):
        rules = {"ui/.cursor/rules/forms.mdc", ".claude/rules/api/auth.md",
                 ".windsurf/rules/frontend.md", "tools/.clinerules/build.md",
                 ".github/instructions/client.instructions.md", "web/GEMINI.md",
                 "packages/a/.claude/CLAUDE.md", "backend/.clinerules"}
        for name in rules:
            self.put(name)
        for name in (".github/instructions/notes.md", "docs/rules/other.md",
                     ".claude/rules/private.json", ".cursor/rules.md", ".clinerules.bak"):
            self.put(name)
        self.put(".claude/skills/demo/SKILL.md")
        self.put("apps/web/.agents/skills/demo/SKILL.md")
        groups = self.scan()["groups"]
        self.assertEqual(set(groups["instructions"]["sample"]), rules)
        self.assertEqual(groups["skills"]["count"], 2)

    def test_localized_guides_and_standalone_tests(self):
        self.put("README.zh-CN.md")
        self.put("README_fr.md")
        self.put("README.private.md")
        self.put("test.py")
        self.put("tests.rs")
        groups = self.scan()["groups"]
        self.assertEqual(groups["guides"]["sample"], ["README.zh-CN.md", "README_fr.md"])
        self.assertEqual(groups["test_candidates"]["sample"], ["test.py", "tests.rs"])

    def test_sampling_and_unusual_names(self):
        self.put("é\nexample/AGENTS.md")
        self.put("AGENTS.md")
        self.put("z/AGENTS.md")
        for source in ("filesystem", "git"):
            if source == "git":
                self.git("init", "-q")
            self.assertEqual(self.scan("--limit", "1")["groups"]["instructions"],
                             {"count": 3, "sample": ["AGENTS.md"]})
            self.assertEqual(self.scan("--limit", "0")["groups"]["instructions"]["sample"], [])
            self.assertIn("é\nexample/AGENTS.md", self.scan()["groups"]["instructions"]["sample"])

    def test_git_respects_ignores_and_live_files_without_refreshing_index(self):
        self.git("init", "-q")
        old = self.put("old/AGENTS.md")
        self.put("tracked/AGENTS.md")
        self.git("add", "--", "old", "tracked")
        old.unlink()
        self.put(".gitignore", "ignored/\ntracked/\n")
        self.put("ignored/AGENTS.md")
        self.put("new/AGENTS.md")
        index = self.root / ".git" / "index"
        before = (index.read_bytes(), index.stat().st_mtime_ns)
        report = self.scan(GIT_DIR="/nonexistent", GIT_INDEX_FILE="/nonexistent")
        self.assertEqual(report["source"], "git")
        self.assertEqual(report["groups"]["instructions"]["sample"],
                         ["new/AGENTS.md", "tracked/AGENTS.md"])
        self.assertEqual((index.read_bytes(), index.stat().st_mtime_ns), before)
        self.assertEqual(self.scan(root=self.root / "new")["groups"]["instructions"]["sample"],
                         ["AGENTS.md"])

    def test_symlinks_and_nested_repositories(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        (outside / "AGENTS.md").touch()
        (self.root / "AGENTS.md").symlink_to(outside / "AGENTS.md")
        (self.root / "alias").symlink_to(outside, target_is_directory=True)
        self.put("child/.git/HEAD")
        self.put("child/AGENTS.md")
        self.assertEqual(self.scan()["groups"]["instructions"]["count"], 0)

    def test_git_path_replaced_by_external_directory_link(self):
        self.git("init", "-q")
        self.put("pkg/AGENTS.md")
        self.git("add", "--", "pkg")
        outside = self.root.parent / "elsewhere"
        (self.root / "pkg").rename(outside)
        (self.root / "pkg").symlink_to(outside, target_is_directory=True)
        self.assertEqual(self.scan()["groups"]["instructions"]["count"], 0)

    def test_invalid_inputs_and_broken_git_do_not_fall_back_to_unfiltered_scan(self):
        self.assertNotEqual(self.run_cli("--limit", "-1").returncode, 0)
        self.assertNotEqual(self.run_cli(root=self.root / "missing").returncode, 0)
        self.put(".git", "invalid metadata")
        self.put("private/README.md")
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("private", result.stderr)
