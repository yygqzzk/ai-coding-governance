from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ai-coding-governance"


class PackageTests(unittest.TestCase):
    def check_links(self, files, boundary):
        for file in files:
            for ref in re.findall(r"\[[^]]+\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                if ref.startswith("https://"):
                    continue
                target = (file.parent / ref.split("#")[0]).resolve()
                with self.subTest(source=file.name, link=ref):
                    self.assertTrue(target.is_relative_to(boundary))
                    self.assertTrue(target.exists())

    def test_portable_copy_with_reachable_resources(self):
        with tempfile.TemporaryDirectory() as temporary:
            dest = Path(temporary).resolve() / "personal skills" / SKILL.name
            shutil.copytree(SKILL, dest)
            self.assertEqual((dest / "LICENSE").read_bytes(), (ROOT / "LICENSE").read_bytes())
            self.check_links(dest.rglob("*.md"), dest)
            entry = (dest / "SKILL.md").read_text(encoding="utf-8")
            for part in ("scripts", "references"):
                for resource in (dest / part).iterdir():
                    if resource.is_file() and resource.suffix in {".py", ".md"}:
                        self.assertIn(f"({part}/{resource.name})", entry)
            subprocess.run([sys.executable, "-I", "-B", dest / "scripts" / "inventory.py", dest],
                           cwd=temporary, check=True, capture_output=True, timeout=10)

    def test_maintainer_links(self):
        self.check_links([ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "README.zh-CN.md",
                          ROOT / "INSTALL.md", ROOT / "CONTRIBUTING.md",
                          ROOT / "evals" / "README.md"], ROOT)

    def test_name_and_invocation_match_install_directory(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        opening, header, body = entry.split("---\n", 2)
        self.assertEqual(opening, "")
        fields = dict(line.split(": ", 1) for line in header.strip().splitlines())
        self.assertEqual(fields["name"], SKILL.name)
        self.assertEqual(fields["license"], "MIT")
        self.assertTrue(0 < len(fields["description"].strip()) <= 1024)
        self.assertTrue(body.strip())
        ui = (SKILL / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$" + SKILL.name, ui)

    def test_archive_and_standalone_guide(self):
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            cmd = [sys.executable, "-I", "-B", ROOT / "scripts" / "package_skill.py",
                   "--output", output]
            subprocess.run(cmd, cwd=temp, check=True)
            archive = output / (SKILL.name + ".zip")
            guide = (output / (SKILL.name + ".md")).read_text(encoding="utf-8")
            expected = [p for p in SKILL.rglob("*") if p.is_file()
                        and p.name != ".DS_Store" and "__pycache__" not in p.parts]
            with ZipFile(archive) as package:
                self.assertCountEqual(package.namelist(),
                                      [p.relative_to(SKILL.parent).as_posix() for p in expected])
                for file in expected:
                    name = file.relative_to(SKILL.parent).as_posix()
                    self.assertEqual(package.read(name), file.read_bytes())
            initial = archive.read_bytes()
            subprocess.run(cmd, cwd=temp, check=True)
            self.assertEqual(archive.read_bytes(), initial)
            for file in [SKILL / "LICENSE", *(SKILL / "references").glob("*.md")]:
                self.assertEqual(guide.count(file.read_text(encoding="utf-8").strip()), 1)
            self.assertNotIn("<skill-dir>", guide)
            self.assertNotIn("scripts/inventory.py", guide)
            self.assertNotIn("](references/", guide)
            self.assertIn("AI coding governance", guide)

    def test_install_examples_follow_the_checked_cli(self):
        def examples(name):
            text = (ROOT / name).read_text(encoding="utf-8")
            return [line for line in text.splitlines() if line.startswith("npx skills@")]

        commands = examples("README.md")
        self.assertEqual(commands, examples("README.zh-CN.md"))
        self.assertEqual(len(commands), 2)
        checker = (ROOT / "tests" / "check_install.py").read_text(encoding="utf-8")
        for command in commands:
            self.assertIn(command.split()[1], checker)
            self.assertEqual(command.split()[3], "yygqzzk/ai-coding-governance")
        self.assertIn("--skill " + SKILL.name, commands[1])

    def test_public_installer_and_prompt_examples(self):
        prefix = "https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/"
        release = "https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/"
        commands = []
        for name in ("README.md", "README.zh-CN.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            prompts = re.findall(r"```text\n(.*?)\n```", text, re.S)
            self.assertIn(prefix + "INSTALL.md", prompts[0])
            self.assertIn(release + SKILL.name + ".md", prompts[2])
            examples = re.findall(r"```(?:sh|powershell)\n(.*?)\n```", text, re.S)
            commands.append([cmd for cmd in examples if prefix + "install.py" in cmd])
        self.assertEqual(len(commands[0]), 2)
        self.assertEqual(*commands)

    def test_readme_install_and_collision(self):
        commands = []
        for name in ("README.md", "README.zh-CN.md"):
            doc = (ROOT / name).read_text(encoding="utf-8")
            script = doc.split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
            commands.append(script)
        self.assertEqual(*commands)
        with tempfile.TemporaryDirectory() as temp:
            cmd = [sys.executable, "-I", "-B", "-c", commands[0]]
            install = subprocess.run(cmd, cwd=ROOT, env={"HOME": temp}, capture_output=True)
            self.assertEqual(install.returncode, 0, install.stderr)
            link = Path(temp) / ".agents" / "skills" / SKILL.name
            self.assertTrue(link.is_symlink())
            self.assertEqual(link.resolve(), SKILL)
            retry = subprocess.run(cmd, cwd=ROOT, env={"HOME": temp}, capture_output=True)
            self.assertNotEqual(retry.returncode, 0)
            self.assertEqual(link.resolve(), SKILL)
