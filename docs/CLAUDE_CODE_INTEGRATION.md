# Claude Code Integration

The module `home/claude-code.nix`:

1. Creates a stable wrapper at `~/.local/bin/claude` that prevents permission resets and passes
   `--allow-dangerously-skip-permissions`, so bypass permissions mode stays selectable with
   Shift+Tab even when a session starts in another `defaultMode`
2. Manages authored Claude configuration from `home/claude/`, including instructions, settings, agents, commands, and hooks
3. Leaves authentication, transcripts, projects, caches, downloaded plugins, and other runtime state writable under `~/.claude`
4. Preserves the mutable `~/.claude.json` file during Home Manager switches
5. Installs a command for each isolated profile in `home/claude/profiles.nix`

See `home/claude/README.md` for the managed and runtime ownership boundary.

## Instruction Discovery

The repository's [AGENTS.md](../AGENTS.md) owns shared project guidance. Claude Code
2.1.277 was verified to load it directly with the default
`claude-md-or-agents-md` setting. Keep the repository root free of a `CLAUDE.md`
alias, which would take precedence over native AGENTS.md discovery. See the
[release notes](https://github.com/anthropics/claude-code/releases/tag/v2.1.277)
for provider availability.

The [personal instruction sources](AGENT_HARNESS.md#change-my-instructions)
render into `home/AGENTS.md` for macOS. This file is linked at `~/AGENTS.md`
and in every Codex home. The global `~/.claude/CLAUDE.md` imports `~/AGENTS.md` and adds
Claude-specific guidance from `home/claude/CLAUDE.md`. This user-scope import
remains necessary independently of project-file discovery. In a fresh Claude
session, confirm the startup message reports `AGENTS.md loaded` and use `/memory`
to verify the global import appears once. In 2.1.277, `/memory` still labels its
project entry `CLAUDE.md`; that label does not reflect native AGENTS.md discovery.

## Bypass Permissions Mode

Keep `pkgs.claude-code` out of `home.packages`. Home Manager appends `~/.local/bin` to
`PATH` after `~/.nix-profile/bin`, so a profile copy of the binary shadows the wrapper and
sessions started with plain `claude` lose the bypass option. Claude Code offers no settings
key or environment variable for this. The authored `permissions.defaultMode` is
`bypassPermissions`, so every session starts bypassed; the wrapper flag keeps the mode
selectable after switching to a stricter mode, and `skipDangerousModePermissionPrompt`,
which the CLI records once the warning dialog is accepted, stays in the runtime file.

The VS Code and Cursor extensions launch their own bundled binary and read
`claudeCode.allowDangerouslySkipPermissions` from the editor's user settings instead.
Each activation sets it to `true` in those `settings.json` files through
`home/editor-setting.nix` and `scripts/set-jsonc-setting.js`, which uses the pinned `jsonc-parser` from
`pkgs/jsonc-parser.nix` so comments, trailing commas, and layout survive. A file that
already has the value is left untouched; otherwise the previous contents are saved with
the suffix `.home-manager-backup`. Turning the setting off in an editor lasts until the
next switch.

## Debug Logs

Debug logging is off by default. When a session misbehaves, for example with repeated
`Waiting for API response` retries, reproduce the problem in a session started with
`--debug`. The option takes an optional filter, so put it after any subcommand or first
message, which it would otherwise take as that filter:

```bash
claude --debug
ls -t ~/.claude/debug | head -1
```

The session writes `<config dir>/debug/<session-id>.txt`, and isolated profiles log under
their own `CLAUDE_CONFIG_DIR`. The newest file holds the underlying error.

The spinner shows `Waiting for API response · will retry in … · check your network` after
20 seconds without a byte from one response, whatever the cause; the network hint is fixed
text, not a diagnosis. To tell a stalled response from a local network failure, search the
log:

```bash
grep -E 'Stall\] stream_idle|Slow first byte|\[first-byte\]|Stream connection|API error' <log>
```

`[Stall] stream_idle_partial` lines count the seconds since that response's last byte. When
they end in a `Stream connection` line with `ECONNRESET` while other requests in the same
log, such as the `cache_touch` requests sent every 30 seconds, keep completing, the API
closed that one response and the local network is fine. Claude Code then retries the
response on its own.

When no response headers arrive at all, the spinner reads `No response from the API after … ·
retrying once, waiting up to …` and the log has a `[first-byte] no response headers` line.
In 2.1.303 the first wait is `CLAUDE_STREAM_FIRST_BYTE_TIMEOUT_MS` plus one second per 32 KB
of request body, and the single retry waits `API_TIMEOUT_MS` minus one second, which also caps
the first wait. Other requests keep working while one hangs, so pressing Esc and sending the
message again recovers sooner than waiting.

`home/claude/settings.json` sets the first-byte wait to 30 seconds instead of the default 180
and `API_TIMEOUT_MS` to 2 minutes instead of 10, so a hung request fails after about 2.5
minutes instead of 13. Claude Code raises any first-byte value below 10 seconds to 10. Debug
logs from 1,049 healthy requests put the first stream event at 1.4 seconds for the median and
22.7 seconds at most, with 2% beyond 10 seconds, so both waits leave room for slow healthy
responses.

`API_TIMEOUT_MS` is the client timeout for every API call, but it stops once response headers
arrive, so it does not limit how long a streamed response takes. It does cap requests that
return everything at once, including the non-streaming request Claude Code sends after a
stream fails, which otherwise waits 5 minutes: a reply that takes longer than 2 minutes to
produce that way fails and has to be sent again. A run through a proxy that held back every
response confirmed both waits with only the settings file supplying the values: Claude Code
gave up 33 seconds after sending a 75 KB request and 119 seconds into the retry.

Claude Code never deletes these files, so the wrapper removes logs older than
`debugLogRetentionDays` from `home/claude-code.nix` on every launch.

The `claude-wrapper` check, which runs in `nix flake check`, runs the wrapper with a
subcommand to confirm that the caller's first argument reaches Claude Code.

## Known Issues Fixed

- **Permission Reset Issue**: Claude asked for directory permissions after every `home-manager switch` because the nix store path changed. The stable wrapper keeps the executable path consistent.
- **Settings Loss**: Login state and trusted directories are preserved across switches.
- **Configuration Drift**: Author-controlled Claude configuration has one versioned Home Manager source of truth.

## Skill Discovery

`home/agent-skills.nix` owns this configuration's links in `~/.claude/skills`
and in each isolated profile's `skills` directory.
Public skills resolve to the pinned `sadjow/skills` source in the Nix store;
an [explicit profile selection](AGENT_HARNESS.md#select-private-skills) enables
private links to the local checkout. Selected upstream skills retain links to
their installer-managed sources under `~/.agents/skills`.

See [Agent skills](../README.md#agent-skills) for the authoritative installation
paths, update workflow, verification, and migration recovery instructions. Skill
contents are maintained outside this Home Manager repository.

## Isolated Profiles

Each entry under `isolated` in `home/claude/profiles.nix` installs a command that runs the stable wrapper with `CLAUDE_CONFIG_DIR` set to its directory, for example `claude-stackbuilders` with `~/.claude-stackbuilders`. The profile signs in to its own account and keeps its own transcripts, project memory, plugins, and `.claude.json` state, while Home Manager installs the same instructions, settings, agents, commands, hooks, public skills, and remote MCP servers as the default profile. Each profile has its own selection of private skills. Settings changed through `/config` stay in the profile where they were made.

Claude Code [keys the macOS Keychain entry to the configuration directory](https://code.claude.com/docs/en/authentication), so subscription logins in different profiles stay signed in at the same time. That separation does not cover Claude Console sign-ins without an API key, which are stored outside the configuration directory. The editor extensions launch their bundled binary and keep using the default profile.

`remoteControlAtStartup: true` in `home/claude/settings.json` connects each interactive session to [Remote Control](https://code.claude.com/docs/en/remote-control) in every profile. A Team or Enterprise organization can publish its own default, which Claude Code stores under `defaults` in the profile's `policy-limits.json`; an explicit user-scope value outranks that default but not an organization lock or `disableRemoteControl`. Only `settings.json` can turn auto-connect on; a `false` in `settings.local.json` or a project's `.claude/settings.json` turns it off for that scope.

After the first switch that adds a profile, run its command, such as `claude-spireworks` or `claude-stackbuilders`, sign in with `/login`, and confirm with `/status` that the account is the expected one and with `/memory` that the global instructions load once.

## Subagent Definitions

`home/claude/agents` holds the subagent definitions linked into every profile. Each `name` matches its file name in lowercase kebab-case, because instructions and delegation briefs address an agent by that name and a mismatch leaves the reference pointing at no agent. `scripts/check-claude-agents`, which runs in `nix flake check`, enforces the match.

Bodies are thin adapters. They name the skills to load for the assigned boundary and defer to the repository's own instructions, so language and framework practice lives in skills rather than in agent prompts. Each delegated specialist ends with a short delegation contract: it owns only the scope the coordinator names, preserves concurrent edits, returns its validation evidence and remaining risk, and does not commit, push, deploy, or contact external systems without explicit authority. The contract is repeated in each file on purpose: Claude Code loads a body only when that agent runs, and Cursor reads these files without the global instructions, so each definition has to carry it. Update every copy together.

`flow-integrity-reviewer` lists `Edit, Write, NotebookEdit` under `disallowedTools`. A `permissionMode` field cannot restrict a subagent whose parent session runs in bypass permissions mode, but the tool list still applies. The reviewer keeps Bash for git history and searches, so staying read-only there rests on its prompt. Cursor uses its own `readonly` field instead, which stays out of these shared files, so the reviewer is not enforced read-only in Cursor.

## Subagent Models and Effort

Subagents run on Opus, or on Fable 5.2 for the delegations described below, and never on Sonnet or Haiku. `CLAUDE_CODE_SUBAGENT_MODEL` makes Opus the default for subagents, agent-team teammates, and workflow agents that are not assigned a model another way, whichever model the session runs. A model passed when Claude spawns an agent and an agent's `model` field, including `inherit`, take precedence. The built-in Explore and Plan agents keep following the session model, except that Explore runs on Opus when a session signed in with a Claude subscription runs Fable. See the [subagent model order](https://code.claude.com/docs/en/sub-agents#choose-a-model) and the [built-in subagents](https://code.claude.com/docs/en/sub-agents#built-in-subagents).

The default alone does not keep every subagent on Opus, because some built-in definitions name a lower-cost model, and a definition outranks the default. Claude Code [lists](https://code.claude.com/docs/en/sub-agents#built-in-subagents) Haiku for `claude-code-guide` and Sonnet for `statusline-setup`, and `web-fetch` ran on Haiku 5.5 in 2.1.326 sessions whenever Claude passed no `model`. `home/claude/CLAUDE.md` therefore tells Claude to pass `model: "opus"` at spawn for every subagent that is not a specialist. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` would apply Opus without depending on that instruction, but it also [stops Claude from passing a model at spawn](https://code.claude.com/docs/en/sub-agents#run-every-subagent-on-one-model), which the Fable 5.2 delegations need, so it stays unset.

The `opus` alias tracks the current Opus release line, Opus 5.5 today. Anthropic [recommends Sonnet 5.5](https://claude.dev/blog/building-with-claude-sonnet-5-5/) for well-scoped work with a clear spec and a way to check the result, and Opus for complex judgment and long-horizon work, and Claude Code's subagent guide suggests routing tasks to Haiku to control costs. This configuration departs from both on purpose and keeps every delegation on Opus or Fable 5.2, which cost more and take longer per delegation than Sonnet or Haiku. Page fetches through `web-fetch` are the most frequent case.

Fable 5.2 at `high` effort replaces Opus for a delegation that needs an investigation whose path the brief cannot lay out, such as a root-cause diagnosis or an architecture decision, or for work too large to split into bounded briefs. Anthropic [names those cases](https://code.claude.com/docs/en/model-config#work-with-fable) as the ones where Fable's extra investigation and verification pay off. Claude passes `model: "fable"`, which resolves to Fable 5.2 outside Claude apps gateway sessions, and `effort: "high"`. Depending on the plan and seat tier, [Fable usage can bill to usage credits](https://code.claude.com/docs/en/model-config#fable-and-usage-credits), and a session in an Agent SDK application bills them without asking for consent.

Claude Code documents no effort default for subagents alone. A subagent without an `effort` runs at the level `modelSettings` declares for its own model, which is `xhigh` for Opus 5.5 and `high` for Fable 5.2, so an Opus delegation runs at `high` only when its definition sets that level or Claude passes it at spawn. An effort passed at spawn outranks the definition's.

The specialist agents run at `xhigh`. The implementation specialists set `model: opus` and `effort: xhigh`, so the choice does not depend on what Claude passes at spawn or on the session model. The review and harness agents set `model: inherit` and no `effort`, so they follow the session model at the level `modelSettings` declares for it: Opus at `xhigh` under these settings, or Fable 5.2 at `high` in a session switched to Fable 5.2. Agents without a definition here, such as `general-purpose`, agent-team teammates, and workflow agents, take the Opus default when Claude passes no `model`. Probe sessions in 2.1.321 confirmed both levels: a specialist built from the `nix-specialist` definition ran Opus 5.5 at xhigh, and with the variable set to `opus`, a `general-purpose` agent spawned from a Fable 5.2 session with `effort: "high"` and no `model` ran Opus 5.5 at high. Session transcripts from 2.1.326 confirmed the models passed at spawn: `web-fetch` spawned with `model: "opus"` ran Opus 5.5, and a `general-purpose` agent spawned with `model: "fable"` ran Fable 5.2.

The main session runs Opus and does the work itself by default, including changes across several files. Specialists run on the same model as the main session, so handing them implementation saves no model cost and adds a brief and a summary that can each lose detail. The main session delegates implementation only on request, or when independent workstreams can run at the same time without sharing files or decisions. It then checks each subagent's evidence before accepting the result and integrates the work, including when it leads an agent team. Skills that call for reviewers or checkers set their own conditions for starting them.

`home/claude/CLAUDE.md` turns the models and effort levels into delegation guidance. For specialists, Claude passes no `model` or `effort` that lowers the definition, because a value passed at spawn outranks the definition, and passes `model: "opus"` and `effort: "xhigh"` for a specialist whose definition sets neither, such as one a project defines. For every other subagent, built-in agents included, Claude passes `model: "opus"` and `effort: "high"`, or `model: "fable"` and `effort: "high"` for the delegations described above, and never runs one on Sonnet or Haiku. The Agent tool names an effort level only when instructions ask for one, so the guidance has to sit in always-loaded instructions rather than a skill.

Anthropic's [Opus 5.5 guide](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/) recommends having Opus split audits, migrations, and reviews across a large codebase among subagents and "check its evidence before you accept it"; it does not cover mixing models. It also says Opus 5.5 "always thinks before it replies, and it decides how much", and to change effort rather than tell it to think harder. The instructions therefore carry no "think hard" or `ultrathink` lines, and `modelSettings` sets the effort.

Cursor also loads `~/.claude/agents`. It defaults `model` to `inherit` and does not document `effort`, so keep Cursor-only syntax, such as bracketed model parameters, out of these shared files. Its [subagent reference](https://cursor.com/docs/subagents) accepts `inherit` or a specific model ID for `model` and does not say how it treats the Claude alias `opus`, so which model the implementation specialists get in Cursor is untested.

Top-level `effortLevel` reaches only Opus 5, Fable 5.1, and earlier models, and a `modelSettings` entry overrides it, so `modelSettings` declares the effort for current models ([settings reference](https://code.claude.com/docs/en/settings-reference)). `CLAUDE_CODE_DISABLE_ADAPTIVE_THINKING` affects only Opus 4.6 and Sonnet 4.6 and stays unset. `/tasks` shows the model each subagent ran on, and its effort when the definition sets one.

## Context Budget

Always-loaded context is deliberately small. `home/AGENTS.md` loads into every Claude Code and Codex session, and `scripts/check-agent-instructions`, which runs in `nix flake check`, holds it to a word budget. The budget is a chosen review point, not a client limit: Claude Code recommends keeping each instruction file [under 200 lines](https://code.claude.com/docs/en/memory), and Codex reads the global `~/.codex/AGENTS.md` in full, outside the `project_doc_max_bytes` cap that bounds repository instruction files. Studies found that context files do not measurably improve task success ([Gloaguen et al.](https://arxiv.org/abs/2602.11988), [Khatri](https://arxiv.org/abs/2607.27250)) while raising inference cost by over 20% in the first, although agents follow their instructions well; adherence also degrades as instructions accumulate and favors earlier ones ([IFScale](https://arxiv.org/abs/2507.11538)). The file therefore keeps authority, safety, and non-standard practices that no skill or check owns, with authority and safety first. When the check fails, remove guidance that a skill or check already owns, move conditional guidance into a skill, or raise the budget in the same commit with its reason. The check covers each rendered personal projection; project instructions, memory, and the skill listing also load in every session, so compare the whole first-turn prompt with the measurement below.

`home/claude/settings.json` caps each skill listing entry with `skillListingMaxDescChars` and lists skills that are only ever invoked by name as `name-only` through `skillOverrides`, so the listing stays under `skillListingBudgetFraction`. When the listing still exceeds the budget, Claude Code silently drops descriptions starting with the least-used skills, so an important skill can lose its routing text without any warning; `/context` shows the listing size and `/skill-doctor` shows which skills cost most. `communicate-as-servant-leader`, `explain-and-present`, `make-wording-precise`, and `review-pr-collaboratively` are `user-invocable-only` instead, which hides them from Claude so they apply only when invoked with `/<skill>`.

Skills that a particular repository never needs belong in that repository's ignored `.claude/settings.local.json` as `"skillOverrides": {"<skill>": "off"}`, not in the global settings: personal skills stay available elsewhere and the project's own skills keep their descriptions. The same file takes `disabledMcpjsonServers` for a `.mcp.json` server the project does not use.

Measure the first-turn prompt from the project directory before and after a change:

```bash
claude -p 'Reply with exactly: ok' --model haiku --no-chrome --output-format json \
  | jq '.usage | .input_tokens + .cache_creation_input_tokens + .cache_read_input_tokens'
```

Pass `--settings <file.json>` to try an override without applying it. Denying a built-in tool through `permissions.deny` does not remove it from the prompt; `enableWorkflows: false` does remove the Workflow tool. Agent frontmatter must be valid single-line YAML; an invalid file is skipped silently. Check with `/doctor` or `/skill-doctor`.
