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

## Plugin distribution

Use skills as the source of workflows, plugins for optional bundles and
marketplaces for distribution. Keep portable rules in the account or the
project entrypoint. Use CI to enforce required outcomes. Review access
independently of how often an agent selects a workflow.

### Sources and boundaries

| Scope | Maintainer and distribution | Update policy |
| --- | --- | --- |
| This Mac or a personal VM | Home Manager, its host projection and local profile selections | Apply each host separately. Preserve the existing public skills pin. |
| Personal style across organizations | Personal account preferences for essential guidance and an optional writing plugin | Enroll each permitted account. Keep employer-specific material out of this layer. |
| Personal public | [Public skill source](https://github.com/sadjow/skills) and the generated [plugin marketplace](https://github.com/sadjow/agent-plugins) | The source default branch builds the selected bundles. Each profile chooses what to install. |
| Private experiment | Private checkout, explicit profile or disposable trial and an owner-only plugin ZIP | Local by default. Test with synthetic examples in a personal account only after reviewing the upload. |
| Organization | A separate private skills source and private `agent-plugins` repository owned by that organization | Review adoption, licenses and workspace access independently for each organization. |
| Project | Its own instructions, docs and [pinned skill snapshot](AGENT_HARNESS.md#share-a-workflow-through-an-organization) | Review and commit upgrades in the project so a fresh checkout works on a teammate's machine, VM or cloud worker. |

Use `agent-plugins` for the distribution repository because both clients
consume it. Use an owner-qualified name inside the clients, starting with
`sadjow-plugins`. This keeps the existing `sadjow/skills` installer address,
individual skill paths and Home Manager input stable. Avoid installing a
bundle in a profile that already receives those skills another way.

A personal experiment can remain private indefinitely. If automatic Git
sync is useful later, use a separate private personal repository restricted
to the owner and a separately approved selection. Never point an organization
sync at it. A merge there has no route to a team or public release. Promotion
requires an explicit decision, a sanitized change reviewed in the receiving
catalog and a new selection there. Treat managed accounts as organization
controlled, including initially hidden plugins.

### First selection

The [versioned selection](https://github.com/sadjow/skills/blob/main/plugins.yaml) owns membership,
activation and included references. All eight skills below are already
public. The word “personal” indicates intended use, without a promise of
confidentiality.

| Plugin | Included skills | Intended use |
| --- | --- | --- |
| `personal-context` | `next-step`, `explain-pr-at-high-level` | Optional across projects, eligible for implicit selection |
| `personal-writing` | `make-wording-precise`, `explain-and-present`, `communicate-as-servant-leader` | Explicit invocation in Codex CLI and Claude Code |
| `web-quality` | `accessible-web-interactions`, `web-interaction-resilience`, `playwright-reactive-ux-testing` | Optional across web projects, eligible for implicit selection |

Use the [delivery guide](AGENT_HARNESS.md#choose-a-delivery-path) for local
enrollment and [cloud setup](AGENT_HARNESS.md#cloud-plugin-enrollment).
Profile choices live outside Git and Nix. Personal style can follow a user
across organizations without becoming a team default.

### Release and adoption

1. Edit the canonical skill or selection. Check standalone installations,
   the exact file inventory, policies, client discovery and opt-out in
   disposable homes. Pull request validation gets read access only.
2. On a push to the default branch, including a merge, CI builds the
   Claude-compatible marketplace and each plugin ZIP. The selection,
   source revision, file digests and checksums travel with the release.
   The shared version is `1.0.N`, where `N` is the first-parent commit count.
3. After enrollment, a separate job checks the current tip, source and
   destination visibility and existing generated files. A short-lived App
   token can write to the designated repository. An atomic push updates
   its default branch and version tag. The job verifies downloaded release
   assets before publishing the release. A branch sync can happen first.
4. For Claude personal accounts, enable the GitHub marketplace's
   [automatic sync](https://claude.com/docs/plugins/overview) separately.
   For [Claude organizations](https://claude.com/docs/plugins/org-sync),
   connect a private or internal repository and check the default branch
   webhook and initial access policy.
5. [OpenAI workspace imports](https://learn.chatgpt.com/docs/enterprise/plugin-management)
   support daily sync and **Sync now**. Inspect entry-level errors and
   access separately. For [personal ZIP imports](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt),
   keep each version a manual opt-in where the account offers it. Verify
   actual availability in a new cloud session. Never infer it from a CLI test.
6. Claude Code can auto-update enrolled marketplaces. The [Mac job](../home/agent-skills.nix)
   checks the local Codex update list daily after activation. The same
   [command](../scripts/agent-harness) can run under a user timer on Linux.
   No entries means no refresh. A project pin stays fixed until its own
   upgrade is reviewed.

### Implementation and evidence

- [x] Publish the [first marketplace release](https://github.com/sadjow/agent-plugins/releases/tag/v1.0.67)
  from the [committed generator and selection](https://github.com/sadjow/skills/commit/6b216bdb9e4c2b3125323de5819c7013cacbe955).
  The [GitHub Actions validation](https://github.com/sadjow/skills/actions/runs/51844332709)
  passed on Linux. All 49 files matched a Mac build from a fresh clone.
  The default branch and version tag pointed to the same
  [marketplace commit](https://github.com/sadjow/agent-plugins/commit/c80b69aacfdb2ec1df3cbfc68a8531ccb50d964f).
  All six public downloads matched the validated assets, including the
  three plugin ZIPs, manifest, provenance and checksums.
- [x] Preserve standalone installation. Skills CLI 1.12.2 listed 53 skills
  from the published source. The project installations for Codex and Claude
  Code and the global Codex installation of `web-ui-design` matched the
  original files.
- [x] Install all three plugins from the public Git URL in disposable homes.
  Codex CLI 0.179.0 installed eight skills and exposed the five automatic
  ones in prompt input. Claude Code 2.1.354 discovered all eight commands
  and loaded each ZIP separately. The generated writing skills retained
  Codex's explicit policy and acquired Claude's manual flag. The tests
  exercised opt-out without signing into real accounts.
- [x] Exercise two Git versions, retry and rejection of an older build on a
  disposable remote. Simulate a failed release upload, resume missing assets
  and refuse an unrelated draft. GitHub accepted the
  [queue configuration](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)
  that local actionlint 1.7.12 did not recognize.
- [x] Package a synthetic private plugin with both activation controls.
  Check owner-only files and exclusion of unselected content. Exercise
  the Codex refresh with a disposable Git source. An unchanged source
  returned no upgraded roots and no errors. Removing a plugin survived
  refresh. The isolated Mac flake checks and generation build passed.
  Running the generated launch agent command against an isolated home
  updated just the installed plugin. The Linux harness evaluated. These
  tests made no change to a live account or VM.
- [x] Enable [automatic publication](https://github.com/sadjow/skills/blob/6b216bdb9e4c2b3125323de5819c7013cacbe955/docs/plugins.md#enable-publication-once)
  on 2026-12-26. The private GitHub App has contents write access and
  metadata read access only on [the marketplace](https://github.com/sadjow/agent-plugins).
  The installation API listed that repository alone. The source's
  `plugin-release` environment accepts only the `main` branch. Its client
  ID and signing key are scoped to that environment. The repository variable
  `PLUGIN_MARKETPLACE` selects the destination.
- [x] Repeat the first release from the same source revision. The initial
  release was manual. This [manual dispatch on main](https://github.com/sadjow/skills/actions/runs/51946417135)
  passed validation, minted an installation token and ran the publisher.
  The new build matched all 43 files in Git and all six release downloads.
  The branch and tag stayed on the original commit. This verifies a retry
  against an existing release. The next push exercises creation of a new one.

### Remaining rollout and recovery

- [ ] On the next reviewed push or merge to the source default branch,
  confirm the [workflow](https://github.com/sadjow/skills/blob/main/.github/workflows/ci.yml)
  ran on the push, the App advanced the marketplace branch and tag together,
  and the published downloads match the build. Verify downstream sync in
  each enrolled client separately.
- [ ] Pilot one plugin in each personal cloud account with a matching request, a near miss,
  explicit invocation, update and opt-out. Record any difference between
  discovery and actual model selection. Keep account evidence private.
- [ ] Apply the host changes separately. Enable only desired marketplaces
  on profiles without duplicate installations. Confirm the automation
  runs in that profile and a second profile remains unchanged.
- [ ] Before a team pilot, agree on the owning organization, private
  destination, maintainers, installation defaults and first project.
  Confirm access with a member and a nonmember. Review a single project
  adoption independently of workspace-wide distribution.
- For a failed upload, check branch, tag and draft separately. Retry the
  current tip. For a bad version, revert in the source and publish a higher
  version. Remove the publication variable to stop new releases, then
  check queued jobs. Disable or uninstall clients explicitly and revoke
  managed access where needed. Git removal cannot recall imported copies.
  To undo a project change, restore its prior reviewed snapshot.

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
