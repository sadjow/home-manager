# Removed desktop launcher apps

Before 2026-12-17, this configuration installed three launcher apps, one for
each isolated account profile: "Claude Spireworks", "Claude Stack Builders",
and "ChatGPT Spireworks". Each launcher app started the installed desktop app
as a separate instance with its own data folder, so that each instance kept
its own sign-in. The launcher apps were removed on 2026-12-17. This document
records what was removed, what the removal left in place, how the launcher
apps worked, and how to restore them.

## What was removed

| Path | Purpose |
| --- | --- |
| `home/claude-desktop.nix` | One launcher app for each isolated profile in `home/claude/profiles.nix` |
| `home/chatgpt-desktop.nix` | One launcher app for each isolated profile in `home/codex/profiles.nix` |
| `home/desktop-launcher/default.nix` | The function that built one launcher app and its command |
| `home/desktop-launcher/icon.svg` | The template for the launcher app icons |

The removal also deleted:

- the imports of `./home/claude-desktop.nix` and `./home/chatgpt-desktop.nix`
  in `home.nix`;
- the commands `claude-desktop-spireworks`, `claude-desktop-stackbuilders`,
  and `chatgpt-desktop-spireworks`, each of which only opened its launcher app;
- the sections "Claude Desktop accounts" and "ChatGPT desktop accounts" in
  `README.md`.

## What the removal left in place

- The command-line profile commands `claude-spireworks`,
  `claude-stackbuilders`, and `codex-spireworks`, and the profile lists in
  `home/claude/profiles.nix` and `home/codex/profiles.nix`.
- `home/organizations.nix`, because `home/t3-code.nix` reads it.
- `targets.darwin.copyApps` in `home.nix`, which copies every other app that
  Home Manager installs into `~/Applications/Home Manager Apps`.
- `/Applications/Claude.app` and `/Applications/ChatGPT.app`. This
  configuration never installed them.
- The data folders `Claude-spireworks`, `Claude-stackbuilders`, and
  `ChatGPT-spireworks` in `~/Library/Application Support`. Home Manager never
  managed these folders, and the removal did not delete them. A restored
  launcher app uses the folder of the same name again.

## How the launcher apps worked

`home/desktop-launcher/default.nix` built one package for each launcher app.
The package contained two things:

- An app bundle named `<product> <organization display name>.app`, such as
  `Claude Stack Builders.app`. Home Manager copied the bundle into
  `~/Applications/Home Manager Apps`, because Spotlight does not index apps
  that are links into the Nix store. The executable of the bundle was a script
  that set one environment variable and then ran the installed desktop app
  with the Chromium switch `--user-data-dir`.
- A command that ran `/usr/bin/open` on the copied bundle. The command opened
  the bundle, and did not run the desktop app directly, because macOS keeps
  one instance for each installed launcher app and brings a running instance
  to the front.

| | Claude launcher apps | ChatGPT launcher app |
| --- | --- | --- |
| Desktop app that the script ran | `/Applications/Claude.app` | `/Applications/ChatGPT.app` |
| Data folder | `~/Library/Application Support/Claude-<organization>` | `~/Library/Application Support/ChatGPT-<organization>` |
| Environment variable | `CLAUDE_CONFIG_DIR`, set to the profile's config directory, such as `~/.claude-spireworks` | `CODEX_HOME`, set to the profile's Codex home, such as `~/.codex-spireworks` |
| Command | `claude-desktop-<organization>` | `chatgpt-desktop-<organization>` |
| Icon tile | Dark | Light |

The desktop apps are installed outside Nix and update themselves. A launcher
app contained only the script, so every instance ran the installed version.

Each launcher app had its own icon: the initials of the organization's display
name, such as "S" or "SB", in the organization's accent color on the tile. The
icon was drawn from `home/desktop-launcher/icon.svg` with the display name and
the accent color in `home/organizations.nix`.

Signed Claude Desktop builds ignore the variable `CLAUDE_USER_DATA_DIR`, so
the switch `--user-data-dir` was the only way to give an account its own data
folder.

