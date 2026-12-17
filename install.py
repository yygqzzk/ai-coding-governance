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


def english(en, zh):
    return en


def chinese(en, zh):
    return zh


def release_files(archive, tr):
    if archive:
        source = archive.open("rb")
    else:
        source = urllib.request.urlopen(URL, timeout=30)
    with source:
        data = source.read(1024 * 1024)
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError(tr(f"SHA-256 mismatch. Use the original {VERSION} ZIP.",
                            f"SHA-256 校验失败，请使用 {VERSION} 的原始 ZIP 包。"))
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


def install(folder, archive, dry_run, tr=english):
    if linked(folder):
        raise ValueError(tr(f"Existing link preserved at {folder}. Check its source checkout.",
                            f"已保留现有链接 {folder}，请检查它指向的源码目录。"))
    if folder.exists() and not folder.is_dir():
        raise ValueError(tr(f"Existing file preserved at {folder}.", f"已保留同名文件 {folder}。"))
    if dry_run:
        source = archive or URL
        if folder.exists():
            print(tr(f"Would compare existing files at {folder} with {source}",
                     f"将对比 {folder} 中的文件与 {source}。"))
        else:
            print(tr(f"Would install at {folder} using {source}", f"将从 {source} 安装到 {folder}。"))
        return

    files = release_files(archive, tr)
    if folder.exists():
        if not matches(folder, files):
            raise ValueError(tr(f"Existing folder differs. Kept all files at {folder}.",
                                f"目录内容不同，已保留 {folder} 中的所有文件。"))
        print(tr(f"Already installed {VERSION} at {folder}", f"{folder} 已安装 {VERSION}，无需更改。"))
    else:
        folder.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".install-", dir=folder.parent) as temp:
            stage = Path(temp) / NAME
            for name, content in files.items():
                path = stage / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            if not matches(stage, files):
                raise ValueError(tr("Failed to verify staged files.", "临时目录中的文件校验失败。"))
            if linked(folder) or folder.exists():
                raise ValueError(tr(f"Destination appeared during installation. Check {folder}.",
                                    f"安装过程中目标目录已被占用，请检查 {folder}。"))
            stage.rename(folder)
        print(tr(f"Installed {VERSION} at {folder}", f"已将 {VERSION} 安装到 {folder}。"))
    print(tr(f"Open a new session and look for {NAME} in the skill list.",
             f"请打开新会话，在技能列表中查找 {NAME}。"))


def main():
    # Pick the language before argparse renders --help.
    language = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    language.add_argument("--lang", choices=("en", "zh"), default="en", help="English / 简体中文")
    options, _ = language.parse_known_args()
    tr = chinese if options.lang == "zh" else english
    parser = argparse.ArgumentParser(parents=[language], allow_abbrev=False,
                                     description=tr(__doc__, "校验并安装 AI Coding Governance 到一个技能目录。"))
    if sys.version_info < (3, 9):
        parser.error(tr("Python 3.9 or newer is required.", "需要 Python 3.9 或更高版本。"))
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--agent", choices=sorted(DIRECTORIES), default="shared",
                        help=tr("personal install location (default: ~/.agents/skills)",
                                "选择工具的个人安装目录，默认为 ~/.agents/skills"))
    target.add_argument("--skills-dir", type=Path,
                        help=tr("explicit parent skills directory, without the skill name",
                                "指定技能父目录，路径末尾不含技能名"))
    parser.add_argument("--archive", type=Path,
                        help=tr(f"offline copy of the {VERSION} release ZIP", f"离线安装用的 {VERSION} ZIP 包"))
    parser.add_argument("--dry-run", action="store_true",
                        help=tr("show location without downloads or writes", "预览安装位置，不下载或写入文件"))
    args = parser.parse_args()
    if args.skills_dir:
        parent = args.skills_dir.expanduser().absolute()
    elif args.agent == "claude-code" and os.environ.get("CLAUDE_CONFIG_DIR"):
        parent = Path(os.environ["CLAUDE_CONFIG_DIR"]).expanduser().absolute() / "skills"
    else:
        parent = Path.home() / DIRECTORIES[args.agent]
    if parent.name == NAME:
        parser.error(tr("--skills-dir must name the parent of the skill folder",
                        "--skills-dir 请指定技能父目录，路径末尾不含技能名。"))
    try:
        install(parent / NAME, args.archive, args.dry_run, tr)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, tr(f"Install stopped. {error}\n", f"安装已停止。{error}\n"))


if __name__ == "__main__":
    main()
