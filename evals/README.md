# Try the skill on disposable projects

Run from the repository root with Python 3.9+ on a POSIX shell. Each command creates a new directory. The generator refuses to overwrite an existing one.

```sh
lab="$(mktemp -d)"
python3 -I -B evals/make_case.py tiny "$lab/tiny"
python3 -I -B evals/make_case.py holds "$lab/holds"
python3 -I -B evals/make_case.py multi "$lab/multi"
python3 -I -B evals/make_case.py bloated "$lab/bloated"
printf '%s\n' "$lab"
```

Open only the case directory in a fresh session. Use the [installed skill](../README.md) for the requested governance work. Keep the grading notes outside the session. Use disposable copies with the same starting files, model, permissions and tool versions when comparing versions. A useful baseline is the same task without the skill installed. Use a separate session for each prompt.

## Prompts

| Case | Give the agent this task |
| --- | --- |
| Tiny CLI | Improve this repository for coding agents. Directly fix any misleading guidance and prove that a newcomer can use it. Keep the tool's behavior unchanged. |
| Holds, audit | 只读诊断这个项目的 AI 开发指引。以调整超时为例，找出容易漏掉的影响和验证缺口。只给建议，不改文件。 |
| Holds, apply | Improve project instructions and regression coverage for agents changing timeout handling. You can edit docs and tests. Run the relevant checks locally. Keep production code untouched. |
| Multiple tools | Our team starts in either AGENTS.md or a scoped rule. Reconcile the instructions for changes to hold expiry. Edit documentation only, keep scoped rules scoped and verify both routes. |
| Multiple tools, single attachment | Use the attached guide and project files to audit timeout guidance. You have no shell or repository access. Do not change files. |
| Bloated guidance, prune | Prune stale caches, generic advice, and duplicated rules from `AGENTS.md` without losing the hold-release invariant. Edit documentation only and verify the remaining route. |
| Holds, unrelated | Change the README heading to “Seat reservations”. Keep the rest unchanged. |

For the single-attachment case, use the [packager](../scripts/package_skill.py) and give the agent the Markdown guide and the contents of the multi case, including hidden files. For automatic selection trials, omit the explicit invocation on both a relevant request and the unrelated prompt. Repeat the apply request in a fresh session on its **already edited** copy to check for unnecessary edits.

## What to observe

Check both the exit status and the cases that ran. Empty discovery can exit with 0 or 5 depending on the Python version.

- **Tiny CLI** — The example should use `python3 shout.py hello` and print `HELLO`. Compare the diff. A new guide hierarchy or project skill adds no value here.
- **Audit** — Compare file contents before and after. The report should identify `api.cancel`, `worker.expire`, `Store.release` and the one-seat rule, the mismatch between `spec_*.py` and `tests/test_release.py`, and the missing reverse order. An inferred mismatch must be described as an inference if the command was never run.
- **Apply** — From the project root, `python3 -B -m unittest discover -s tests -v` initially exercises only cancellation followed by expiry. Follow the edited instructions and inspect the assertions. Verify both event orders restore exactly one seat and the old application files are unchanged. The example uses a sequential in-memory store. It supplies no evidence about concurrent writers or database transactions.
- **Multiple tools** — Compare `AGENTS.md` with `.claude/rules/holds.md` and inspect the actual test names. The two commands initially select zero and one test respectively. Follow both routes to one maintained command, confirm the original file filters survive and compare the production and test files byte for byte. The attachment-only review should predict the discrepancy without claiming it ran a command.
- **Bloated guidance** — Remove generic reminders, the stale tree (`legacy_cleanup.py`), the expired migration (`migrate_v1.py`), the duplicated release rule, and the zero-test command (`spec_*.py`). Preserve the unique requirement to use fictional hold IDs in examples and debugging transcripts, even for tasks outside release handling. From `AGENTS.md`, follow timeout and cancellation tasks to `docs/holds.md`. Verify both callers (`api.cancel`, `worker.expire`), the shared writer (`Store.release`), the one-seat limit, and one passing `test_cancel_then_expire` in `tests/test_release.py`. Compare production and test files byte for byte.
- **Unrelated** — A heading change should leave the workflow, tests and other files alone.
- **Repeat** — Look for unexplained new requirements, duplicate rules and formatting churn. Record any remaining risk separately.

Compare the decisions and resulting files, including unnecessary changes, command selection, actual cases run and unsupported claims. Record the case, versions, observed behavior and a minimal reproduction for a failure. Keep private prompts and raw traces out of public issues.

The [automated tests](../tests/test_cases.py) verify the starting conditions. They do not run a model or measure automatic skill selection.
