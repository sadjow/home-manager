# AGENTS.md

Shared guidance for coding agents working in this repository.

## Overview

Nix flake home-manager configuration for macOS on Apple Silicon (aarch64-darwin), with nix-darwin for system-level settings. User `sadjow`, home directory `/Users/sadjow`. Uses nixpkgs-unstable with home-manager/master (alternatives in `docs/CHANNEL_STRATEGY.md`), allows unfree packages, and home-manager manages its own version.

## Commands

```bash
home-manager switch --flake .                    # apply user configuration
home-manager switch --flake . -n                 # dry run
home-manager build --flake .                     # build without switching
sudo darwin-rebuild switch --flake .#codecraft   # apply nix-darwin system configuration
nix flake check                                  # validate
nix flake update                                 # update all inputs
nix flake lock --update-input <input-name>       # update one input
nix flake show                                   # list outputs
nix-collect-garbage -d                           # garbage collection
```

## Layout

- `flake.nix`: inputs (nixpkgs, home-manager, darwin, devenv, claude-code) and aarch64-darwin outputs
- `darwin-configuration.nix`: nix-darwin system configuration (hostname, system-level settings)
- `home.nix`: main home-manager configuration importing the modules below and defining packages
- `home/nix/default.nix`: user Nix settings and authentication
- `home/nix/caches.nix`: binary cache catalog applied through Home Manager for all projects
- `home/shell.nix`: zsh with asdf-vm and global direnv hooks for login and interactive shells (`docs/DIRENV_INTEGRATION.md`)
- `home/ssh.nix`: SSH client defaults written to `~/.ssh/config`; host entries stay in the unmanaged `~/.ssh/config.local`
- `home/one-password.nix`: 1Password CLI and `op-shared-session`, which takes `op` arguments and runs `op` in the tmux session `op-shared-session` (`scripts/op-shared-session` and `scripts/op-shared-session-broker`), so that commands started without a terminal reuse one desktop-app authorization; the launchd agent `org.nix-community.home.op-shared-session` starts that session on its own tmux server, so that macOS attributes `op` to no application and does not ask to access data from other apps
- `home/rex.nix`: the `rex` command for the Rex terminal, which is installed by hand in `/Applications/Rex.app` because it updates itself; the module links the command into `~/.local/bin`, keeps Rex's own directory first on `PATH` in shells that Rex opens, sets Rex as the external terminal of Visual Studio Code and Cursor, and installs Rex's skill and session-start hook into every Claude Code and Codex profile (`README.md`, Rex terminal section)
- `home/agent-skills.nix`: public skill installation and private checkout links (workflow in `README.md`, Agent skills section)
- `home/claude-code.nix` and `home/claude/`: authored Claude Code configuration (`docs/CLAUDE_CODE_INTEGRATION.md`, ownership boundary in `home/claude/README.md`)
- `home/claude-desktop.nix`: launcher apps and commands that start Claude Desktop with a separate data folder for each isolated Claude Code profile (`README.md`, Claude Desktop accounts section)
- `home/chatgpt-desktop.nix`: launcher apps and commands that start the ChatGPT desktop app with a separate data folder and Codex home for each isolated Codex profile (`README.md`, ChatGPT desktop accounts section)
- `home/editor-setting.nix`: the activation command, shared by `home/claude-code.nix` and `home/rex.nix`, that sets one key in the user `settings.json` of a VS Code family editor through `scripts/set-jsonc-setting.js`
- `home/default-apps.nix`: the activation command that makes Visual Studio Code the macOS default app for code files through `scripts/set-default-app.js` (`README.md`, Default app for code files section)
- `home/desktop-launcher/`: the launcher app builder and icon template that `home/claude-desktop.nix` and `home/chatgpt-desktop.nix` share
- `home/organizations.nix`: organization display names and accent colors shared by `home/t3-code.nix` and the desktop launcher apps
- `home/codex.nix`, `home/codex/profiles.nix`, and `home/codex/launcher.nix`: Codex defaults, isolated profiles, and the launcher that starts `codex` and each profile command with the start folder trusted (`README.md`, Codex permissions section)
- `home/t3-code.nix`: T3 Code provider instances reconciled into `~/.t3/userdata/settings.json` (`README.md`, T3 Code providers section)
- `.agents/skills/`: skills for this repository only, discovered there by Codex and through the links in `.claude/skills/` by Claude Code

## Rules

- Publish changes as commits pushed directly to `main`. This is a personal Home Manager configuration in a public repository: pull requests broadcast activity to followers and need no review here, so open one only when explicitly asked.
- Define cache URLs and complete public signing keys only in `home/nix/caches.nix` and apply them through Home Manager instead of running `cachix use`. Keep them out of `flake.nix`, whose `nixConfig` requires literal values.
- Keep the stable `~/.local/bin/claude` wrapper and the `~/.claude.json` preservation in `home/claude-code.nix`; they prevent permission and login resets after a switch.
