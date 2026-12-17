# Contributing

A useful change fixes a decision a coding agent gets wrong. Share the smallest anonymized reproduction, the observed mistake and the result that would demonstrate improvement. Keep private code, logs and credentials out of issues and fixtures.

## Where changes belong

- Keep [the skill](skills/ai-coding-governance/SKILL.md) usable when copied on its own. Use standard [Agent Skills metadata](https://agentskills.io/specification). Keep client-specific metadata optional. Put any new runtime files on the explicit list in [the packager](scripts/package_skill.py).
- Use [the placement guide](skills/ai-coding-governance/references/placement.md) for architecture and workflow decisions. Use [the verification guide](skills/ai-coding-governance/references/verification.md) for evidence and checks. Keep references one link from the entry.
- For a compatibility change, name the client version, project or personal scope and observed behavior. A new client generally needs an installation example or test. Add a client-specific adapter only when a reproducible problem requires one.
- Keep [English](README.md) and [Chinese](README.zh-CN.md) installation examples aligned. After a release, test the public install in an empty project and compare the downloaded files with the tagged source.

## Validate the package

Run from the repository root. Offline checks use Python 3.9+ and Git. They exercise the fixtures, local links, isolated copies, installation collisions, ZIP contents and standalone guide.

```sh
python3 -I -B -m unittest discover -s tests -v
python3 -I -B scripts/package_skill.py
```

The [CI workflow](.github/workflows/check.yml) also installs the [reference validator](https://github.com/agentskills/agentskills/tree/main/skills-ref) into a Python 3.11+ environment, tests project installs through the [skills CLI](https://github.com/vercel-labs/skills), and builds both artifacts. To repeat the network-dependent checks locally, use a disposable Python environment and Node.js 22.20+.

```sh
python3 -m pip install 'https://codeload.github.com/agentskills/agentskills/tar.gz/83021e2be457a9b6679148719c1f6074f0ad975e#subdirectory=skills-ref'
skills-ref validate skills/ai-coding-governance
python3 -I -B tests/check_install.py
python3 -I -B tests/check_readme.py
```

## Maintain the installer

The [installer](install.py) uses the published ZIP. The README commands for the skills CLI pin the corresponding commit. Keep the pinned version and digest unchanged until the next release asset exists. For a new release, compare the downloaded ZIP with the tagged skill files, update `VERSION`, `SHA256` and any changed filenames, then run the online installer in a disposable directory. Check an identical second install and a modified copy. Never point the download at a moving archive with a fixed digest.

Keep both agent guides ([English](INSTALL.md) and [简体中文](INSTALL.zh-CN.md)) aligned with the installer. Update the full source commit in both READMEs when advancing the release pin. Verify each new client's personal directory separately from the project-level CLI tests.

The [README check](tests/check_readme.py) serves the checked-out installer on loopback and runs both languages' commands with disposable home directories. It checks failed downloads, repeat installs and the project lockfile against the pinned commit. CI uses Bash on Linux and Windows PowerShell 5.1, PowerShell 7 and CMD on Windows.

## Evaluate behavior

Replay one relevant [case](evals/README.md) and an unrelated change. Separate installer results, client discovery, manual walkthroughs and actual model observations. For a model comparison, use matched starting files and settings with and without the skill. Report skipped checks and the observable difference. Opening a pull request does not require a paid model run.

## Design references

These projects informed specific decisions in this repository. Links are pinned to the revisions reviewed.

| Project | Practice adapted here |
| --- | --- |
| [mattpocock/skills](https://github.com/mattpocock/skills/blob/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3/scripts/check-frontmatter.mjs) | Catch metadata parsing failures before distribution |
| [mattpocock/skills installation](https://github.com/mattpocock/skills/blob/0cf239c83ccd814b53e8d526dd7bef0e9a49aca3/README.md#installation-30-second-setup) | Pick a single installation method and pin both the CLI and the skill commit for project copies |
| [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/tests) | Test client compatibility independently of the core workflow |
| [anthropics/skills](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/references/schemas.md) | Pair realistic prompts with observable expectations |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/evals/README.md) | Include near-misses that should bypass the skill |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/blob/18e8440f8e9eebe072fe1617bf19af957e942a97/.github/workflows/agent-skills-discovery.yml) | Check distributable artifacts before release |
