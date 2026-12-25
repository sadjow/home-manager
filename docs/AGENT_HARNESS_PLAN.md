# Agent harness implementation plan

Keep the same personal working style across accounts. Give each team a reviewed,
reproducible set of workflows. Keep unpublished experiments out of shared
repositories, other accounts, VM provisioning and the Nix store.

## Decisions and progress

- [x] Split communication, safety and engineering guidance into portable sources.
  Add personal tools and one host layer for the Mac or a personal Linux VM.
  Keep the generated Mac projection at the existing live path. Check for drift
  and measure each projection against the existing context budget. Keep project
  guidance in the project, with short routes to its own documentation.
- [x] Use explicit pairs of profile and skill in a local selection file.
  Migrate old shared links without deleting skill sources or unrelated files.
  Include isolated Codex homes. Keep the default empty. A private dependency,
  such as the AWS profile workflow, needs a deliberate selection before use.
- [x] Provision the official pinned Rex Linux package for the developer account.
  Prefer labeled Rex sessions on both hosts. Keep tmux available on the VM.
  Keep editor integration and the 1Password helper on the Mac.
- [x] Connect the development VM to the Mac's Rex host list and verify a
  selectable remote session. Use pinned SSH with agent forwarding off.
  Keep network changes separate from provisioning. Preserve existing access.
- [x] Support organization-owned catalogs and explicit project adoption at a
  reviewed Git revision. Preserve local project guidance. Generate native
  discovery paths and check for drift on a clean checkout without a network.
- [x] Make always-loaded instructions, file and action routes, automatic skill
  selection, explicit invocation and omission distinct. Document which parts
  depend on model behavior. Use deterministic checks for required outcomes.
- [x] Support individual experiments in a fresh private directory, including
  local artifacts for a personal cloud workspace and Claude uploads. Keep
  publication, account changes, team promotion and enrollment separate.
- [x] Run the isolated tests and Nix checks, build the Mac generation, evaluate
  Linux, verify effective discovery, and record any remaining live checks.

## Ownership and rollout

1. Host tools and personal configuration live in Home Manager. The personal
   public catalog stays pinned. The private checkout, selections and experiment
   artifacts stay outside this repository. Work in one organization must not
   depend on another organization's internal package, credentials or paths.
2. A project owner chooses the organization revision and reviews the resulting
   files in the project. A fresh clone must work without the contributor's
   accounts or machine. A project may maintain an independent adaptation.
3. Try a new workflow against positive and negative examples in a private
   workspace. Review the exact files before transferring them. Choose an
   account whose administrators may see that work. Share only after a
   separate decision. Keep a personal workflow personal indefinitely if useful.
4. Keep upgrades reversible. Preserve edited VM instructions, unrelated links
   and existing sessions. Check the actual state after any failed change
   before retrying. Keep the existing Mac installation until the generation
   and the effects of unrelated pending edits have been reviewed.

## Validation record

- The legacy behavior failed an opt-out regression with a live shared link.
  The isolated migration check now passes, including invalid selections,
  renames, conflicts, failed creation and repeated runs.
- Codex app-server discovery in two temporary homes listed each profile's own
  skill and the shared skill. Neither profile saw the other's private skill.
