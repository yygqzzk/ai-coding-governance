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
                          ROOT / "INSTALL.md", ROOT / "INSTALL.zh-CN.md", ROOT / "CONTRIBUTING.md",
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
        checker = (ROOT / "tests" / "check_install.py").read_text(encoding="utf-8")
        examples = []
        for name in ("README.md", "README.zh-CN.md"):
            doc = (ROOT / name).read_text(encoding="utf-8")
            lines = [line for line in doc.splitlines() if line.startswith(("npx ", "npx.cmd "))]
            self.assertEqual(len(lines), 2)
            self.assertEqual(lines[1], lines[0].replace("npx ", "npx.cmd ", 1))
            self.assertIn(lines[0].split()[1], checker)
            self.assertRegex(lines[0], r"^npx skills@[0-9.]+ add https://github\.com/yygqzzk/"
                                       r"ai-coding-governance/tree/[0-9a-f]{40}/skills/"
                                       r"ai-coding-governance --copy$")
            examples.append(lines)
        self.assertEqual(*examples)

    def test_public_installer_and_prompt_examples(self):
        prefix = "https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/"
        release = "https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/"
        commands = []
        directories = []
        for suffix, lang in (("", "en"), (".zh-CN", "zh")):
            doc = (ROOT / f"README{suffix}.md").read_text(encoding="utf-8")
            prompts = re.findall(r"```text\n(.*?)\n```", doc, re.S)
            guide = f"INSTALL{suffix}.md"
            self.assertIn(prefix + guide, prompts[0])
            self.assertIn(release + SKILL.name + ".md", prompts[2])
            examples = re.findall(r"```(sh|powershell)\n(.*?)\n```", doc, re.S)
            scripts = {shell: cmd for shell, cmd in examples if prefix + "install.py" in cmd}
            self.assertEqual(set(scripts), {"sh", "powershell"})
            for cmd in scripts.values():
                self.assertEqual(len(cmd.splitlines()), 1)
                self.assertIn(f"--lang {lang}", cmd)
                commands.append(cmd.replace(f"--lang {lang}", "--lang LANG"))
            instructions = (ROOT / guide).read_text(encoding="utf-8")
            self.assertIn(prefix + "install.py", instructions)
            self.assertIn(f"--lang {lang} --agent claude-code --dry-run", instructions)
            directories.append([re.findall(r"`([^`]+)`", row) for row in instructions.splitlines()
                                if row.startswith("|") and "--agent" in row])
        self.assertEqual(commands[:2], commands[2:])
        self.assertEqual(len(directories[0]), 7)
        self.assertEqual(*directories)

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
