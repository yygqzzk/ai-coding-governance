# AI Coding Governance

[简体中文](README.zh-CN.md) · [Skill](skills/ai-coding-governance/SKILL.md) · [Try the examples](evals/README.md) · [Contributing](CONTRIBUTING.md)

Help coding agents find the right code, preserve architectural boundaries and run tests that actually cover their changes. This [Agent Skill](https://agentskills.io/specification) works from real tasks in your repository. It can audit first or apply changes within a scope you choose.

## Ask your coding agent to install

Paste this into an agent that can access the web and write local files.

```text
Install ai-coding-governance for my current tool and verify discovery. Follow https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/INSTALL.md
```

Open a fresh session in your project and try this.

```text
Use ai-coding-governance to review this project's instructions and tests. Show where an agent could miss a caller or run the wrong checks. Leave files unchanged.
```

## Try it without installing

```text
Read https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md and use it to audit this project. Give me the highest-impact fixes with evidence. Do not install anything or change files.
```

If the agent cannot fetch the link, attach the [guide](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md) and provide the relevant project files.

## Install with a script

The [installer](install.py) uses Python 3.9+ and the standard library. It checks the SHA-256 of the pinned release ZIP, keeps identical copies and refuses to replace local edits or links. The commands below install in `~/.agents/skills/`. For Claude Code, add `--agent claude-code` at the end of the Python command, before the closing `)` on macOS and Linux. See [all destinations](INSTALL.md) for other tools.

**macOS and Linux** — Review the installer before running the command.

```sh
(f=$(mktemp) && trap 'rm -f "$f"' EXIT && curl -fsSL https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/install.py -o "$f" && python3 -I -B "$f")
```

**Windows PowerShell** — Use the Python launcher.

```powershell
$file = New-TemporaryFile -ErrorAction Stop
try {
    Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/install.py' -OutFile $file.FullName -ErrorAction Stop
    py -3 -I -B $file.FullName
} finally {
    Remove-Item -LiteralPath $file.FullName
}
```

To preview a location after downloading the script, run `python3 -I -B install.py --dry-run`. Open a fresh session and check for `ai-coding-governance` in your tool's skill list.

## Other installation methods

### Install with the skills CLI

This option installs from the repository's default branch. With Node.js 22.20+, run these commands **from the target project**. The first lists the available skills. The second installs for Claude Code. Replace `claude-code` with your [agent identifier](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).

```sh
npx skills@1.11.0 add yygqzzk/ai-coding-governance --list
npx skills@1.11.0 add yygqzzk/ai-coding-governance --skill ai-coding-governance --agent claude-code --copy
```

### Copy the folder without a CLI

Extract the [release ZIP](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.zip) or use a local checkout. Copy the complete [skill directory](skills/ai-coding-governance/) into the tool's project skills directory. The final path should end in `ai-coding-governance/SKILL.md`. Check for an existing copy first. The [installer test](tests/check_install.py) checks these project destinations.

| Project directory | Installer targets |
| --- | --- |
| `.agents/skills/` | Codex, Pi, Antigravity CLI, GitHub Copilot, OpenCode, Cursor, Gemini CLI, Cline, Amp |
| `.claude/skills/` | Claude Code |
| `.windsurf/skills/` | Windsurf |
| `.roo/skills/` | Roo Code |

A successful copy proves the files reached the expected directory. Confirm discovery in your tool's skill list and [try a real task](evals/README.md). Global paths, invocation syntax and automatic selection vary by tool and version.

<details>
<summary>Which clients have actually listed the skill?</summary>

Local discovery checks on 2026-12-17 used the following clients. These checks did not run model tasks.

| Client | Observed in |
| --- | --- |
| Claude Code 2.1.328 | Session initialization command list |
| GitHub Copilot CLI 1.0.103 | `copilot skill list --json` |
| OpenCode 1.19.4 | `opencode debug skill --pure` |
| Codex CLI 0.178.0 and bundled engine 0.178.0-alpha.5 | `codex debug prompt-input` |
| Pi 1.10.0 | Resource loader skill list |
| Antigravity CLI 1.5.32 | `/skills` menu |

</details>

<details>
<summary>Link a development checkout for tools that read ~/.agents/skills/</summary>

Run from this repository's root. Keep the checkout in place. The link command refuses to overwrite an existing destination.

```sh
python3 -I -B - <<'PY'
from pathlib import Path
source = Path("skills/ai-coding-governance").resolve(strict=True)
dest = Path.home() / ".agents" / "skills"
dest.mkdir(parents=True, exist_ok=True)
(dest / source.name).symlink_to(source, target_is_directory=True)
PY
```

</details>

### Use a file or attachment

If your agent can read files, point it to [SKILL.md](skills/ai-coding-governance/SKILL.md) and keep the adjacent references accessible. For a single attachment, download the [standalone Markdown guide](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md) or build it from the source checkout with Python 3.9+.

```sh
python3 -I -B scripts/package_skill.py
```

Attach `ai-coding-governance.md` (under `dist/` for local builds) as task guidance and supply the relevant project files. The guide includes the references and license. The ZIP in the same directory contains the complete installable folder. A chat without repository access can assess only the material supplied.

## Example requests

> Audit our project guidance without editing files. Trace a recent fix across packages. Where would a coding agent miss a caller, violate an architectural rule or run the wrong tests? Give evidence and the smallest useful repair.

> Improve project instructions and regression tests for our recurring timeout bugs. Keep production code unchanged. Run relevant checks and list missing integration evidence.

**Example.** An expiry worker and a cancellation endpoint can release the same seat. The project guide mentions only the worker, and its test command silently selects zero tests. A useful fix connects both callers to the state owner, corrects the command and checks both event orders. For a one-file CLI, fixing a stale README example can be the entire change.

## How it works

1. **Trace a task.** Follow a visible outcome through its entry points, dependencies, state owner and tests. Surface conflicting evidence about intent.
2. **Route by decision.** Keep shared constraints and task links near the entry point. Put local differences near the code. Document the reason behind an architectural boundary once.
3. **Choose what earns maintenance.** Enforce mechanical constraints in existing checks. Reserve project skills for recurring work that involves judgment. Keep working guidance intact. See the [placement guide](skills/ai-coding-governance/references/placement.md).
4. **Verify by risk.** Follow behavior beyond changed paths. Check what actually ran and identify skipped, blocked and untested outcomes. See the [verification guide](skills/ai-coding-governance/references/verification.md).
5. **Replay the decision.** Can a fresh agent find the right owner and test now? Does unrelated work still take the short route?

Read-only audits are the default when intent is unclear. The harness enforces permissions. Implementation follows the requested scope and grants no authority for production access, application redesign or publishing.

## Optional inventory

The skill works without this helper. The [script](skills/ai-coding-governance/scripts/inventory.py) uses Python 3.9+ and local Git inside worktrees. It lists counts and sample paths for guidance, skills, build files, CI and likely tests.

```sh
python3 -I -B skills/ai-coding-governance/scripts/inventory.py /path/to/project --limit 5
```

Git mode includes present tracked and non-ignored untracked files. Plain directories lack Git ignore filtering. Both modes skip symlinks and common dependency and build directories. The helper uses names, reads no source bodies and runs no project tasks. Paths can still be sensitive. Review output before sharing. Counts are approximate signals for investigation.

## Contributing

See [the contributor guide](CONTRIBUTING.md) for packaging, validation and behavioral evaluation. The design draws on [Harness engineering](https://openai.com/index/harness-engineering/) and [Evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills).

## License

The [MIT License](LICENSE) permits commercial use and modification. Include the copyright and permission notices in all copies or substantial portions of the software.
