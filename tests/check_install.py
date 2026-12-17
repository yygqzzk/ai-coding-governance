"""Check the local package through the real skills installer in disposable projects."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ai-coding-governance"
CLI = "skills@1.11.0"
TARGETS = {
    ".agents": ["codex", "pi", "antigravity-cli", "github-copilot", "opencode",
                "cursor", "gemini-cli", "cline", "amp"],
    ".claude": ["claude-code"],
    ".windsurf": ["windsurf"],
    ".roo": ["roo"],
}


def check():
    npx = shutil.which("npx")
    if not npx:
        raise SystemExit("Install Node.js with npx to run this integration check.")
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        home = base / "home"
        home.mkdir()
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                   XDG_CONFIG_HOME=str(home / ".config"), CODEX_HOME=str(home / ".codex"),
                   CLAUDE_CONFIG_DIR=str(home / ".claude"), npm_config_ignore_scripts="true",
                   DISABLE_TELEMETRY="1", DO_NOT_TRACK="1")
        for folder, targets in TARGETS.items():
            for target in targets:
                project = base / target
                project.mkdir()
                command = [npx, "--yes", CLI, "add", str(ROOT), "--skill", SKILL.name,
                           "--agent", target, "--copy", "--yes", "--no-telemetry",
                           "--no-config", "--no-lockfile"]
                result = subprocess.run(command, cwd=project, env=env, timeout=100,
                                        capture_output=True, text=True)
                if result.returncode:
                    raise SystemExit(f"{target} failed\n{result.stdout}\n{result.stderr}")
                dest = project / folder / "skills" / SKILL.name
                for src in SKILL.rglob("*"):
                    if not src.is_file() or src.name == ".DS_Store" or "__pycache__" in src.parts:
                        continue
                    copy = dest / src.relative_to(SKILL)
                    if not copy.is_file() or copy.read_bytes() != src.read_bytes():
                        raise SystemExit(f"{target} missing or changed {copy.relative_to(project)}")
                print(f"{target}   {dest.relative_to(project)}", flush=True)


if __name__ == "__main__":
    check()
