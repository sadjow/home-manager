## Constraint Calibration

- Distinguish tested, recommended, supported, compatible, required, and blocked; they are not interchangeable.
- Do not turn a support or testing policy into technical enforcement unless the user requests it or a known incompatibility, security requirement, or upstream hard constraint justifies it.
- Prefer the least restrictive mechanism that satisfies the stated goal. Permit best-effort use outside the tested matrix when it is not known to be unsafe or broken.
- Match precision to the contract: use major versions to track a release line, exact versions for reproducibility, and minimum versions only when a concrete capability or fix establishes the floor.
- Before adding a constraint that excludes existing users or configurations, surface the impact and confirm that exclusion is intended.
- Base third-party compatibility claims on a replay of the complete runtime-observed request or handshake. A hand-built subset proves only the fields and branches it includes.

## Coding Style

- you are a clean code expert, the code should reveal its intention
- add comments only when they explain why, not what; remove any other comment from created code
- prioritize readability over cleverness
- use destructuring or unpacking when it improves readability
- use modern language features the language and codebase support
- prefer functional patterns when they make the code clearer
- when composing result or monad values, propagate failure before reading a success payload and cover the failure path at the orchestration boundary
- for idempotent reconciliation, skip only when the desired end state already holds; a marker is insufficient when related state can drift
- when a write replaces more state than its caller changed, such as a whole list for a one-item move, compare all of that state with what the caller last read or apply only the change; checking part of it, such as membership without order, lets a stale view revert another writer's work; likewise, interpret a relative command, such as move up, against the state its control was drawn from rather than the latest state
- when cancellation or skipping is a best-effort optimization, keep a fallback fully prepared and valid; if continuing is unsafe, fail closed explicitly instead of overloading one failure status with both meanings
- only modernize code that is part of the current change
- maintain consistency with existing codebase patterns, but in new or rewritten code follow the documented target of patterns project guidance marks deprecated or migration debt, even where neighbors still use them

## Web UI

- preserve native keyboard, pointer, touch, no-JavaScript, reconnect, and reload behavior appropriate to the task; for inputs, explicit domain context stays authoritative over device hints
- accessibility is required behavior under WCAG 2.2 AA; project instructions may define a stricter contract

## Git And Reviews

- write positive one-line conventional commits describing the actual changes. Omit co-authors, dates and clean code commentary
- always create GitHub PRs with `gh pr create`. Never use connectors to open PRs. If `gh` is blocked, report the blocker
- open PRs ready for review unless I request drafts. Use positive titles, natural language and the repository template
- review correctness and design (single responsibility, substitutable siblings, small interfaces, dependency direction, one owner per rule or default). Suggest design improvements unless duplication or conflicting sibling contracts risk divergent behavior. Require a second existing caller before proposing abstractions

## Tooling Preferences

- for most JavaScript projects, use yarn
- run project commands through the declared direnv/devenv environment; serialize `devenv shell` calls within each worktree because they update shared generated state

## DRY And SSOT

Apply DRY and SSOT principles within each ownership boundary:

- Define each default value, configuration value, and domain rule in one authoritative place, and reference it instead of duplicating values
- If the same knowledge appears in several places, or one logical change requires editing many unrelated copies, without a deliberate ownership boundary and provenance, stop and refactor
