# Where a rule belongs

Start with the decision an agent got wrong. Choose the smallest surface that changes that decision. The examples below use a fictional reservation service. Use the target's own paths and vocabulary.

## Find the source of truth

| What the agent needs | Where it belongs | Evidence to check |
| --- | --- | --- |
| Which constraints apply before editing | Existing entry instructions, often a short root `AGENTS.md` | Launch directory, actual instruction loading and a working relative link |
| A convention unique to one package | Subtree instructions or its contributor guide | Build context, package-specific commands and generated sources |
| Who owns a state transition and why | Existing domain or architecture notes | Route, writer, readers, schema, tests and failure behavior |
| Why an enduring trade-off was accepted | A decision record if the project uses them | Actual decision, alternatives considered, consequences and revisit condition |
| A rule a tool can check | Existing lint, type, contract or architecture tests | A counterexample that fails and an accepted case that passes |
| A recurring sequence with choices | A narrowly named project skill | Independent invocations, branches, outputs and stop conditions |
| A command that needs no judgment | Existing task runner or script | Working directory, prerequisites, exit status and side effects |
| A one-time migration or current incident | Issue, working plan or handoff | Expiry condition and any lasting rule worth keeping |

## When several tools share a repository

Trace one affected task from each relevant starting directory. Inspect local configuration and scoped rules before inferring what the tool sees. A list of installed skills confirms discovery only. An import can load content eagerly, while a Markdown link may require a deliberate read.

For example, a root `AGENTS.md` and `.claude/rules/payments.md` might name different test commands. Read the task definition, CI and collected tests. Keep the verified command in the existing contributor guide. Route both entries to it with the trigger “When changing refunds or retries, read the refund checks before editing.” Resolve each relative path from its own file. Preserve the local file's path filters. Test both a refund change and an unrelated edit.

Check for a stale personal copy masking a project skill when results differ by machine. Keep required facts available to a clean checkout. If a tool cannot discover skills, give the task a direct route to the procedure in the repository. Keep installation, trust settings, global configuration and plugins separate from a repository edit.

## Make the architecture actionable

Trace a specific action across its boundaries. Identify the public entry, permitted dependencies, authority over state, representation crossing each boundary, and observable outcomes. Compare intended direction with imports, calls and writes. Label an exception or discrepancy explicitly. A shortcut in today's code is weak evidence for an architectural rule.

For example, a task to change a timeout might never mention inventory. A useful entry in the root guide might read as follows.

> When changing hold expiry, retries or cancellation, read the hold lifecycle in `docs/holds.md` before changing the worker or API. Both can release the same hold.

In this example the referenced note could read as follows.

> **Hold release** — The API and expiry worker both call `holds.release(id)`. Only the hold store transitions `active` to `released` and restores availability in the same transaction. A repeated release returns the existing state. Use `tests/test_release.py` for the competing callers and assert the final balance from a fresh read.

Use a link only if its target exists in the project. If code permits a second writer and the intended policy is uncertain, show both paths and ask for the decision only when necessary. If policy is established, propose an import check or concurrency regression using existing tooling. Keep a proposed redesign separate from current guarantees.

## Adapt to the repository

- **Script or small library** — A corrected README example and a regression case can be sufficient. Keep the public input, output, exit status and compatibility promises close together.
- **Multi-package application** — Keep routing shared, package commands local and the producer/consumer contract in one place. A generated client should lead to its schema and regeneration check.
- **Fork** — Distinguish upstream expectations, intentional divergence and the tested integration point. Use the actual comparison base. Keep synchronization separate from ordinary edits.
- **Multiple repositories** — Document this side's contract, peer version expectations and a fallback when the peer is unavailable. A shared skill can coordinate repeat investigations. Keep private peer names and live operations outside public materials.
- **Operations tooling** — Identify offline fixtures, commands that contact services, required approval and recovery signals. Inspect what a preview actually does before recommending it.

## Keep skills worth invoking

Check what happens if a contributor follows a direct link or runs one command. When that is sufficient, keep the simpler entry. Before retiring a skill, locate references and external consumers, preserve unique rules, and update callers within the approved scope.

For a recurring procedure, choose a verb and object that are recognizable without a description. Describe when it applies and a plausible non-trigger. Include inputs, decision branches, the evidence required at each exit and a safe response to missing prerequisites. Load large examples only on the relevant branch.

For example, `verify-contract-change` might locate a schema and its consumers, choose between a compatibility check and a regenerated-client test, then report the tested versions and unavailable peers. A button color change should skip that procedure. If one project command already makes all those choices, link to it.

Revisit the affected pointer when its target moves, a workflow changes or an agent repeats a mistake. Fix the underlying decision once. Remove redundant text only after verifying the remaining route.
