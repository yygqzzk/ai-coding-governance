# Where a rule belongs

Use the sections that match the task, repository, and tools. Adapt the fictional examples to the project's paths and vocabulary.

## Source-of-truth map

| What the agent needs | Where it belongs | Evidence to verify |
| --- | --- | --- |
| Pre-edit constraints | Entry instructions (often a short root `AGENTS.md`) | Launch directory, actual loading, working relative links |
| Package-only convention | Subtree instructions or package guide | Build context, package commands, generated sources |
| State transition owner and why | Domain or architecture notes | Route, writer, readers, schema, tests, failure behavior |
| Enduring trade-off rationale | Decision record (if used) | Decision, alternatives, consequences, revisit condition |
| Mechanically checkable rule | Existing lint, type, contract, or architecture tests | Failing counterexample and passing valid case |
| Recurring workflow with choices | Narrowly named project skill | Triggers, branches, exit evidence, stop conditions |
| Mechanical command | Existing task runner or script | Working directory, prerequisites, exit status, side effects |
| Cheap lookup | Config, scripts, or `--help` | The agent can find it directly |
| One-time migration or incident | Issue, working plan, or handoff note | Expiry condition and any lasting rule to promote |

## Prune bloated and stale guidance

- **Check what still applies** — Verify that a command, path, or migration is obsolete before removing its instructions. Check whether the underlying rule moved to a new owner.
- **Remove cheap lookups** — Cut copied file trees and flag lists when the project exposes them directly. Keep hard-to-find ownership, rationale, exceptions, and pitfalls.
- **Test uncertain advice** — Drop generic reminders like “write clean code” when they change no decision. If unsure, compare the same task with and without the rule under matching conditions. Keep consequential safeguards until evidence supports removal.
- **Consolidate duplicates** — Keep only shared constraints in always-loaded instructions. Route specialized tasks to one maintained source. Before removing a copy, verify each affected tool can reach the rule and any unique exceptions.

For example, when replacing copied build instructions with a link to the package guide, retain an undocumented prerequisite until the guide covers it.

## Reconcile multiple tools

- **Verify actual loading** — Trace one affected task from each starting directory. Inspect local config and scoped rules before inferring what a tool sees. A listed skill proves discovery only; an import may load eagerly while a Markdown link requires a deliberate read.
- **Stay portable** — Give tools without skill discovery a direct path to the procedure. Use plain file paths when native links or commands are unavailable. Add a tool-specific file only for a demonstrated gap.
- **Separate project and machine state** — Create or update project files within the authorized scope so a clean checkout works without personal configuration. If results vary by machine, check for a stale personal skill. Treat installation, trust settings, global config, and plugins as separate tasks.

If `AGENTS.md` and `.claude/rules/payments.md` disagree on refund checks, compare the task definition, CI, and collected tests. Keep the verified command in the contributor guide. Link both entries to it for refunds and retries, preserving the scoped rule's path filters.

## Make architecture actionable

Trace one concrete action across boundaries and record only hard-to-discover invariants:

- **Anchor ownership to checks** — Document public entries, permitted dependency direction, state authority, boundary representation, business meaning, and exceptions, each tied to a source file and check.
- **Compare intent against code** — Check stated boundaries against real imports, calls, and writes. Label discrepancies explicitly; a shortcut in today's code is weak evidence for a rule.
- **Resolve ambiguity safely** — Link only to existing files. If code allows a second writer and policy is unclear, show both paths and escalate only when needed. If policy is established, propose an import check or concurrency regression using existing tooling. Keep proposed redesigns separate from current guarantees.

**Example:** A timeout change might never mention inventory. A short root pointer can read:

> When changing hold expiry, retries, or cancellation, read the hold lifecycle in `docs/holds.md` before changing the worker or API. Both can release the same hold.

And the referenced note:

> **Hold release** — API and expiry worker both call `holds.release(id)`. Only the hold store transitions `active` to `released` and restores availability in one transaction; repeated release returns the existing state. Run `tests/test_release.py` for competing callers and assert final balance from a fresh read.

## Adapt to repository shape

- **Script or small library** — Fixing a README example and adding a regression case often suffices. Co-locate public inputs, outputs, exit status, and compatibility promises.
- **Multi-package app** — Keep cross-package routing at the root, package commands local, and each producer/consumer contract in one place. Link generated clients to their schema and regeneration check.
- **Fork** — Separate upstream expectations, intentional divergence, and tested integration points against the real comparison base. Keep upstream sync separate from routine edits.
- **Multiple repositories** — Document this repo's contract, peer version expectations, and an unavailable-peer fallback. Use a shared skill for repeat investigations; use fictional placeholders in public docs and keep private peer names and live operations internal.
- **Operations tooling** — Label offline fixtures, commands contacting live services, approvals, and recovery signals. Inspect what a preview actually executes before recommending it.

## Keep skills worth invoking

- **Prefer simpler entries** — Keep a direct link or single project command whenever it reaches the right result on its own.
- **Design crisp triggers and exits** — Name with a self-explanatory verb-object pair. Define triggers, a plausible **non-trigger**, inputs, branches, exit evidence, and a missing-prerequisite fallback. Disclose large examples only on the relevant branch.
- **Maintain routes** — Revisit pointers when targets move, workflows change, or agents repeat a mistake.
- **Retire skills safely** — Locate all references and external consumers, preserve unique rules in their new source of truth, and update in-scope callers before retiring a skill.

**Example:** `verify-contract-change` earns its keep by locating a schema and consumers, choosing between compatibility and regenerated-client checks, and reporting tested versions alongside unavailable peers—while a button color change acts as a **non-trigger**. If one project command already makes those choices, route to it instead.