## Behavior and limits that were recorded

`README.md` recorded the statements in this section while the launcher apps
were in use. The statements about Claude Desktop come from tests with Claude
Desktop 18.35363.2, and the statements about ChatGPT come from tests with
ChatGPT 26.1123.101703. A later version of either desktop app can behave
differently.

Claude launcher apps:

- Opening a launcher app while its instance was running started no second
  instance. macOS brought the running instance to the front, and the instance
  reopened its window if that window was closed.
- The Claude Code process that Claude Desktop started received
  `CLAUDE_CONFIG_DIR` and wrote its state to that directory. This was checked
  with the "Claude Spireworks" launcher app.
- In the Dock and the app switcher, every running instance showed the name
  "Claude" and the Claude icon. The launcher app names and icons appeared in
  Spotlight and Finder.
- A wrapper app whose files were links into `/Applications/Claude.app` was
  registered under its own name and icon, but its helper processes started
  only when the Chromium sandbox was turned off, so the launcher apps did not
  use that layout.
- The code of Claude Desktop 18.35363.2 disables local pairing with Claude in
  Chrome for an instance whose data folder is not the default one. This limit
  was read in the code and not tested.

ChatGPT launcher app:

- An instance that was started with an empty data folder and an empty Codex
  home ran while the instance of `/Applications/ChatGPT.app` kept running, and
  the new instance reported that it was not signed in.
- The instance that the launcher app started received `CODEX_HOME`, so the
  instance and the command `codex-spireworks` used the same Codex home.
- Opening the launcher app while its instance was running started no second
  instance.
- In the Dock and the app switcher, every running instance showed the name
  "ChatGPT" and the ChatGPT icon.
- The login keychain holds items named "Codex MCP Credentials". Whether each
  instance kept its own sign-ins to MCP servers was not tested.

Both kinds of launcher app relied on the Chromium switch `--user-data-dir`,
and the ChatGPT launcher app also relied on `CODEX_HOME`. Neither desktop app
documents these as a feature for several accounts, so an update of a desktop
app can change this behavior.

## How to restore the launcher apps

The last commit that contains the removed files is
[`6438960`](https://github.com/sadjow/home-manager/commit/6438960a6cc27a861dcf4f18928ccb17fe698b7f).

1. Restore the four files from that commit:

   ```bash
   git restore --source=6438960a6cc27a861dcf4f18928ccb17fe698b7f -- home/claude-desktop.nix home/chatgpt-desktop.nix home/desktop-launcher
   ```

2. Add the two imports to the `imports` list in `home.nix`:

   ```nix
   ./home/claude-desktop.nix
   ./home/chatgpt-desktop.nix
   ```

   To restore only the Claude launcher apps or only the ChatGPT launcher app,
   restore `home/desktop-launcher` and the one module, and add the one import.

3. Check that `home.nix` still sets `targets.darwin.copyApps.enable = true`,
   and that `home/organizations.nix` still has an entry for each organization
   in the two profile lists. The modules read both.

4. Build the configuration, and then apply it:

   ```bash
   home-manager build --flake .
   ```

   ```bash
   home-manager switch --flake .
   ```

5. Open one launcher app and check that its instance starts with its own data
   folder, because the recorded behavior comes from the desktop app versions
   named above.

To read the two removed `README.md` sections, run:

```bash
git show 6438960a6cc27a861dcf4f18928ccb17fe698b7f:README.md
```

To find the commit that removed the launcher apps, run:

```bash
git log --diff-filter=D -- home/desktop-launcher/default.nix
```

The launcher apps were added in two commits:
[the Claude launcher apps](https://github.com/sadjow/home-manager/commit/af4e1441db6a22ec490b285ce8e4e40d0c6a2837)
and
[the ChatGPT launcher app](https://github.com/sadjow/home-manager/commit/7876eb614481dab7b72adf2ec6dbd4f7a4d346df).
