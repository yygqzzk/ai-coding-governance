"""Exercise the stand-alone installer without network access or real user files."""

from contextlib import redirect_stdout
import hashlib
from io import StringIO
import importlib.util
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "install.py"
SPEC = importlib.util.spec_from_file_location("installer", SCRIPT)
installer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.home = self.base / "user home"
        self.dest = self.home / ".agents" / "skills" / installer.NAME
        self.archive = self.base / "fixture.zip"
        with ZipFile(self.archive, "w") as bundle:
            for name in installer.FILES:
                bundle.writestr(f"{installer.NAME}/{name}", "fixture " + name)
            bundle.writestr("../unexpected", "ignore")
        digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        checksum = patch.object(installer, "SHA256", digest)
        checksum.start()
        self.addCleanup(checksum.stop)

    def cli(self, *args, claude_config=None):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        env.pop("CLAUDE_CONFIG_DIR", None)
        if claude_config:
            env["CLAUDE_CONFIG_DIR"] = str(claude_config)
        return subprocess.run([sys.executable, "-I", "-B", SCRIPT, *args], cwd=self.base,
                              capture_output=True, text=True, env=env, timeout=10)

    def install(self):
        installer.install(self.dest, self.archive, False)

    def test_preview_selects_only_one_root_without_writes(self):
        for agent, root in (("codex", ".agents"), ("claude-code", ".claude"),
                            ("cursor", ".cursor"), ("gemini-cli", ".gemini")):
            preview = self.cli("--dry-run", "--agent", agent)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertIn(str(self.home / root / "skills" / installer.NAME), preview.stdout)
        custom = self.cli("--dry-run", "--skills-dir", "some project/skills")
        self.assertEqual(custom.returncode, 0)
        self.assertIn(str(self.base / "some project/skills" / installer.NAME), custom.stdout)
        self.assertFalse((self.base / "some project").exists())
        self.assertFalse(self.home.exists())

    def test_claude_config_only_affects_claude_code(self):
        config = self.base / "alternate config"
        claude = self.cli("--dry-run", "--agent", "claude-code", claude_config=config)
        self.assertEqual(claude.returncode, 0, claude.stderr)
        self.assertIn(str(config / "skills" / installer.NAME), claude.stdout)
        shared = self.cli("--dry-run", claude_config=config)
        self.assertEqual(shared.returncode, 0, shared.stderr)
        self.assertIn(str(self.dest), shared.stdout)
        self.assertFalse(config.exists())
        self.assertFalse(self.home.exists())

    def test_chinese_output_uses_the_same_paths_and_checks(self):
        help_text = self.cli("--lang", "zh", "--help")
        self.assertIn("预览安装位置", help_text.stdout)
        preview = self.cli("--dry-run", "--lang", "zh")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertIn("安装到 " + str(self.dest), preview.stdout)
        self.assertFalse(self.home.exists())
        bad_zip = self.cli("--lang", "zh", "--archive", self.archive)
        self.assertNotEqual(bad_zip.returncode, 0)
        self.assertIn("SHA-256 校验失败", bad_zip.stderr)
        self.assertNotEqual(self.cli("--lang", "unknown", "--dry-run").returncode, 0)
        self.assertFalse(self.home.exists())
        with redirect_stdout(StringIO()) as messages:
            installer.install(self.dest, self.archive, False, installer.chinese)
            self.install()
            installer.install(self.dest, self.archive, False, installer.chinese)
        self.assertIn("安装到 " + str(self.dest), messages.getvalue())
        self.assertIn("Already installed", messages.getvalue())
        self.assertIn("无需更改", messages.getvalue())
        entry = self.dest / "SKILL.md"
        entry.write_text("edited", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "目录内容不同"):
            installer.install(self.dest, self.archive, False, installer.chinese)
        self.assertEqual(entry.read_bytes(), b"edited")

    def test_invalid_checksum_and_target_leave_no_files(self):
        result = self.cli("--archive", self.archive)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SHA-256", result.stderr)
        self.assertNotEqual(self.cli("--agent", "unknown").returncode, 0)
        self.assertNotEqual(self.cli("--skills-dir", self.dest).returncode, 0)
        self.assertFalse(self.home.exists())

    def test_offline_install_is_repeatable_and_ignores_extra_members(self):
        self.install()
        before = {p: p.stat().st_mtime_ns for p in self.dest.rglob("*")}
        self.install()
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.dest.rglob("*")})
        self.assertEqual({p.relative_to(self.dest).as_posix() for p in before if p.is_file()},
                         set(installer.FILES))
        self.assertEqual((self.dest / "SKILL.md").read_text(), "fixture SKILL.md")
        self.assertFalse(list(self.home.rglob("unexpected")))

    def test_local_modifications_preserved(self):
        self.install()
        entry = self.dest / "SKILL.md"
        entry.write_text("locally edited", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "differs"):
            self.install()
        self.assertEqual(entry.read_text(encoding="utf-8"), "locally edited")

    def test_conflicting_file_preserved_before_download(self):
        self.dest.parent.mkdir(parents=True)
        self.dest.write_bytes(b"user file")
        with patch.object(installer, "release_files") as download:
            with self.assertRaisesRegex(ValueError, "Existing file preserved"):
                installer.install(self.dest, None, False)
            download.assert_not_called()
        self.assertEqual(self.dest.read_bytes(), b"user file")

    def test_live_and_broken_development_links_preserved_before_download(self):
        checkout = self.base / "checkout"
        self.dest.parent.mkdir(parents=True)
        self.dest.symlink_to(checkout, target_is_directory=True)
        for exists in (False, True):
            if exists:
                checkout.mkdir()
            with patch.object(installer, "release_files") as download:
                with self.assertRaisesRegex(ValueError, "link preserved"):
                    installer.install(self.dest, None, False)
                download.assert_not_called()
            self.assertTrue(self.dest.is_symlink())
        self.assertEqual(list(checkout.iterdir()), [])

    def test_failed_write_leaves_no_partial_install(self):
        with patch.object(Path, "write_bytes", side_effect=OSError("disk full")):
            with self.assertRaisesRegex(OSError, "disk full"):
                self.install()
        self.assertFalse(self.dest.exists())
        self.assertEqual(list(self.dest.parent.iterdir()), [])