- A synthetic OpenCode 1.19.0 home discovered a skill in the default Claude
  directory. [Client discovery paths](AGENT_HARNESS.md#select-private-skills)
  can overlap. Keep experiments outside the default directories when other
  clients on that machine must not discover them.
- Restoring a draft's missing `SKILL.md` after opting out used to reactivate
  the workflow. The opt-out regression now checks the installed command's
  local link inventory and preserves unrelated links.
- The old Linux payload reproduced the Mac helper leak. The projection test
  now checks portable rules, host exclusions and preservation of remote edits.
- A synthetic organization catalog and a fresh clone passed offline validation
  on both Mac and Linux. Both isolated Codex clients discovered the selected
  team workflows. Only the selected profile listed the private trial. The
  explicit invocation policies and path globs were checked in generated files.
- The review reproduced an interrupted sync on a conflicting parent, changed
  file permissions, dropping a manual-only policy and reactivating stale
  links after a missing checkout returned. Regression tests cover each case.
- The offline check rejects missing or stale instruction blocks and reversed
  markers. A project's selection owns its path filters. Private trials warn
  about omitted Codex metadata, avoid profile directories and keep files
  owner-only. Updating a team script preserves its restricted permissions.
- Creating an isolated profile with a shell umask of 022 previously blocked
  later Linux provisioning. New profiles use mode 700. Tests also cover
  invalid destinations, a broken Rex link, per-profile setup, and sending
  Linux instructions from a second checkout with the same Mac projection.
- The Mac flake checks and generation build passed. The activated generation
  preserved the prior Git module while separate Git edits were in progress.
  The VM received the Rex and harness profiles separately. The VM's Git,
  account credentials, T3 preferences and storage were outside this rollout.
- Isolated provisioning tests cover two failing optional profiles, a broken
  private selection during an instruction refresh, moving or retiring a
  packaged skill, and a Rex version mismatch. A full run completes the core
  installation first and reports any remaining profile failures. The installer
  leaves a running server in place when versions differ.
- Rex 1.0.1 answered over pinned SSH. The personal systemd socket was enabled
  with lingering active. The CLI host list, Mac app list and session picker
  were checked separately. The client and service skills and startup hooks
  were present across two Codex and three Claude profiles. Installation does
  not establish that every client approved or executed its hook.
- Only the pre-existing AWS profile workflow was retained in the two default
  personal profiles on each machine. The shared and isolated profile directories
  had no managed private links after activation. Local recovery records remain
  outside this public repository.

## Instruction review, 2026-12-25

The Mac and Linux projections each dropped 104 words. The portable export
dropped 58. Authorization, privacy, evidence, accessibility, the AWS
read-only default and communication preferences still apply at their
original scopes.

1. [Project commands](AGENT_HARNESS.md#scope-project-commands) follow the
   checkout's environment and package manager. The shared rule protects
   commands that regenerate the same worktree state. No team repository
   needed an edit.
2. [Engineering](../home/instructions/engineering.md) keeps the general
   rule for writes and relative commands. The existing `reorderable-list-ux`
   skill owns the examples. The Linux harness now includes it and
   `improve-project-agent-harness` from the same pinned catalog as the Mac.
   Check discovery before removing instructions on future hosts, since a
   failed installation can leave updated instructions without a skill.
3. [Personal guidance](../home/instructions/personal.md) retains editing
   authority, the scope of authorized pushes and the private destination
   restriction. The [maintenance skill](../.agents/skills/manage-agent-harness/SKILL.md#maintain-and-publish-skills)
   covers validation, publication and downstream adoption. Each catalog
   owns its contributor checks.

The Nix check failed on the missing Linux skill before the selection changed.
On each host, temporary homes linked to the installed public skills showed
both skills in two Codex and three Claude Code discovery checks. Both clients
found the project maintenance skill in a test checkout and omitted it in
an unrelated checkout. These checks exercise discovery. They do not measure
automatic selection in live sessions.

The reviewed commands are active on both hosts. The Mac switch used an
isolated copy that preserved the active Git module and writing preferences.
The VM received only the harness refresh. The base and Rex profiles stayed
on their previous revisions. The rendered instructions matched each host,
and disposable homes passed opt-in, opt-out with a temporarily missing
skill file, owner-only permissions and manual invocation policy checks.

A separate read-only walkthrough covered shared and independent worktrees,
pnpm, a stale reorder, alphabetical sorting, commit-only authorization,
unverified private destinations and a team-specific lesson. No catalog
publication or account change was part of the walkthrough.

Authoring references checked for this review include the
[Agent Skills format](https://agentskills.io/specification),
[Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) and
[Claude skill authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).

## Project changes and instruction edits

The [portable rules](../home/instructions/safety.md) cover the first edit to
each project in a task. Name the project in chat and explain the change and
its purpose before editing. One notice can cover several named projects.
If another project comes into scope, announce it before its first edit.
Read-only work and existing approval requirements are unchanged.

Keep essential rules and links in the entrypoint, project details in project
docs and conditional workflows in skills. The [personal profiles](../home/instructions/personal.md)
on Mac and Linux also route instruction creation and edits to
`improve-project-agent-harness`. Previously only audits had that route.
The portable export works without the personal skill. The writing-only
export stays separate.

Both hosts matched their rendered instructions. On each host, fresh test
homes showed the rules in two Codex profiles and skill discovery in three
Claude Code profiles. Each installed Claude Code profile imported the
personal instructions once. In a disposable copy, a Codex agent without
the conversation history reported announcing the edit and consulting the
skill before changing the project’s `AGENTS.md`. The only change was a link
to this plan. This example does not guarantee compliance in future sessions.

## Next decisions and recovery

- Use [the operating guide](AGENT_HARNESS.md) for selection, a private trial,
  an account export or a new team catalog. For a new organization, choose an
  owner and a repository, review one workflow and adopt it in one consenting
  project. Run the matching and non-matching cases before expanding.
- Cloud product behavior has been checked against the linked documentation.
  No real private skill was uploaded. No managed cloud workspace, organization
  repository or team project was changed. Live cloud selection, hook approval,
  model behavior and VM recovery after reboot remain separate checks.
- Keep the host alias, firewall receipt, session label and recovery procedures
  in the private machine record. On network changes, validate the route
  before changing access. No automation widens the firewall or grants agent
  forwarding. Never assume an earlier IP approval covers another address.
- To opt out, remove a profile line and reconcile. To undo a team release,
  restore its reviewed project snapshot. To undo a host rollout, compare the
  previous generation and the current private selection first. An older
  generation may automatically expose every private skill again.

See [skill ownership and lineage](AGENT_HARNESS_SKILL_LINEAGE.md) and
[Linux recovery](REMOTE_LINUX.md).
