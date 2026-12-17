# Choosing checks and interpreting results

Identify what each check should prove. A **false green** occurs when a check passes but skips what it was meant to verify.

## Plan checks from behavior

- **Read actual definitions** — Start from the requested outcome and required checks. Inspect command definitions, working directories, toolchain versions, and CI conditions.
- **Establish change scope** — Anchor change-based selection to the local comparison base. Include in-scope commits, staged and unstaged edits, renames, deletions, and new files. Isolate pre-existing edits while leaving them intact. When the base is missing or the tree mixes tasks, state what you can compare and widen checks where impact is uncertain.
- **Follow behavioral impact** — Trace callers, shared dependencies, and data flows beyond modified files.

For each applicable risk, identify the project check and its observable result.

| Risk | Useful evidence | Common blind spot |
| --- | --- | --- |
| Guidance or skill changed | Follow links and anchors to the intended symbols, commands, and constraints from each relevant entry | A valid link leads to a retired flag, or pruning drops a rule no test enforces |
| Local defect | Reproduce with a failing input before the fix, then rerun it and adjacent cases | A filtered command runs zero tests and exits successfully |
| Public API, shared types, or generated client | Exercise producer and consumer on success, error, and compatibility cases | Generated output compiles against a stale schema |
| State, concurrency, money, or access | Inspect persisted state after a retry, denied action, or interrupted write | A success response hides duplicate effects |
| UI or form | Exercise the real entry point, inspect requests and visible result, test failure and refresh | Component-only rendering misses persistence |
| Migration or runtime change | Run fresh setup, upgrade from representative old data, and recovery on an isolated supported engine | A substitute engine hides locking and constraint differences |
| Build, CI, or deployment instructions | Validate offline config and artifacts; compare documented flags to their consumers | A dry run still contacts a live service |

**Stubs prove only what they implement.** Keep missing peer, browser, database, or platform checks visible, and keep required pre-merge checks distinct from merge or release authority.

## Add enforcement where it pays

- **Deterministic bugs** — Extend an existing check near the owner when a repeatable mistake has a deterministic signal. Prove a failing counterexample and passing valid case in isolation so live data and unrelated edits stay untouched.
- **Documentation drift** — Start from the broken link, command, config key, or symbol. Prefer an existing validator; build a custom parser only when recurring failures justify its upkeep.
- **Fragile test selection** — For recurring selection errors, show the chosen tests, comparison base, missing prerequisites, and a broader fallback. Share the selection logic between local runs and CI and allow overrides for behavioral impact.

## Judge the evidence

- **Check exit status and coverage** — For tests, confirm which cases ran, counts, skips and their reasons, and the key assertions. For linters, type checkers, and validators, verify the inputs and active rules. For builds, inspect the expected artifacts.
- **Attribute failures carefully** — Compare failures against the same check on an isolated known base with matching dependencies and config, comparing actual failure signatures. Mark attribution unknown when no baseline is available. Keep unrelated failures visible and fix every regression introduced by this work.
- **Keep results fresh** — Recheck after configuration or comparison-base changes. Record evidence in the handoff unless the project already stores it.

**Example handoff (fictional reservation service):**

> The old guide routed hold expiry only to the worker. The new link also reaches the cancellation path and its shared writer. I walked both entry points and verified the link. Both release unit tests passed. The concurrency test skipped because its database was unavailable, so simultaneous release remains unverified. A copy-only request bypassed the workflow in a manual walkthrough.
