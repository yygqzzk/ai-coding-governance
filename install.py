#!/usr/bin/env python3
"""Install the verified AI Coding Governance release into one skills directory."""

import argparse
import hashlib
import io
import os
from pathlib import Path
import stat
import sys
import tempfile
import urllib.request
import zipfile

NAME = "ai-coding-governance"
VERSION = "v0.1.0"
URL = f"https://github.com/yygqzzk/{NAME}/releases/download/{VERSION}/{NAME}.zip"
SHA256 = "3e1dd38cfa11a5d586abe6051a2a4a85534f0371ee9c89e092f194ea4fd49731"
FILES = ("SKILL.md", "LICENSE", "agents/openai.yaml", "references/placement.md",
         "references/verification.md", "scripts/inventory.py")
SHARED = ".agents/skills"
DIRECTORIES = {
    "shared": SHARED,
    "codex": SHARED,
    "pi": SHARED,
    "cline": SHARED,
    "antigravity": SHARED,
    "antigravity-cli": SHARED,
    "github-copilot": SHARED,
    "opencode": SHARED,
    "claude-code": ".claude/skills",
    "cursor": ".cursor/skills",
    "gemini-cli": ".gemini/skills",
    "windsurf": ".codeium/windsurf/skills",
    "roo": ".roo/skills",
    "amp": ".config/agents/skills",
}


def release_files(archive):
    if archive:
        source = archive.open("rb")
    else:
        source = urllib.request.urlopen(URL, timeout=30)
    with source:
        data = source.read(1024 * 1024)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(f"SHA-256 mismatch. Use the original {VERSION} ZIP.")
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        # Read only known members. Archive paths never become output paths.
        return {name: bundle.read(f"{NAME}/{name}") for name in FILES}


def linked(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def matches(folder, files):
    actual = set()
    for path in folder.rglob("*"):
        if linked(path):
            return False
        if path.is_dir():
            continue
        name = path.relative_to(folder).as_posix()
        if name not in files or not path.is_file() or path.stat().st_size != len(files[name]):
            return False
        if path.read_bytes() != files[name]:
            return False
        actual.add(name)
    return actual == files.keys()


def install(folder, archive, dry_run):
    if linked(folder):
        raise ValueError(f"Existing link preserved at {folder}. Check its source checkout.")
    if folder.exists() and not folder.is_dir():
        raise ValueError(f"Existing file preserved at {folder}.")
    if dry_run:
        action = "Would compare existing files" if folder.exists() else "Would install"
        print(f"{action} at {folder} using {archive or URL}")
        return

    files = release_files(archive)
    if folder.exists():
        if not matches(folder, files):
            raise ValueError(f"Existing folder differs. Kept all files at {folder}.")
        print(f"Already installed {VERSION} at {folder}")
    else:
        folder.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".install-", dir=folder.parent) as temp:
            stage = Path(temp) / NAME
            for name, content in files.items():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            if not matches(stage, files):
                raise ValueError("Failed to verify staged files.")
            if linked(folder) or folder.exists():
                raise ValueError(f"Destination appeared during installation. Check {folder}.")
            stage.rename(folder)
        print(f"Installed {VERSION} at {folder}")
    print(f"Open a new session and look for {NAME} in the skill list.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    if sys.version_info < (3, 9):
        parser.error("Python 3.9 or newer is required.")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--agent", choices=sorted(DIRECTORIES), default="shared",
                        help="personal install location (default: ~/.agents/skills)")
    target.add_argument("--skills-dir", type=Path,
                        help="explicit parent skills directory, without the skill name")
    parser.add_argument("--archive", type=Path, help=f"offline copy of the {VERSION} release ZIP")
    parser.add_argument("--dry-run", action="store_true", help="show location without downloads or writes")
    args = parser.parse_args()
    if args.skills_dir:
        parent = args.skills_dir.expanduser().absolute()
    elif args.agent == "claude-code" and os.environ.get("CLAUDE_CONFIG_DIR"):
        parent = Path(os.environ["CLAUDE_CONFIG_DIR"]).expanduser().absolute() / "skills"
    else:
        parent = Path.home() / DIRECTORIES[args.agent]
    if parent.name == NAME:
        parser.error("--skills-dir must name the parent of the skill folder")
    try:
        install(parent / NAME, args.archive, args.dry_run)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Install stopped. {error}\n")


if __name__ == "__main__":
    main()
