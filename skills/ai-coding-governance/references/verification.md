# Choosing checks and interpreting results

## Build a plan from behavior

Start from the requested outcome and the repository's own required checks. Read the actual command definitions, working directories, toolchain versions and CI conditions. A documented command can exist but select the wrong tests or run with a different configuration.

For change-based selection, establish the intended comparison base locally. Include relevant committed work, staged and unstaged edits, renames, deletions and new files. Separate pre-existing work without resetting it. If the base is missing or the working tree mixes tasks, state what you can compare and widen checks where impact is uncertain. Follow callers, shared dependencies and data flows beyond file patterns.

Pick applicable rows. Use the project's tools and name the observable result. Respect a read-only request throughout.

| Risk | Useful evidence | A common blind spot |
| --- | --- | --- |
| Guidance or skill changed | Resolve links and anchors, confirm symbols and task names, replay a matching and unrelated request | A valid file can describe a removed option or unreachable workflow |
| Local defect | Reproduce with an input that fails before the fix, then rerun it and adjacent cases | A filtered run can select zero tests |
| Public API, shared types or generated client | Exercise a producer and consumer with success, error and compatibility examples | Generated output can compile against a stale schema |
| State, concurrency, money or access | Check actual persisted state after a retry, denied operation or interrupted write | A successful response can hide duplicate effects |
| UI or form | Interact at the real entry, inspect requests and visible result, exercise failure and refresh | Rendering a component alone misses persistence |
| Migration or runtime change | Use an isolated supported engine for fresh setup, upgrade from representative old data and recovery where supported | A substitute engine can hide locking and constraint differences |
| Build, CI or deployment instructions | Validate offline configuration and artifacts, compare documented flags to their consumers | A dry run can still connect to a service |

A local stub proves only the behavior it implements. Keep missing peer, browser, database or platform checks visible. Keep required pre-merge checks distinct from the authority to merge or release.

## Add enforcement where it pays

- When a repeatable mistake has a deterministic signal, extend the existing check near its owner. Show a safe failing example in isolation and prove a valid case still passes. Avoid modifying live data or an unrelated working tree.
- For documentation drift, start with the actual broken link, command, configuration key or referenced symbol. Prefer an existing validator. An extensive custom parser needs recurring failures to justify its upkeep.
- When choosing tests is the recurring problem, expose a planning step that explains each selection, the base, missing prerequisites and a broader fallback. Keep automated selection overridable by behavioral impact. Use the same definitions locally and in CI.

## Judge the evidence

Check exit status, case counts, skipped conditions and relevant assertions. Compare failures against the same check on an isolated known base with equivalent dependencies and configuration when feasible. Compare the actual failure signatures. If a baseline is unavailable, mark attribution unknown. Keep unrelated failures in the report and fix any regression introduced by this work.

For example, a concise handoff for a fictional service could say the following.

> The old guide routed hold expiry only to the worker. The new link also reaches the cancellation path and its shared writer. I walked both entry points and verified the link. The two release unit tests passed. The concurrency test skipped because its database was unavailable, so simultaneous release remains unverified. A copy-only request bypassed the workflow in a manual walkthrough.

Keep this evidence in the handoff unless the project already stores it. Refresh affected results if files, configuration or the comparison base change.
