# Agent instructions and skills

Choose who should receive a change before deciding when the agent should use it.
An instruction that must be present in every request belongs in the selected
instruction file. A workflow that needs a checklist, examples or tools belongs
in a skill. Use permissions, tests or CI for outcomes that must be enforced.

## Where to make a change

| Audience | Source | How it reaches the agent |
| --- | --- | --- |
| One machine | [Mac](../home/instructions/macos.md) or [Linux](../home/instructions/linux.md) | Only that host's rendered instructions |
| My accounts | [Communication](../home/instructions/communication.md), [safety](../home/instructions/safety.md), [engineering](../home/instructions/engineering.md) | Both personal machines, or a selected export for cloud accounts |
| My personal machines | [Personal tool routes](../home/instructions/personal.md) | Added to Mac and personal Linux, omitted from portable exports |
| My public workflows | [Personal public skills](https://github.com/sadjow/skills) | Pinned Mac installation, selected portable dependencies on Linux |
| One or more of my profiles | Private checkout and local selection on each host | Links in just those profiles |
| A single experiment | A private trial directory or local ZIP | Explicitly selected session or account |
| One project | Project `AGENTS.md`, docs and project-owned skills | Committed in that project |
| Multiple projects in one organization | Organization Git catalog | Each project adopts a reviewed revision and commits its selected files |

Personal files in **this repository are public**. Keep client details, private
skill names, real hosts, secrets, connection receipts and account-specific
selections elsewhere. A developer's personal installation must never be needed
to build or use a team project.

## Choose a delivery path

A skill owns a workflow. An optional plugin bundles related skills. A
marketplace lists plugins. Keep always-loaded instructions small and
maintain account preferences separately. A plugin install does not make
a rule apply on every request.

| Audience | Source and adoption |
| --- | --- |
| Personal, reusable | [Public skills](https://github.com/sadjow/skills) installed individually or selected in the personal marketplace |
| Personal, unpublished | Local trial, private plugin ZIP, or a separately approved private personal marketplace with its own access |
| One organization | An organization-owned private catalog and marketplace with independent maintainers and permissions |
| A specific project | [Pinned project selection](#share-a-workflow-through-an-organization) with the files available in every clone |

Use a distinct marketplace name per owner. The [public marketplace](https://github.com/sadjow/agent-plugins)
appears as `sadjow-plugins` in both clients. The source catalog owns the
[release procedure](https://github.com/sadjow/skills/blob/main/docs/plugins.md).
Follow the [plan](AGENT_HARNESS_PLAN.md#plugin-distribution)
for rollout status. Keep just one delivery method per skill per profile.
The Mac already links the pinned public skills. Installing the same plugins
there can produce duplicates. A plugin release leaves the Nix pin unchanged.

### Local and VM installation

Start with an empty test profile and run the commands for the desired
client. For a local preview, set `market` to the generated directory.

```sh
market=https://github.com/sadjow/agent-plugins.git

codex plugin marketplace add "$market"
codex plugin add personal-context@sadjow-plugins
codex plugin list --marketplace sadjow-plugins --json

claude plugin marketplace add "$market"
claude plugin install personal-context@sadjow-plugins
claude plugin list --json
```

Start a fresh session. Confirm the expected names in one profile and
their absence in another. Try a matching task, a nearby task and a request
that should not select a skill. Explicitly invoke a writing skill in a
profile that installed `personal-writing`. Remove or disable a test plugin
with `codex plugin remove personal-context@sadjow-plugins` or
`claude plugin disable personal-context@sadjow-plugins`. A separate project
copy or Home Manager link remains available.

For ongoing updates, register an approved Git URL instead of a local
preview. In [Claude Code](https://code.claude.com/docs/en/plugins/install)
choose the marketplace's auto-update setting for that account. In Codex,
install the desired plugins first, then opt a **Git marketplace** into
refresh on this machine. A refresh affects the enrolled marketplace as a
whole. Plugin installation stays with the client.

Keep the local file `~/.config/agent-harness/plugin-updates` at mode 600.
Use one line per profile and marketplace. Supply exactly the HTTPS source
registered in that profile. This example opts the default Codex profile
into updates for the public marketplace.

```text
codex sadjow-plugins https://github.com/sadjow/agent-plugins.git
```

Run `agent-harness update-plugins` to test. The command checks all sources
against Codex before refreshing any of them. It runs
`codex plugin marketplace upgrade NAME` in each selected home.
It never adds a marketplace or installs a plugin by name.
Refreshes run in order and can partially succeed on a
network failure. Check each affected profile before retrying. Delete a line
to stop future refreshes. A missing or empty selection runs no client.

After Mac activation the [launch agent](../home/agent-skills.nix) checks
once per day while the user session is active. For a Linux VM with the
updated harness, use the same command manually or install these two user
units in `~/.config/systemd/user/` after making a local selection.

`agent-plugin-updates.service`

```ini
[Unit]
Description=Refresh selected Codex plugin marketplaces

[Service]
Type=oneshot
Environment=PATH=%h/.local/bin:%h/.nix-profile/bin:/usr/bin:/bin
ExecStart=%h/.local/bin/agent-harness update-plugins
```

`agent-plugin-updates.timer`

```ini
[Unit]
Description=Check enrolled Codex marketplaces daily

[Timer]
OnCalendar=daily
Persistent=true

[Install]
WantedBy=timers.target
```

Run `systemctl --user daemon-reload`, then
`systemctl --user enable --now agent-plugin-updates.timer`.
Check `systemctl --user list-timers`.
Use `systemctl --user disable --now agent-plugin-updates.timer` to stop it.
The VM keeps its own choices and Git access. Never copy a Mac credential
store or personal selection to provision a team machine.

### Cloud plugin enrollment

- **Personal Claude.** In [Plugins](https://claude.ai/plugins), use
  **Add marketplace** with an approved GitHub repository, then choose
  **Sync automatically** and install only the desired plugins. A private
  source requires GitHub access. Check the selected account and a fresh
  [Claude Code cloud session](https://code.claude.com/docs/en/plugins/install).
  [Claude's marketplace guide](https://claude.com/docs/plugins/overview)
  describes the personal switch.
- **Personal ChatGPT and Codex Cloud.** Download the desired
  [plugin ZIP](https://github.com/sadjow/agent-plugins/releases/latest).
  When available, choose **Add ZIP file** in the intended account.
  Import each desired version separately.
  A [personal ZIP import](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)
  is a copy without ongoing updates. Verify the plugin in a
  [Codex Cloud chat](https://learn.chatgpt.com/docs/plugins#check-a-plugin-in-an-existing-codex-cloud-chat).
  Retain the [private trial](#cloud-accounts) option for a client without
  plugin import.
- **Claude Team or Enterprise.** A workspace owner connects the GitHub App
  to the organization's private or internal repository. Choose initial
  availability and opt into [default branch webhook sync](https://claude.com/docs/plugins/org-sync).
  Check the [team's plugin policy](https://support.claude.com/en/articles/13837433-manage-plugins-for-your-organization)
  before setting defaults or requiring a plugin.
- **Managed OpenAI workspace.** An administrator imports the organization's
  GitHub marketplace. [Marketplace management](https://learn.chatgpt.com/docs/enterprise/plugin-management)
  supports daily sync and **Sync now**. Check individual import results,
  access and installation policy. An invalid update can leave an old version
  available. Retire access explicitly when removing a plugin.

Account enrollment, sync, installation, discovery and model behavior are
separate checks. Use synthetic examples for the first cloud test. Keep
genuinely private experiments out of managed accounts and organization
catalogs, even if only one member would initially see the plugin.

## Change my instructions

Edit the Markdown fragments in [home/instructions](../home/instructions).
The [renderer](../scripts/render-agent-instructions) owns their order. Run from
the Home Manager checkout. Regenerate through a temporary file so a failed
command cannot empty the live instructions.

```sh
tmp=$(mktemp home/.AGENTS.XXXXXXXX)
./scripts/render-agent-instructions macos > "$tmp" && mv "$tmp" home/AGENTS.md
bash scripts/check-agent-instructions
./scripts/render-agent-instructions linux
```

The checked-in [Mac projection](../home/AGENTS.md) is generated. Every managed
Codex home links to it, including isolated accounts. Every managed Claude Code
profile imports `~/AGENTS.md` once through its own `CLAUDE.md`. Changes to the Mac
projection are live through those links. Start a new session to verify them.
Linux gets its own rendered file through [the provisioner](REMOTE_LINUX.md).
The provisioner checks the Mac projection and preserves hand-edited VM files.

Use `./scripts/render-agent-instructions communication` to get just the writing
preferences. Use `./scripts/render-agent-instructions portable` for the three
portable fragments. Review them for the destination. Place the selected text
in each account's personal instructions if available, or provide it privately
for the task. Do not paste personal guidance into a shared project. The
[Claude account settings](https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features)
apply across that account. Separate accounts require separate configuration.

## Scope project commands

Use the setup instructions, package manager declaration, lockfile and CI
commands for the checkout you are working in. If they disagree, check the
workspace or subproject that owns the command before installing dependencies.
Keep the exact invocation in that project's `AGENTS.md` or linked setup guide.

For a project that uses Yarn inside devenv, a suitable project rule is
“Run tests with `devenv shell -- yarn test`. Serialize `devenv shell` calls
in this worktree because they regenerate shared state.” A project using
direnv can document how to enter its environment once. A project declaring
npm or pnpm keeps its own commands. Independent worktrees can run in parallel
when their generated state and test data are separate.

## Maintain personal workflows

Before the first edit to each project in a task, tell the user in chat which
project will change, what you plan to do and why. Existing permissions still
apply. A read-only inspection needs no edit notice.

Use `improve-project-agent-harness` for project audits and before creating
or editing agent instructions. Use `evolve-agent-harness` to retain lessons.
Follow the [catalog publication workflow](../.agents/skills/manage-agent-harness/SKILL.md#maintain-and-publish-skills)
when preparing a release. An experiment can stay private indefinitely.

The [Linux harness](../flake.nix) includes both maintenance skills and
`reorderable-list-ux`. That skill covers saving manual moves, stale controls
and conflicting edits. Sorting by a field does not need it. The portable
export keeps the general write and concurrency rules even in a session
without any personal skills.

## Select private skills

Maintain the private checkout at `~/.config/skills-private` outside Home Manager.
Use a private directory with mode 700. Author each workflow under
`skills/NAME/SKILL.md`. A new directory is a draft. A missing or empty
`~/.config/agent-harness/private-skills` selects nothing. Keep this text file
local with mode 600. Create it without overwriting a prior selection.

```sh
mkdir -p -m 700 "$HOME/.config/agent-harness"
(umask 077 && touch "$HOME/.config/agent-harness/private-skills")
```

Put one profile and existing skill directory name on each line. These names
are examples. Repeat a name for each account that should discover it.

```text
# My two personal accounts
codex personal-writing
claude personal-writing
# A trial limited to a single isolated account
claude-spireworks local-review-experiment
```

Use `codex`, `claude`, an isolated profile directory without its leading dot
from [Codex profiles](../home/codex/profiles.nix) or
[Claude profiles](../home/claude/profiles.nix), or `cursor` for its user-wide
directory. Reconcile with `agent-private-skills` on that machine. Remove a line
and rerun to opt out. Changes inside a selected skill are live. For a rename,
change the directory and selection together before reconciling.

Mac activation and Linux harness installation run the same reconciler. It
checks the selection before writing links. It creates missing profile
directories with mode 700 and preserves existing permissions. It retires matching
legacy links, including shared links and dangling links, without deleting the
sources. Each successful selection records its links in the private, host-local
`~/.local/state/agent-harness/private-links` file. Opting out retires these
links even when `SKILL.md` is temporarily absent. If both the file and the
record are missing for an existing directory, review the link before
restoring the skill. The command preserves such links and prints a warning.
An invalid selection, including a missing checkout for a selected skill,
stops reconciliation and can fail a Mac switch. Correct it and rerun before
relying on an opt-out.
Roll back by restoring the intended profile lines and rerunning the command.
Do not restore the old shared links.

The selection controls where links are created. Several clients can read the
same directory. Codex sees `~/.agents/skills` across profiles, so the installer
rejects `agents` as a private destination. [OpenCode](https://opencode.ai/docs/skills/)
also reads `~/.claude/skills`. [Cursor and Grok Build](https://cursor.com/docs/context/skills)
document compatibility with both `~/.claude/skills` and `~/.codex/skills`.
Their user-level directories can serve multiple accounts. Use a private trial
or a dedicated profile after checking the other clients' discovery paths.
Use separate OS accounts or machines if another process must be unable to
read the files.

If a workflow is required before a sensitive action, enable it in the intended
profile on that machine. For example, AWS work pauses when the required
profile-selection workflow is missing. No provisioning command sends the
private checkout or the Mac's selection to the VM.

## Try a skill without enrolling a profile

Use fresh paths outside repositories and agent discovery directories. The
commands use only the named private skill and individual support files that
you choose. These commands keep all files local.

```sh
parent=$(mktemp -d "$HOME/agent-trial.XXXXXXXX")
agent-harness trial my-checklist "$parent/lab" --include references/check.md
agent-harness claude-zip my-checklist "$parent/my-checklist.zip" --include references/check.md
agent-harness plugin-zip my-checklist "$parent/plugin.zip" --include references/check.md
```

The trial is a snapshot with native discovery paths for both clients. Open
that directory in a fresh session. Invoke `$my-checklist` in Codex or
`/my-checklist` in Claude Code. Repeat with `--mode auto` in another new
directory to check implicit selection. Only the owner can read the trial
files by default. If the skill has a Codex adapter, pass
`--include agents/openai.yaml` to keep its metadata. A manual trial warns
when it substitutes a minimal explicit-invocation policy. An automatic trial
requires the existing adapter and rejects a manual-only policy.

Use `plugin-zip` to package one skill for a personal plugin trial. It uses
the same manual default, opt-in support files and activation checks as
`trial`. The root contains a Claude-compatible plugin manifest. To try a
new version, pass `--version 0.2.0` and choose a new ZIP path. Check the
contents before importing it. ZIP files are readable by anyone who gets
a copy. Use `claude-zip` for the separate Claude.ai skill uploader. Its
portable format omits the coding clients' invocation controls.

For a personal experiment next to a team project, run
`claude --add-dir "$parent/lab"` from the project for that session. For
Codex, open the private lab and supply a sanitized project example, or grant
access to the lab with `codex --add-dir "$parent/lab"` and explicitly request
the exact `SKILL.md` by path. Additional directory access in Codex does not
guarantee discovery. Keep experiments outside the project even when its
ignore rules would hide them. Remove trial artifacts after use.

### Cloud accounts

- **Codex Cloud.** [Cloud environments](https://learn.chatgpt.com/docs/environments/cloud-environments)
  discover repository skills. Local personal skills do not sync. For a private
  trial, review the lab, use a separate repository with access limited to you,
  choose **Only me** for the environment, and verify repository and workspace
  access separately. Use synthetic examples. An environment setting cannot
  hide a branch from other readers of that repository.
- **Claude Code in the cloud.** Open a separately approved private repository
  containing the lab or project files. Verify the checked-out revision and
  discovery before testing. Check [hosted session setup](https://code.claude.com/docs/en/claude-code-on-the-web)
  and any organization restrictions on project skills.
- **Claude.ai chat.** Review the ZIP file list and contents locally. Upload
  only into the intended account using [Claude's skill settings](https://support.claude.com/en/articles/12512180-use-skills-in-claude).
  Repeating this in another account is another sharing decision. The ZIP
  retains portable metadata and support files, omitting coding-client controls.
  Enabled chat skills can be selected automatically. Disable or remove the
  trial after testing. Admins can see names and sharing status. Enterprise
  organizations can download skill files.
- Treat every managed workspace as organization-controlled. Check the
  [managed ChatGPT account access rules](https://help.openai.com/en/articles/20001067-data-access-for-your-managed-chatgpt-account).
  Keep truly private material in a personal account where policy allows it.
  Uploads and task transcripts can outlive a local opt-out.

## Share a workflow through an organization

Use an organization-owned Git repository for reviewed workflows. Keep private
experiments separate. A maintainer can adapt an approved workflow by removing
personal paths, private examples, credentials and dependencies on individual
accounts. Review scripts and tool permissions before adoption. Promotion is
a separate decision. Follow the [ownership guide](AGENT_HARNESS_SKILL_LINEAGE.md)
for an independently maintained project adaptation.

The catalog's committed root `catalog.json` declares its identity. Use a
different identity and checkout for each organization.

```json
{"catalog": "example/engineering"}
```

Place short rules in `instructions/NAME.md` and portable
[Agent Skills](https://agentskills.io/specification) under
`skills/NAME/SKILL.md`. Include a matching lowercase hyphenated `name`, a
specific `description` and the workflow. Keep names distinct across projects,
plugins and personal accounts. Example catalog entries are shown below.

```text
catalog.json
instructions/review-safety.md
skills/example-review/SKILL.md
skills/example-review/references/check.md
skills/example-ui/SKILL.md
skills/example-release/SKILL.md
skills/example-diagnosis/SKILL.md
```

In the consuming project's root, write `.agents/catalog.json`. Replace the
illustrative revision with the full reviewed commit from the catalog. Only
maintainers refreshing snapshots need access to that checkout.

```json
{
  "catalog": "example/engineering",
  "revision": "0123456789abcdef0123456789abcdef01234567",
  "skills": {
    "review-safety": {"mode": "always"},
    "example-review": {"mode": "action", "when": "reviewing a pull request", "files": ["references/check.md"]},
    "example-ui": {"mode": "paths", "paths": ["ui/**/*.tsx", "ui/**/*.css"]},
    "example-diagnosis": {"mode": "auto"},
    "example-release": {"mode": "manual"},
    "example-legacy": {"mode": "off"}
  }
}
```

| Mode | Effect |
| --- | --- |
| `always` | Embed the instruction text in a marked section of the project's `AGENTS.md`. Use sparingly. |
| `action` | Tell the agent when to use the skill in a short project instruction. |
| `paths` | Add a project route and Claude Code's native skill path globs. Codex uses the text route. |
| `auto` | Offer the workflow for model selection. A precise name helps discovery. |
| `manual` | Require explicit invocation through Codex's policy and Claude Code's frontmatter. |
| `off` | Remove the managed package and its route. The entry reserves its project name. Remove it and sync before reusing that name locally. |

The selection owns Claude Code's file filters. Only `paths` installs globs,
using the project's patterns. Other modes and private trials remove source
globs. Review the scope before choosing `auto` for a previously scoped skill.

Keep the project's setup commands, invariants and routes to detailed docs
outside the generated section. If a project already has `CLAUDE.md`, put
`@AGENTS.md` on its own line or use a relative link to `AGENTS.md`. This
adapter supports clients without native shared-file discovery. Home Manager
itself uses native project discovery.

```sh
agent-harness sync /path/to/reviewed-organization-checkout
agent-harness check
git status --short -- AGENTS.md CLAUDE.md .agents .claude/skills
```

Review the selection and lock, guidance, `.agents/skills/NAME` and the relative
directory links under `.claude/skills`. Check new files as well as the diff.
Commit the complete reviewed set in the consuming repository. Teammates,
VMs and hosted tasks need only the resulting checkout. Preserve symlinks
when transferring it. The host configuration, private credentials and the
catalog checkout are unnecessary at runtime.

The installer reads regular Git blobs at the pinned commit. Local edits to
the catalog have no effect. List each needed script, reference and asset in
`files`. Include an existing `agents/openai.yaml` explicitly so that updating
the package cannot silently drop the source policy. A pre-existing destination
or changed managed file stops the sync for review. Resolve it before retrying.
Change the revision to upgrade, or restore a complete previously reviewed
snapshot to roll back. Removing an entry retires its managed files.

The sync command distributes the selected workflows. For CI, separately
vendor a reviewed copy of [the checker](../scripts/agent-harness) as
`tools/agent-harness` in the consuming project. Record its source revision
and install PyYAML through the project's dependency lock. Run
`python3 tools/agent-harness check` from the checkout root. Only a catalog
refresh needs Git and the catalog checkout.
The offline check verifies declared files, executable bits, links and the
managed instruction block against the lock. It requires that block for
`always`, `action` and `paths`, and rejects leftover routes when none apply.
To verify provenance, regenerate
from the approved catalog and review the diff as well. The lock alone cannot
prove who approved a change.

[Codex instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
follow the directory chain at session start. [Codex skills](https://learn.chatgpt.com/docs/build-skills)
and [Claude Code skills](https://code.claude.com/docs/en/skills) have distinct
selection rules. A path or action route guides behavior. It cannot guarantee
invocation or prevent other uses. Put mandatory checks in the relevant CI job
and enforce access with permissions.

## Verify a change

1. Run the tests in this checkout. They use disposable homes, catalogs and VMs
   simulated with directories. Use the Nix checks when Python lacks PyYAML.
2. Verify discovery in a fresh session on the selected profile. Check another
   account for absence. Verify a matching request, a near miss and an explicit
   invocation. For sensitive workflows use a harmless fixture.
3. Check a fresh project clone with no personal skills installed. Repeat on
   each cloud client you intend to support. Record whether files resolved,
   the client discovered them, the model selected them and the result passed.

```sh
bash scripts/check-agent-instructions
bash scripts/check-agent-skills
python3 tests/test_agent_harness.py
python3 tests/test_linux_agents.py
python3 tests/test_provision_linux.py
nix flake check
```

See the [implementation plan and validation record](AGENT_HARNESS_PLAN.md).
