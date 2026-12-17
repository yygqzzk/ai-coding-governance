# Maintaining AI Coding Governance

For requests to install or try the skill, follow the installation guide in [English](INSTALL.md) or [简体中文](INSTALL.zh-CN.md). For work on the repository itself, use the checks below.

- Keep the [installable directory](skills/ai-coding-governance/) self-contained. A user may copy only that folder. Put maintainer material and test fixtures outside it.
- For a routing or workflow change, replay a relevant [case](evals/README.md) and an unrelated request. Distinguish a manual walkthrough from observed model behavior.
- For installation or invocation changes, keep the [English](README.md) and [Chinese](README.zh-CN.md) instructions aligned.
- Run `python3 -I -B -m unittest discover -s tests -v` from this root. Use fictional inputs for public examples.
