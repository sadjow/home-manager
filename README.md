# Home Manager Configuration

Personal Nix home-manager configuration for macOS (Apple Silicon) that manages user environment, packages, and dotfiles using Nix flakes.

## Features

- 🏠 **Declarative Environment**: Complete user environment managed through Nix
- 📦 **Package Management**: Reproducible package installation across machines
- 🔧 **Development Tools**: Comprehensive development environment setup
- 🚀 **Flake-based**: Modern Nix flakes for better reproducibility
- 🍎 **macOS Optimized**: Specifically configured for Apple Silicon Macs
- 💾 **Binary Caches**: Fast package installation with pre-built binaries
- ⚙️ **Global Direnv**: Universal direnv integration across all terminals and editors

## Quick Start

### Prerequisites

1. **Install Nix** (if not already installed):

   ```bash
   curl --proto '=https' --tlsv1.2 -sSf -L https://install.determinate.systems/nix | sh -s -- install
   ```

2. **Install Home Manager**:

   ```bash
   nix run home-manager/master -- init --switch
   ```

### Installation

1. **Clone this repository**:

   ```bash
   git clone https://github.com/sadjow/home-manager ~/.config/home-manager
   cd ~/.config/home-manager
   ```

2. **Apply the configuration**:

   ```bash
   home-manager switch --flake .
   ```

## Configuration Structure

