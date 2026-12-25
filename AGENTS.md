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

## Where to look

- [Repository layout](README.md#configuration-structure) maps the Nix modules, launchers and scripts.
- For personal guidance, profile selection, trials or catalog changes, use `manage-agent-harness` and the [operating guide](docs/AGENT_HARNESS.md). Edit `home/instructions/` and regenerate `home/AGENTS.md`. Keep private data out of this public repository and Nix.
- Use [Linux recovery](docs/REMOTE_LINUX.md) for remote installation. Keep the payload allowlists and preservation of existing VM state covered by tests.
- Check [Claude Code integration](docs/CLAUDE_CODE_INTEGRATION.md) and [file ownership](home/claude/README.md) before changing settings, agent definitions or hooks.
- Project skills live in `.agents/skills/` with relative directory links in `.claude/skills/`. For flake input refreshes, use `update-flake-inputs`.

## Rules

- Publish changes as commits pushed directly to `main`. This is a personal Home Manager configuration in a public repository: pull requests broadcast activity to followers and need no review here, so open one only when explicitly asked.
- Define cache URLs and complete public signing keys only in `home/nix/caches.nix` and apply them through Home Manager instead of running `cachix use`. Keep them out of `flake.nix`, whose `nixConfig` requires literal values.
- Keep the stable `~/.local/bin/claude` wrapper and the `~/.claude.json` preservation in `home/claude-code.nix`; they prevent permission and login resets after a switch.
