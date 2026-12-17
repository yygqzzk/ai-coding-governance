# Install AI Coding Governance

[简体中文](INSTALL.zh-CN.md)

Respond in the user's language. Use `--lang en` for English or `--lang zh` for Simplified Chinese.

For a user who asked to install this skill, install one copy for the current coding tool. Keep the project untouched unless the user requested a project install. For a one-time trial, read the [standalone guide](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md) and skip installation.

## 1. Identify the destination

Confirm the active client and the machine you can actually write to. A hosted workspace may be separate from the user's computer. If installation there would be temporary or on the wrong machine, explain that and offer the guide. Check the client's skill list and existing personal and project copies. Keep existing links and local edits intact. If the skill already loads, report its source and stop.

Use the active client's configured skills directory when available. Otherwise use the following defaults for a personal install. If the client is unclear, ask which tool to target. Install only the requested copy.

| Client | Installer argument | Personal directory |
| --- | --- | --- |
| Codex, Pi, Antigravity, Copilot CLI, OpenCode, Cline | `--agent shared` | `~/.agents/skills/` |
| Claude Code | `--agent claude-code` | `~/.claude/skills/` or `$CLAUDE_CONFIG_DIR/skills/` |
| Cursor | `--agent cursor` | `~/.cursor/skills/` |
| Gemini CLI | `--agent gemini-cli` | `~/.gemini/skills/` |
| Windsurf | `--agent windsurf` | `~/.codeium/windsurf/skills/` |
| Roo Code | `--agent roo` | `~/.roo/skills/` |
| Amp | `--agent amp` | `~/.config/agents/skills/` |

For a different location, pass `--skills-dir "<parent-directory>"` in place of `--agent`. Supply the directory **containing** skill folders. For a requested project install, use the [project directory table](README.md#copy-the-folder-without-a-cli) and an explicit path. Avoid creating duplicates across scopes.

## 2. Install the release

Fetch [install.py](https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/install.py) into a new temporary directory outside the target project. Inspect the script, its source URL and target first. Use Python 3.9+ with the chosen argument. For example, run these commands one at a time from that temporary directory for Claude Code on macOS or Linux.

```sh
python3 -I -B install.py --lang en --agent claude-code --dry-run
python3 -I -B install.py --lang en --agent claude-code
```

On Windows, use `py -3` or a verified Python 3.9+ `python` in place of `python3`. The preview performs no downloads or writes. Check that its destination matches the requested client before installing. The installer verifies the pinned release ZIP against its embedded SHA-256 digest before creating the skill folder. An identical copy is left in place. A differing directory, file or symlink stops installation. Preserve it and report the conflict. Do not elevate privileges, change client settings or use another installer to overwrite a conflict.

If Python is unavailable, inspect the [release](https://github.com/yygqzzk/ai-coding-governance/releases/latest), verify its ZIP against the published digest and copy the complete `ai-coding-governance/` folder into a new destination. For offline use with Python, pass `--archive "<path-to-the-matching-release.zip>"`. Stop on a digest mismatch.

## 3. Verify and hand off

Check for `ai-coding-governance/SKILL.md`, both references, `agents/openai.yaml`, the inventory script and license. Confirm discovery in the active client's skill list or startup context. For example, check `/skills` in Antigravity CLI, `copilot skill list --json` in Copilot CLI or `opencode debug skill --pure` in OpenCode. Report only the matching skill and its source.

If a new session is required, report file installation and discovery separately. Do not launch a paid model task or change the user's project just to test discovery.

Tell the user where the skill is installed and how to start a read-only audit. For example, suggest the following.

```text
Use ai-coding-governance to audit this project's instructions and tests. Cite specific files and suggest improvements. Leave files unchanged.
```