- `flake.nix`: inputs (nixpkgs, home-manager, darwin, devenv, claude-code) and aarch64-darwin outputs
- `darwin-configuration.nix`: nix-darwin system configuration (hostname, system-level settings)
- `home.nix`: main home-manager configuration importing the modules below and defining packages
- `home/nix/default.nix`: user Nix settings and authentication
- `home/nix/caches.nix`: binary cache catalog applied through Home Manager for all projects
- `home/shell.nix`: zsh with asdf-vm and global direnv hooks for login and interactive shells (`docs/DIRENV_INTEGRATION.md`)
- `home/ssh.nix`: SSH client defaults written to `~/.ssh/config`; host entries stay in the unmanaged `~/.ssh/config.local`
- `home/one-password.nix`: 1Password CLI and `op-shared-session`, which takes `op` arguments and runs `op` in the tmux session `op-shared-session` (`scripts/op-shared-session` and `scripts/op-shared-session-broker`), so that commands started without a terminal reuse one desktop-app authorization; the launchd agent `org.nix-community.home.op-shared-session` starts that session on its own tmux server, so that macOS attributes `op` to no application and does not ask to access data from other apps
- `home/rex.nix`: the `rex` command for the Rex terminal, which is installed by hand in `/Applications/Rex.app` because it updates itself; the module links the command into `~/.local/bin`, keeps Rex's own directory first on `PATH` in shells that Rex opens, sets Rex as the external terminal of Visual Studio Code and Cursor, and installs Rex's skill and session-start hook into every Claude Code and Codex profile (`README.md`, Rex terminal section)
- `home/instructions/` and `scripts/render-agent-instructions` compose personal instructions and the live Mac projection in `home/AGENTS.md`
- `home/agent-skills.nix` installs public skills. `home/agent-tools.nix` packages the workflow commands for Mac and Linux. See [agent instructions and skills](docs/AGENT_HARNESS.md)
- `scripts/provision-linux` and `scripts/install-linux-agents` maintain the personal VM through explicit source lists. See [Linux recovery](docs/REMOTE_LINUX.md)
- `home/claude-code.nix` and `home/claude/`: authored Claude Code configuration (`docs/CLAUDE_CODE_INTEGRATION.md`, ownership boundary in `home/claude/README.md`)
- `home/claude-desktop.nix`: launcher apps and commands that start Claude Desktop with a separate data folder for each isolated Claude Code profile (`README.md`, Claude Desktop accounts section)
- `home/chatgpt-desktop.nix`: launcher apps and commands that start the ChatGPT desktop app with a separate data folder and Codex home for each isolated Codex profile (`README.md`, ChatGPT desktop accounts section)
- `home/editor-setting.nix`: the activation command, shared by `home/claude-code.nix` and `home/rex.nix`, that sets one key in the user `settings.json` of a VS Code family editor through `scripts/set-jsonc-setting.js`
- `home/default-apps.nix`: the activation command that makes Visual Studio Code the macOS default app for code files through `scripts/set-default-app.js` (`README.md`, Default app for code files section)
- `home/desktop-launcher/`: the launcher app builder and icon template that `home/claude-desktop.nix` and `home/chatgpt-desktop.nix` share
- `home/organizations.nix`: organization display names and accent colors shared by `home/t3-code.nix` and the desktop launcher apps
- `home/codex.nix`, `home/codex/profiles.nix`, and `home/codex/launcher.nix`: Codex defaults, isolated profiles, and [folder trust](#folder-trust) at startup
- `home/t3-code.nix`: T3 Code provider instances reconciled into `~/.t3/userdata/settings.json` (`README.md`, T3 Code providers section)
- `.agents/skills/`: skills for this repository only, discovered there by Codex and through the links in `.claude/skills/` by Claude Code

See the [agent harness plan](docs/AGENT_HARNESS_PLAN.md) for rollout and verification.

## Included Packages

### Development Tools

- **Languages**: Ruby, Dart, Node.js (via asdf)
- **Editors**: Neovim
- **Version Control**: Git, GitHub CLI
- **Build Tools**: CocoaPods, FFmpeg
- **Shell**: tmux, direnv, ripgrep, bat

### Utilities

- **Security**: AWS Vault, GPG
- **Network**: nmap
- **AI Tools**: Claude Code (via external flake)
- **Package Management**: Cachix, asdf-vm

### External Flakes

- **devenv**: Fast, declarative development environments
- **claude-code**: AI coding assistant with dedicated Node.js runtime

## Codex permissions

`home/codex.nix` manages the personal Codex defaults in `~/.codex/config.toml`.
Each activation sets Full access: `sandbox_mode = "danger-full-access"` and
`approval_policy = "never"`. This removes command sandbox restrictions and disables
approval prompts governed by that policy. Computer Use app permissions and Locked
Use remain separate controls.

The activation preserves other settings and TOML comments, keeps the file writable
with mode `600`, and saves the previous content to `config.toml.home-manager-backup`
when it changes. An incompatible `default_permissions` selector is removed.
Existing task overrides are unchanged.

In the `config.toml` of each isolated profile, such as `~/.codex-spireworks`, the
activation sets only `cli_auth_credentials_store = "file"` and
`mcp_oauth_credentials_store = "file"`, in the same way. The command
`codex-spireworks` and the ChatGPT Spireworks app then keep their sign-ins to
OpenAI and to MCP servers in that directory instead of the login keychain, which
every profile shares.

See [OpenAI's default permissions documentation](https://learn.chatgpt.com/docs/sandboxing#configure-defaults).

### Folder trust

Codex CLI asks "Trust this folder?" the first time it starts in a project, and it
has no setting that trusts every folder. The commands `codex` and
`codex-spireworks` are launchers built by `home/codex/launcher.nix`. At each
start, the launcher marks the Git repository that contains the current folder as
trusted for that session, or the current folder itself outside a repository. In a
linked Git worktree, the launcher marks the worktree and its main repository.
Codex applies the trusted project's own `.codex` settings without asking.
The launcher keeps these trust decisions in the current session.

When an isolated profile starts in your home directory, the launcher marks
that directory as untrusted. This keeps Codex from treating your personal
`~/.codex/config.toml` and its plugins as project settings. Start in the
project directory to load that project's configuration.

Codex still asks in these cases:

- a folder chosen after the launcher ran, with `--cd` or from inside Codex;
- the ChatGPT desktop app and the editor extensions, which start their own Codex
  binary;
- a new or changed hook, which Codex asks to review before it runs the hook.

## T3 Code providers

`home/t3-code.nix` declares the provider instances T3 Code shows in its Settings
UI: the `claudeAgent` and `codex` instances, the isolated `claude_spireworks`,
`claude_stackbuilders`, and `codex_spireworks` instances built from
`home/claude/profiles.nix` and `home/codex/profiles.nix`, and the
`cursor_spireworks` and `antigravity` instances. Each activation merges them into `~/.t3/userdata/settings.json` with the same
three-way reconciliation as the Claude settings: the file stays writable with
mode `600`, provider fields chosen in the UI survive while the declared fields
are unchanged, and T3 Code reloads the file as soon as activation rewrites it.
The baseline lives in `~/.t3/userdata/.home-manager-settings/`, and the previous
content is saved beside the runtime file with the suffix `.home-manager-backup`.

Provider authentication stays with each CLI's own home directory, so nothing in
the declared settings is secret. To add another isolated Claude Code or Codex
account, add its profile to the matching profiles file and describe its instance
in `home/t3-code.nix`; the instance runs the profile's wrapper command and points
`homePath` at the same config directory.

`cursor_spireworks` uses the Cursor agent's browser login, which the agent keeps
once per machine in the macOS keychain.

The `antigravity` instance is declared enabled with no binary path. T3 Code runs
Google's `agy` command-line runtime, which is a separate installation from the
Antigravity desktop app, and downloads the version it supports into
`~/.t3/tools/antigravity-acp`. After the first activation, open the Antigravity
provider in the T3 Code Settings UI once to install that runtime and sign in with
a Google account; T3 Code keeps the sign-in in its own profile.

T3 Code starts that runtime with its own Gemini directory under
`~/.t3/userdata/providers/antigravity` instead of `~/.gemini`. Started this way,
the runtime does not discover `~/.agents/skills`. At each start, T3 Code links
`config/skills.json` in its own Gemini directory to `~/.gemini/config/skills.json`
and removes any other link it finds in that place, so `home/t3-code.nix` writes
`~/.gemini/config/skills.json` with `~/.agents/skills` as its one entry.
Antigravity threads started in T3 Code after activation list every skill in
`~/.agents/skills`, and a skill added there later is listed in the threads
started after it without another activation. A built-in Antigravity command and
a skill that share a name, such as `grill-me`, are both listed. Because the file
is in `~/.gemini`, an Antigravity runtime started outside T3 Code reads the same
entry.

### Shared Codex daemon

Home Manager installs `codex-daemon-reconcile`. Running it without arguments checks
saved daemon feature overrides against the installed CLI without changing state.
It exits with status 1 when overrides conflict or the check fails.

```sh
codex-daemon-reconcile
codex-daemon-reconcile --restart
```

Use `--restart` when ready to interrupt active or queued work on the shared daemon.
The helper stops the daemon and starts it fresh through Codex's lifecycle commands,
which clear saved session feature overrides. Other daemon settings are left to
Codex to preserve. Desired persistent feature preferences belong in `config.toml`.
`CODEX_HOME` selects the target profile; the default is `~/.codex`.
Home Manager activation does not restart the daemon.

Codex 0.161.0 can retain a stale `api_key_model_discovery` override after a CLI
upgrade. `app-server daemon restart --enable api_key_model_discovery` was observed
to report success while retaining the disabled override. The interactive
“Restart with these settings” action also repairs it. A fresh stop/start avoids
editing Codex's internal settings file directly.
Upstream report: [openai/codex#51787](https://github.com/openai/codex/issues/51787).

After reconciliation, launch `codex` and confirm the compatibility prompt is gone.
Matching versions, `features list`, and a successful restart are insufficient:
CLI defaults, persisted overrides, and the live server handshake are separate
evidence. The helper checks saved overrides and daemon availability; it does not
claim to verify the live feature handshake. If a lifecycle command fails or is
interrupted, check `codex app-server daemon version` before retrying.

## Claude Desktop accounts

`home/claude-desktop.nix` installs one launcher app for each isolated profile in
`home/claude/profiles.nix`: "Claude Spireworks" and "Claude Stack Builders", in
`~/Applications/Home Manager Apps`. Each launcher app starts the Claude Desktop
app installed at `/Applications/Claude.app` as a separate instance whose data
folder is `~/Library/Application Support/Claude-<organization>`, so each instance
keeps its own sign-in. Opening `/Applications/Claude.app` itself still uses
`~/Library/Application Support/Claude`. The commands `claude-desktop-spireworks`
and `claude-desktop-stackbuilders` open the same launcher apps.

Claude Desktop is installed outside Nix and updates itself. A launcher app
contains only a script that runs `/Applications/Claude.app`, so every instance
runs the installed version.

Opening a launcher app while its instance is running starts no second instance.
macOS brings the running instance to the front, and the instance reopens its
window if that window was closed. This behavior was tested with Claude Desktop
18.35363.2.

Home Manager copies the launcher apps into `~/Applications/Home Manager Apps`
(`targets.darwin.copyApps` in `home.nix`) because Spotlight does not index apps
that are links into the Nix store.

Each launcher app has its own icon: the initials of the organization's display
name, such as "S" or "SB", in the organization's accent color on a dark tile.
The icon is drawn from `home/desktop-launcher/icon.svg` with the display name
and the accent color in `home/organizations.nix`. `/Applications/Claude.app`
keeps the Claude icon.

Each launcher app also sets `CLAUDE_CONFIG_DIR` to the profile's config
directory, such as `~/.claude-spireworks`. The Claude Code process that Claude
Desktop 18.35363.2 starts receives that variable and writes its state to that
directory. This was checked with the Claude Spireworks launcher app.

Limits:

- The launcher apps rely on the Chromium switch `--user-data-dir`, not on a
  Claude Desktop feature for several accounts, so a Claude Desktop update can
  change this behavior.
- In the Dock and the app switcher, every running instance shows the name
  "Claude" and the Claude icon. The launcher app names and icons appear in
  Spotlight and Finder. A wrapper app whose files are links into
  `/Applications/Claude.app` is registered under its own name and icon, but
  with Claude Desktop 18.35363.2 its helper processes start only when the
  Chromium sandbox is turned off, so the launcher apps do not use that layout.
- The code of Claude Desktop 18.35363.2 disables local pairing with Claude in
  Chrome for an instance whose data folder is not the default one. This limit
  was read in the code and not tested.
- macOS identifies every instance as the same app, so a sign-in that finishes in
  the browser may return to the wrong instance. This was not tested. Before you
  sign in to one account, quit the other Claude instances.

To add a launcher app for another account, add the account's profile to
`home/claude/profiles.nix` under the name `claude-<organization>` and the
organization's display name and accent color to `home/organizations.nix`.

## ChatGPT desktop accounts

`home/chatgpt-desktop.nix` installs one launcher app for each isolated profile
in `home/codex/profiles.nix`: "ChatGPT Spireworks", in
`~/Applications/Home Manager Apps`. The launcher app starts the ChatGPT desktop
app installed at `/Applications/ChatGPT.app` as a separate instance whose data
folder is `~/Library/Application Support/ChatGPT-<organization>`. The launcher
app also sets `CODEX_HOME` to the profile's Codex home, such as
`~/.codex-spireworks`, so the instance and the command `codex-spireworks` use
the same Codex home. Opening `/Applications/ChatGPT.app` itself still uses the
default data folder and `~/.codex`. The command `chatgpt-desktop-spireworks`
opens the same launcher app.

The launcher app is built by `home/desktop-launcher`, as the Claude Desktop
launcher apps are, so the statements in the previous section about the
installed version, the copy into `~/Applications/Home Manager Apps`, and the
icon also hold for it. Its icon has a light tile, and the Claude Desktop
launcher app icons have a dark tile.

These results come from tests with ChatGPT 26.1123.101703:

- An instance that was started with an empty data folder and an empty Codex
  home ran while the instance of `/Applications/ChatGPT.app` kept running, and
  the new instance reported that it was not signed in.
- The instance that the launcher app starts receives `CODEX_HOME`.
- Opening the launcher app while its instance is running starts no second
  instance.

Limits:

- The launcher app relies on the Chromium switch `--user-data-dir` and on the
  variable `CODEX_HOME`, not on a ChatGPT feature for several accounts, so a
  ChatGPT update can change this behavior.
- In the Dock and the app switcher, every running instance shows the name
  "ChatGPT" and the ChatGPT icon.
- Sign-ins to MCP servers that the instance saved in the login keychain before
  `mcp_oauth_credentials_store` was set to `file` are not moved, so those servers
  can ask for a new sign-in.

To add a launcher app for another account, add the account's profile to
`home/codex/profiles.nix` under the name `codex-<organization>` and the
organization's display name and accent color to `home/organizations.nix`.

## Rex terminal

For a personal Linux server and the Mac session picker, see [Rex on Linux](docs/REMOTE_LINUX.md#rex-and-personal-agent-instructions).

Rex is installed by hand in `/Applications/Rex.app`, because Rex updates
itself. `home/rex.nix` links the `rex` command into `~/.local/bin`, and it
keeps Rex's own directory first on `PATH` in shells that Rex opens.

`home/rex.nix` also makes Rex the external terminal of Visual Studio Code and
Cursor. Each activation sets `terminal.external.osxExec` to
`/Applications/Rex.app` in the user `settings.json` of both editors, in the way
that `docs/CLAUDE_CODE_INTEGRATION.md` describes for
`claudeCode.allowDangerouslySkipPermissions`. Changing the setting in an editor
lasts until the next activation.

With that setting, the editor commands "Open New External Terminal" and "Open
in External Terminal" run `open -a /Applications/Rex.app <folder>`. This was
read in the code of Visual Studio Code 1.148.0 and Cursor 3.29.15. Run by hand
while Rex 1.0.0 was running, that `open` command made Rex open a new tab in the
folder, in a session that was already open.

Limits:

- A debug configuration with `"console": "externalTerminal"` does not start in
  these editors while the setting names Rex. The editors' code runs a program
  in an external terminal only for Terminal and iTerm, and in Visual Studio
  Code also for Ghostty, and reports "'/Applications/Rex.app' not supported"
  for any other app. This limit was read in the code and not tested.
- macOS has no single setting that selects a default terminal, and Rex 1.0.0
  opens folders only. Files such as `.command` files therefore still open in the
  app that macOS assigns to them, which is Terminal unless that assignment was
  changed. Shell scripts open in Visual Studio Code
  ([Default app for code files](#default-app-for-code-files)).

To give another VS Code family editor the same setting, add the name of its
folder in `~/Library/Application Support` to `externalTerminalEditors` in
`home/rex.nix`.

### Rex for Agents

[Rex for Agents](https://www.superlogical.com/rex/docs/automate/agent-skill)
gives a coding agent two things: the `rex` skill, which points the agent to the
guide for the `rex` commands, and a hook that tells the agent, at the start of
each session, that it runs in Rex and in which session and terminal.
`rex skill setup` installs both into one configuration directory for each
agent: the directory that `CLAUDE_CONFIG_DIR` names for Claude Code, and the
directory that `CODEX_HOME` names for Codex.

Each activation therefore runs `rex skill setup` once for every Claude Code
profile in `home/claude/profiles.nix` and once for every Codex profile in
`home/codex/profiles.nix`, the default profiles included. A profile that is
added to one of these files is set up by the next activation. A run that finds
the skill and the hook already current changes no file. When Rex is not
installed in `/Applications/Rex.app`, the activation prints a warning and sets
up no profile.

| Agent | Skill | Hook |
| --- | --- | --- |
| Claude Code | `skills/rex` in the profile's directory | `SessionStart` in the profile's `settings.json` |
| Codex | `~/.agents/skills/rex`, which every Codex profile reads | `SessionStart` in the profile's `hooks.json` |

- **Approval.** Codex skips a new or changed hook until it is approved with
  `/hooks`, once in each Codex profile. Claude Code runs the hook only in a
  folder that is trusted.
- **Session naming.** The activation does not pass `--session-naming`, so each
  profile keeps the choice that it was set up with, and a first setup leaves
  session naming off. To turn session naming on for one profile, run
  `rex skill setup --agent <agent> --session-naming` once with the profile's
  variable set.
- **Claude Code settings.** The hook is stored in the writable `settings.json`
  that `home/claude/README.md` describes. The settings reconciliation keeps
  the hook, because `home/claude/settings.json` declares no `SessionStart`
  hooks. The setup runs after the reconciliation, so the hook would also be
  added again if the repository settings declared that list later.

To read what is installed in one profile, set the profile's variables:

```bash
CLAUDE_CONFIG_DIR=~/.claude-spireworks CODEX_HOME=~/.codex-spireworks rex skill status
```

## Default app for code files

A click on a file link in a terminal opens the file in its macOS default app.
Without a recorded choice, macOS picks one of the installed apps, and the pick
changes when an editor is installed, renamed, or removed.

`home/default-apps.nix` records Visual Studio Code as the default app for the
extensions in `codeExtensions`. Each activation runs `scripts/set-default-app.js`,
which changes only the extensions that open in another app and then checks the
result. Choosing another app in Finder lasts until the next activation.

macOS asks for confirmation of each changed type in its own dialog, so the first
activation on a new Mac shows about 45 of them, and later activations show none.
The script stops waiting 30 seconds after the last answer and prints a warning
with the remaining types. Dialogs that are still open can be answered after that.

- The choice also applies to files that share an extension with code: `.ts` is
  also MPEG-2 video, and `.exs` is also a Logic and GarageBand instrument.
- `.html`, `.svg`, `.csv`, `.txt`, `.log`, and `.swift` are left out, so they keep
  the browser, spreadsheet, text, log, and Xcode apps that open them.
- Files without an extension, such as `Makefile`, are not covered.

## Agent skills

Public skills are maintained in [sadjow/skills](https://github.com/sadjow/skills).
`home/agent-skills.nix` installs the revision pinned by the `skills` flake input
into these discovery directories:

| Consumer | Directory |
|---|---|
| Shared agent discovery | `~/.agents/skills` |
| Codex | `~/.codex/skills` |
| Claude Code | `~/.claude/skills` and each isolated profile's `skills` |
| Cursor | `~/.cursor/skills` |
| Antigravity in T3 Code | `~/.agents/skills`, declared in `~/.gemini/config/skills.json` (see [T3 Code providers](#t3-code-providers)) |

Each public skill has a symbolic link in every directory, resolving to the same
pinned source in the Nix store. The destinations do not contain independent
copies. Edit the public skills repository; installed Nix store files are read-only.
Local checkout edits become installed public skills only after publishing them,
updating the pin, and activating the resulting Home Manager generation.

To adopt a newer published revision:

```sh
nix flake update skills --flake 'path:.'
nix flake check 'path:.'
home-manager build --flake 'path:.#sadjow'
```

A `path:` build includes uncommitted changes. When the worktree has any, compare
the first two paths below before updating the pin: a match means that work is
already active, while a difference means the switch would also activate it. After
the build, the closure difference should list only the updated skills source.

```sh
nix eval --raw 'path:.#homeConfigurations.sadjow.activationPackage.outPath'
readlink -f ~/.local/state/nix/profiles/home-manager
nix store diff-closures "$(readlink -f ~/.local/state/nix/profiles/home-manager)" ./result
```

Activate separately with `home-manager switch --flake 'path:.#sadjow'` when ready.
Home Manager does not run npm or fetch a moving skills branch during activation.
Unmodified upstream skills keep their existing installer-managed source; their
installation commands are in the public repository's upstream catalog.

### Personal instructions, private skills and team workflows

[Agent instructions and skills](docs/AGENT_HARNESS.md) covers the host-specific
instructions, personal preferences, private tests, exports, team catalogs and
activation modes. The [implementation plan](docs/AGENT_HARNESS_PLAN.md) records
what has been verified.

Private skills are opt-in per profile. Author them in the separate private
checkout at `~/.config/skills-private`. Select each profile and skill in
`~/.config/agent-harness/private-skills` on the intended machine. Run
`agent-private-skills` to apply that selection immediately. An empty or absent
selection retires previously managed links. This keeps experiments out of
shared discovery directories and leaves the private sources intact. The
private checkout and selection stay outside Nix evaluation and the store.

Use `agent-harness trial` or `agent-harness claude-zip` for a private test.
Maintainers use `agent-harness sync` and `agent-harness check` for a project's
reviewed organization snapshot. Projects work from their own checkout without
this personal configuration.

### Verify installation

A successful build does not activate its links. After switching, verify the
installed skill files rather than relying only on the checkout or build result:

```sh
bash scripts/check-agent-skills

# Print dangling links in the two discovery directories used by this setup for Codex.
find "$HOME/.agents/skills" "$HOME/.codex/skills" -type l ! -exec test -e {} \; -print

# Replace browser-harness with the skill being investigated.
for directory in .agents/skills .codex/skills .claude/skills .claude-spireworks/skills .claude-stackbuilders/skills .cursor/skills; do
  test -f "$HOME/$directory/browser-harness/SKILL.md" || printf 'Missing: %s\n' "$directory/browser-harness"
done
```

The integration check exercises the configuration and private-link reconciler in
a temporary home; it does not audit the active installation. The filesystem checks
above verify installed paths. Confirm discovery in the client as well, starting a
new task or restarting it if its catalog has not refreshed.

### Recover from migration conflicts

Moving or renaming a skill source can leave an older generation's links dangling.
Build and activate the current configuration after migrating sources. If activation
fails because a real directory occupies a managed skill path, inspect that exact
path and move it to a backup outside the discovery directories before retrying.
Keep the backup until the managed replacement has been verified.

For an obsolete dangling link, inspect its target with `readlink` and confirm that
it belongs to a retired or renamed skill before moving it to the backup. Do not
bulk-delete unrelated links or directories. A failed switch can already have
applied some changes; rerun the switch after resolving the conflict and verify
that it completes successfully.

## Binary Caches

Cache URLs and public signing keys are defined once in [`home/nix/caches.nix`](home/nix/caches.nix). Home Manager uses this catalog to generate the user Nix configuration. It takes effect after activation, including for subsequent builds of this configuration.

After `home-manager switch`, Nix automatically checks these caches for matching packages across projects. Public caches do not require a Cachix token or a separate `cachix use` command. New caches must be registered in the catalog; Nix does not discover a cache from a package name.

Flake-provided configuration is also accepted automatically through the existing `nix.settings.accept-flake-config = true` setting. A cached build must match the exact package derivation and platform; changing inputs can require a local build.

The former Garnix cache is excluded because its hosted service [shut down on July 15, 2026](https://garnix.io/blog/shutting-down/).

Verification:

```bash
# Show only the effective cache URLs and public signing keys
nix config show --json | jq '{substituters: .substituters.value, "trusted-public-keys": ."trusted-public-keys".value}'
```

## Development Environment Integration

### Global Direnv Support

This configuration provides comprehensive direnv integration that works seamlessly across all terminals and editors:

#### Features
- **Universal Support**: Works in VSCode, Cursor, and any terminal application
- **Multi-shell**: Supports both zsh and bash shells
- **Login Shell Compatibility**: Properly configured for login shells spawned by editors
- **Auto-loading**: Direnv hooks are loaded automatically without manual setup

#### How it Works
The global direnv integration is implemented through:

1. **Profile-level hooks**: Added to `.zprofile` and `.bash_profile` for login shells
2. **Interactive shell integration**: Built-in home-manager direnv support
3. **Global PATH configuration**: Ensures direnv is available system-wide
4. **Redundant loading protection**: Prevents duplicate initialization

#### Verification
```bash
# Test direnv in different shell contexts
zsh -l -c 'command -v _direnv_hook && echo "✓ direnv loaded in zsh"'
bash -l -c 'command -v _direnv_hook && echo "✓ direnv loaded in bash"'
direnv --version  # Should show installed version
```

This means when you open a project with a `.envrc` file in any editor, the environment will be automatically activated in all terminal sessions without additional configuration.

## Common Commands

### Configuration Management

```bash
# Apply home-manager configuration
home-manager switch --flake .

# Apply nix-darwin system configuration
sudo darwin-rebuild switch --flake .#codecraft

# Build configuration without switching
home-manager build --flake .

# Preview changes (dry run)
home-manager switch --flake . -n

# Update flake dependencies
nix flake update

# Check configuration validity
nix flake check
```

### Development Commands

```bash
# Show flake outputs
nix flake show

# Update specific input
nix flake lock --update-input <input-name>

# Run garbage collection
nix-collect-garbage -d
```

## Customization

### Adding Packages

Edit `home.nix` and add packages to the `home.packages` list:

```nix
home.packages = [
  pkgs.your-package
  # ... other packages
];
```

### Modifying Configuration

The configuration is modular. Key files to modify:

- **`home.nix`**: Main package list and basic settings
- **[`home/instructions/`](home/instructions)** holds the sources for the generated personal instructions (see [Context Budget](docs/CLAUDE_CODE_INTEGRATION.md#context-budget))
- **`home/claude/`**: Authored Claude Code settings, agents, commands, and hooks
- **`home/claude-code.nix`**: Claude Code file ownership and runtime-state boundary
- **`home/nix/default.nix`**: User Nix settings
- **`home/nix/caches.nix`**: Binary cache URLs and public signing keys
- **`home/shell.nix`**: Shell configuration and direnv integration
- **`home/ssh.nix`**: SSH client defaults; host entries go in the unmanaged `~/.ssh/config.local`
- **`flake.nix`**: Add new input flakes or change system configurations

### Adding Binary Caches

Add the cache URL and its complete public signing key to the `caches` attribute set in `home/nix/caches.nix`:

```nix
"https://your-cache.cachix.org" = "your-cache.cachix.org-1:your-public-key=";
```

Apply with `home-manager switch --flake .#sadjow`. If the change includes a new untracked file, use `home-manager switch --flake 'path:.#sadjow'` so Nix includes it.

## Architecture

### Key Design Decisions

- **Flake-based**: Uses Nix flakes for improved reproducibility and dependency management
- **Modular**: Configuration split into logical modules for easier maintenance
- **macOS Optimized**: Specifically configured for Apple Silicon (aarch64-darwin)
- **External Dependencies**: Important tools like Claude Code managed as separate flakes
- **Binary Caching**: Multiple cache sources for fast package installation
- **Agent Harness Skill Lineage**: Keeps portable personal capabilities while deriving independent project-owned copies or adaptations (see [Agent Harness Skill Lineage](docs/AGENT_HARNESS_SKILL_LINEAGE.md))
- **Channel Strategy**: Uses nixpkgs-unstable for latest packages (see [Channel Strategy Documentation](docs/CHANNEL_STRATEGY.md))

### System Compatibility

- **Platform**: macOS (Apple Silicon / aarch64-darwin)
- **Nix Version**: Compatible with Nix 2.19+
- **Home Manager**: Uses latest stable release

## Troubleshooting

### Common Issues

1. **Flake evaluation errors**:

   ```bash
   nix flake check --show-trace
   ```

2. **Binary cache issues**:

   ```bash
   nix store ping --store https://cache-url.org
   ```

3. **Home Manager conflicts**:

   ```bash
   home-manager switch --flake . --show-trace
   ```

### Getting Help

- Check the [Home Manager manual](https://nix-community.github.io/home-manager/)
- Review the [Nix flakes documentation](https://nixos.wiki/wiki/Flakes)
- See [AGENTS.md](AGENTS.md) for coding agent repository guidance

## Related Projects

- **[claude-code-nix](https://github.com/sadjow/claude-code-nix)**: Dedicated Nix package for Claude Code
- **[devenv](https://devenv.sh/)**: Fast, declarative development environments

## License

This configuration is provided as-is for personal use. Feel free to adapt it for your own needs.

---

**Note**: This configuration is personalized for user "sadjow". You'll need to update usernames, paths, and personal preferences when adapting it for your own use.
