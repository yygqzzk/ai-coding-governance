"""Run the copyable README commands against this checkout and the published release."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from threading import Thread


ROOT = Path(__file__).resolve().parents[1]
NAME = "ai-coding-governance"
SCRIPT = f"https://raw.githubusercontent.com/yygqzzk/{NAME}/main/install.py"
DOCS = [(ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "README.zh-CN.md")]


def check_personal(shell, url, base, env):
    home = base / f"{shell} user 目录"
    home.mkdir()
    env = dict(env, HOME=str(home), USERPROFILE=str(home))
    entry = home / ".agents" / "skills" / NAME / "SKILL.md"
    kind = "sh" if shell == "bash" else "powershell"

    def invoke(command):
        if shell == "cmd":
            return f'cmd.exe /d /s /c "{command}"'
        if shell == "bash":
            return [shell, "-c", command]
        return [shell, "-NoProfile", "-NonInteractive", "-Command", command]

    previous = None
    for doc in DOCS:
        command = next(cmd for cmd in re.findall(r"```" + kind + r"\n([^\n]+)\n```", doc)
                       if SCRIPT in cmd)
        # Only the script URL changes. The installer fetches and verifies the real ZIP.
        command = command.replace(SCRIPT, url)
        if previous is None:
            missing = command.replace(url, url + ".missing")
            failed = subprocess.run(invoke(missing), cwd=base, env=env, capture_output=True, timeout=30)
            if failed.returncode == 0 or entry.exists():
                raise SystemExit(f"{shell} did not propagate the download failure")
        subprocess.run(invoke(command), cwd=base, env=env, check=True, timeout=90)
        content = entry.read_bytes()
        if not content.startswith(b"---\nname: ai-coding-governance\n"):
            raise SystemExit(f"{shell} installed an unexpected skill")
        current = (content, entry.stat().st_mtime_ns)
        if previous and previous != current:
            raise SystemExit(f"{shell} rewrote the skill on repeat installation")
        previous = current
        print(f"{shell} installed or verified the skill", flush=True)


def check_project(base, env):
    project = base / "project"
    project.mkdir()
    program = "npx.cmd" if os.name == "nt" else "npx"
    example = next(line for line in DOCS[0].splitlines() if line.startswith(program + " "))
    args = example.split()
    expected = args[3].split("/tree/")[1].split("/")[0]
    subprocess.run([shutil.which(program) or program, "--yes", *args[1:],
                    "--agent", "claude-code", "--yes", "--no-telemetry"],
                   cwd=project, env=env, check=True, timeout=120)
    lock = json.loads((project / "skills-lock.json").read_text(encoding="utf-8"))
    if lock["skills"][NAME]["commit"] != expected:
        raise SystemExit("Unexpected project source commit")
    if not (project / ".claude" / "skills" / NAME / "SKILL.md").is_file():
        raise SystemExit("Missing project skill")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        home = base / "home"
        home.mkdir()
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), NO_PROXY="127.0.0.1",
                   CLAUDE_CONFIG_DIR=str(home / ".claude"), DISABLE_TELEMETRY="1", DO_NOT_TRACK="1",
                   npm_config_ignore_scripts="true")
        public = base / "public"
        public.mkdir()
        shutil.copyfile(ROOT / "install.py", public / "install.py")
        handler = partial(SimpleHTTPRequestHandler, directory=str(public))
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/install.py"
                for shell in (["powershell", "pwsh", "cmd"] if os.name == "nt" else ["bash"]):
                    check_personal(shell, url, base, env)
            finally:
                server.shutdown()
                thread.join()
        check_project(base, env)


if __name__ == "__main__":
    main()
