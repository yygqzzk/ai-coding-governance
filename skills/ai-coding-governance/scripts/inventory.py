"""List likely entry points without reading source text or running project tasks."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess

INSTRUCTIONS = {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "GEMINI.md",
                ".cursorrules", ".clinerules", "copilot-instructions.md", "CONVENTIONS.md"}
RULE_FOLDERS = {
    (".claude", "rules"): ".md",
    (".cursor", "rules"): ".mdc",
    (".github", "instructions"): ".instructions.md",
    (".windsurf", "rules"): ".md",
    (".clinerules",): ".md",
}
GUIDES = {"architecture.md", "context.md", "contributing.md", "development.md",
          "testing.md", "codeowners", "security.md", "readme.md"}
LOCALIZED_README = re.compile(r"readme[._-][a-z]{2,3}(?:[-_][a-z]{2,4})?\.md", re.I)
BUILD = {"Makefile", "GNUmakefile", "justfile", "Justfile", "Taskfile.yml",
         "package.json", "pnpm-workspace.yaml", "go.mod", "go.work", "Cargo.toml",
         "pyproject.toml", "requirements.txt", "setup.cfg", "tox.ini", "pom.xml",
         "build.gradle", "build.gradle.kts", "gradlew", "CMakeLists.txt", "Gemfile",
         "composer.json", "mix.exs", "deno.json", "Dockerfile", "compose.yaml",
         "docker-compose.yml", "build.zig", "Package.swift"}
CI = {".gitlab-ci.yml", "Jenkinsfile", ".travis.yml", "azure-pipelines.yml",
      "bitbucket-pipelines.yml"}
SKIP = {".git", ".hg", ".svn", ".jj", "node_modules", ".venv", "__pycache__",
        ".tox", ".cache", ".next", "vendor", "dist", "target", "coverage"}
TEST = re.compile(r"(^tests?[_.]|[._-](?:test|spec)s?\.|Tests?\.|Spec\.)")
TEST_DIRS = {"test", "tests", "spec", "__tests__", "e2e"}
TEST_CODE = {".py", ".go", ".rs", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
             ".java", ".kt", ".cs", ".swift", ".rb", ".php", ".exs", ".sh", ".bats",
             ".c", ".cpp", ".cc", ".scala", ".lua", ".dart", ".zig", ".m", ".vue"}


def scoped_rule(path):
    folders = path.parts[:-1]
    return any(
        path.name.endswith(suffix)
        and any(folders[i:i + len(prefix)] == prefix for i in range(len(folders)))
        for prefix, suffix in RULE_FOLDERS.items()
    )


def categories(path):
    name = path.name
    parts = path.parts
    if name in INSTRUCTIONS or scoped_rule(path):
        yield "instructions"
    if name == "SKILL.md":
        yield "skills"
    if (name.lower() in GUIDES or LOCALIZED_README.fullmatch(name)
            or ("adr" in parts and name.endswith(".md"))):
        yield "guides"
    if name in BUILD or name.endswith((".csproj", ".sln")):
        yield "build"
    if name in CI or parts[:2] in {(".github", "workflows"), (".circleci", "config.yml"),
                                   (".forgejo", "workflows")}:
        yield "ci"
    if path.suffix in TEST_CODE and (TEST.search(name) or TEST_DIRS.intersection(parts[:-1])):
        yield "test_candidates"


def git_paths(root):
    # Use the requested tree even when called inside a hook with a different index.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_NO_LAZY_FETCH="1")
    result = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "ls-files", "-z",
         "--cached", "--others", "--exclude-standard", "--", "."],
        cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        check=True, timeout=30,
    )
    for raw in result.stdout.split(b"\0"):
        if raw:
            yield Path(os.fsdecode(raw))


def plain_paths(root):
    def unavailable(error):
        raise error

    for base, dirs, files in os.walk(root, onerror=unavailable):
        here = Path(base)
        dirs[:] = [d for d in dirs if d not in SKIP and not (here / d).is_symlink()
                   and not (here / d / ".git").exists()]
        for name in files:
            yield (here / name).relative_to(root)


def local_file(root, path):
    current = root
    for part in path.parts:
        current = current / part
        if current.is_symlink():
            return False
    return current.is_file()


def inventory(root, limit):
    git = any((p / ".git").exists() for p in (root, *root.parents))
    paths = git_paths(root) if git else plain_paths(root)
    groups = {name: set() for name in ("instructions", "skills", "guides", "build",
                                       "ci", "test_candidates")}
    for path in paths:
        if path.is_absolute() or ".." in path.parts or SKIP.intersection(path.parts):
            continue
        matches = list(categories(path))
        if matches and local_file(root, path):
            for key in matches:
                groups[key].add(path.as_posix())

    def sample(items):
        ordered = sorted(items, key=lambda x: (x.count("/"), x))
        return {"count": len(items), "sample": ordered[:limit]}

    return {"source": "git" if git else "filesystem",
            "groups": {name: sample(items) for name, items in groups.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="repository or subtree to inspect")
    parser.add_argument("--limit", type=int, default=12, help="sample size per category")
    args = parser.parse_args()
    if not args.root.is_dir() or args.limit < 0:
        parser.error("provide an existing directory and a nonnegative limit")
    try:
        report = inventory(args.root.resolve(), args.limit)
    except (OSError, subprocess.SubprocessError):
        parser.error("inventory unavailable, check directory permissions and Git access")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
