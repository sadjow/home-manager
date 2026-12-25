# Restore a remote development machine

Run the portable tools and T3 Code on a replacement Ubuntu host. Keep this Home
Manager checkout on the Mac. Once installed, the tools and keyring run on Linux
even when the Mac is offline. Repositories, unpushed work, T3 conversations, model
weights and other data need separate backups.

## From the Mac

1. Start with an x86_64 Linux machine and a non-root account with a private home.
   Ubuntu 24.04 is the tested target. Verify its SSH host key through a trusted
   channel and set up a dedicated OpenSSH alias. A replacement machine needs its
   own verified key. Check disk space and outbound access to the Nix caches.
2. Use the Home Manager checkout containing this script, with Python 3.10+ and
   Nix available. Check the [instruction projections](AGENT_HARNESS.md#change-my-instructions)
   and the Claude adapter against the active Mac files. The script takes
   both programs and instruction sources from its own checkout, including
   uncommitted changes. It renders Linux instructions separately and preserves
   local edits on the VM.
3. Replace `my-dev-host` with the verified alias. Use `--aws` for the existing
   AWS Vault profile groups. Omit it on machines that should have no AWS settings.

```bash
cd ~/.config/home-manager
host=my-dev-host
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes "$host" 'df -h "$HOME"'
./scripts/provision-linux --aws "$host"
```

The installer uses SSH without forwarding an agent. It sends the working copies
of the files listed in `scripts/provision-linux`, including uncommitted changes.
It evaluates them in a temporary directory and keeps the Nix result at
`~/.local/state/home-manager-agents/profile`. It leaves a separate Git checkout
on the server alone. Review the source list when adding a new module. A fresh
VM does not need access to a private Git remote to receive this profile.

The bootstrap uses existing tools when present. On minimal Ubuntu images it
needs noninteractive sudo for missing packages and creation of `/nix`.
Alternatively install Git, Python 3, curl, CA certificates, xz-utils, tar,
dbus-user-session and [Nix](https://nix.dev/manual/nix/2.36/installation/installing-binary.html)
first. The automatic single-user install checks the release archive against the
[upstream SHA-256](https://releases.nixos.org/nix/nix-2.36.1/install).
Use single-user Nix on a personal machine. Reconnect if the user bus was just
installed. The login shell must include `~/.local/bin` on PATH.

## Rex and personal agent instructions

Full provisioning installs separate Nix profiles for the agent commands,
the harness and Rex. To refresh just one part on an existing provisioned
VM, use the verified SSH alias and run the corresponding command from the Mac.

```sh
./scripts/provision-linux --rex-only "$host"
./scripts/provision-linux --harness-only "$host"
```

The first command uses the [official Rex Linux package](https://www.superlogical.com/rex/docs/linux/installation)
pinned in `flake.lock`. It links the CLI, terminal definitions and service
skills, keeps existing jq and tmux installations and runs Rex's agent setup
for the installed Codex and Claude profiles. Review new hooks through the
client, including `/hooks` in each Codex profile where required. Existing
systemd user units are preserved. If a server fails to answer, inspect its
state before changing it. The installer warns when the client and running
server versions differ. Compare the `rex_version` fields of `rex version --json`
and `rex --autostart=false whoami --json` on the VM. Schedule any restart
separately after checking for active sessions. Restarting a server can
interrupt other work.

The second command installs the [agent commands](AGENT_HARNESS.md), selected
public dependencies and Linux instructions. It reconciles only the VM's
private selection. Set up that selection on the VM before migration if
private workflows must stay enabled. Neither command reapplies Git, T3, AWS
or disk settings. The Rex-only path leaves instructions and profile selections
untouched. A full setup writes instructions, installs providers and applies
any requested AWS metadata before attempting the two additional profiles.
If either fails, the installer still tries the other and exits with an error.
Review the failure before retrying just the affected command. Check the server,
login environment and persistence separately.

```sh
ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o ForwardAgent=no "$host" \
  'systemctl --user is-active rex.socket rex.service; loginctl show-user "$(id -un)" -p Linger'
ssh "$host" 'sh -lc "command -v rex agent-harness agent-private-skills"'
rex hosts list
```

Add the following entry once in the Mac CLI if it is absent. Set the SSH
alias itself to use a pinned host key and no agent forwarding because Rex
uses the local SSH configuration. A personal server needs no public Rex port.

```sh
rex hosts add "$host" "ssh://$host"
rex hosts check "$host"
rex -S "$host" ls
```

Confirm the status says **reachable**. The check command can exit successfully
for an unreachable host. In Rex for Mac, open **Settings → Remote Hosts**
and add the same SSH address if missing. In Rex 1.0.1 the app's saved list
and the CLI list need separate verification. When the remote host has no
sessions, use a verified remote working directory. For example, if the
login account is `ubuntu`, run
`rex -S "$host" new "Development" --window Shell --cwd /home/ubuntu`.
Press **⌘K** and confirm that the remote session appears under the right host.
The server keeps the session available after the app closes. Recheck actual
service health after a reboot.

If T3 Connect works but Rex times out, verify the SSH route independently.
A rule restricted to a single public IPv4 address stops matching when the
network changes. Prefer a stable private route for roaming. Review any access
change separately, keep existing rules and confirm the host key before
reconnecting. The [optional private route](#optional-private-route) keeps
the same OpenSSH trust model.

## First sign-ins

- **T3 Code.** On the Mac use [Settings → Environments → Add environment → SSH](https://github.com/pingdotgg/t3code/blob/main/docs/user/remote-access.md#desktop-managed-ssh).
  Enter the same alias. T3 provisions its own server. In [Settings → Providers](https://github.com/pingdotgg/t3code/blob/main/docs/user/install.md#providers)
  choose this environment. Sign in separately to each enabled account. The
  Linux defaults provision personal Codex, Claude and Antigravity, Stack Builders
  Claude and Spireworks Claude and Codex. StackBuildersAntigravity and the
  Spireworks Cursor SDK instance (Grok Build) start disabled. Existing settings
  take precedence. Only matching model favorites, visibility, ordering and
  colors seed new settings. Check project-level model selection, background
  [text generation](https://github.com/pingdotgg/t3code/blob/main/docs/user/text-generation.md)
  and permissions before using a company repository.
- **GitHub.** Run `ssh -t "$host" '~/.local/bin/gh-login'`. Choose a new password
  for the Linux login keyring and save it in a personal password manager.
  Follow the [GitHub CLI browser sign-in](https://cli.github.com/manual/gh_auth_login)
  in that terminal. The helper checks that GitHub CLI uses the keyring before
  installing the new host settings. It sets up the GitHub HTTPS credential
  helper only when no existing helper is configured. Mac SSH rewrites and keys
  stay on the Mac. After upgrading GitHub CLI, check any Git helper that points
  into an older Nix store path. If it is stale, run
  [`gh auth setup-git --hostname github.com`](https://cli.github.com/manual/gh_auth_setup-git)
  on Linux after checking for other helpers.
- **AWS.** With `--aws`, the Mac needs its AWS CLI and complete profile groups.
  The installer uses [local configuration lookups](https://docs.aws.amazon.com/cli/latest/reference/configure/get.html)
  for regions and read-only role metadata. It builds a new private AWS config
  on an unconfigured host. Custom configurations, credentials files, incomplete
  groups and other authentication schemes are left alone. Only add an existing
  approved credential to the Linux vault if the relevant organization permits it.
  To restore existing entries from 1Password, follow [Restore AWS from the Mac](#restore-aws-from-the-mac).
  For manual setup run `ssh -t "$host" '~/.local/bin/aws-setup'` in a private terminal.
  Choose names or numbers separated by commas. Enter alone cancels. The
  command unlocks the keyring if needed and calls [AWS Vault](https://github.com/ByteNess/aws-vault/blob/v7.16.2/cli/add.go)
  only to add missing keys. Type an existing key directly into its prompts.
  The access key ID is visible on the private terminal. The secret is masked.
  If you do not have the original, cancel and request approved access through
  the organization. Neither workflow creates IAM keys.
  The [Secret Service backend](https://byteness.github.io/aws-vault/docs/backends/)
  uses the same Linux login keyring as GitHub CLI. Use `ACCOUNT-readonly` for
  normal CLI and SDK work. Use `ACCOUNT` only for authorized writes. Reserve
  `ACCOUNT-keychain` for AWS Vault. No writable profile is selected by default.

Each selected account is checked with [STS GetCallerIdentity](https://docs.aws.amazon.com/cli/latest/reference/sts/get-caller-identity.html)
using only its read-only profile. The result must match the configured account
and assumed role. This verifies identity only. Repeating the selection checks
stored keys without replacing them. To see local storage status without
unlocking the keyring or contacting AWS, run
`ssh "$host" '~/.local/bin/aws-setup --status'`.

The [login keyring](https://manpages.ubuntu.com/manpages/noble/man1/gnome-keyring-daemon.1.html)
is shared by processes in the same Linux user session. After a reboot, a lock
or the end of the user session, unlock it without repeating GitHub sign-in.

```bash
ssh -t "$host" '~/.local/bin/keyring-unlock'
```

## Restore AWS from the Mac

Use [temporary credentials](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
when your organization provides federation. For existing keys approved for this
machine, use the Mac's signed-in 1Password app and Home Manager's
`op-shared-session`. Keep the private map on the Mac. The VM needs the
provisioned AWS profiles and an unlocked login keyring.

```bash
./scripts/restore-aws --status "$host"
./scripts/restore-aws "$host"
```

Only missing profiles appear in the selection. Choose names or numbers separated
by commas. Enter cancels. With every entry present, both commands finish without
opening 1Password. If the keyring is locked, run the unlock command above first.
If the connection drops, check status before retrying. Verify an existing entry
through the manual menu. The restore command never rotates stored credentials.

For each selected missing profile, the Mac verifies the pinned SSH host key.
The Linux helper locks setup and checks the entry again. The Mac sends just
the two AWS fields through a private pipe from
[1Password CLI](https://www.1password.dev/cli/reference/commands/inject)
to SSH. The VM checks the configured
[read-only role](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-role.html)
before calling [AWS Vault](https://github.com/ByteNess/aws-vault/blob/v7.16.2/cli/add.go)
and again through the saved profile. The VM keeps the long-lived keys in its
login keyring. Other processes running as this Linux user can use that unlocked
keyring. The Mac keeps the 1Password session.

### Private recovery map

Keep `~/.config/remote-agents/aws-1password.json` in a private directory
(mode 700) with mode 600 on the file. Back up the map privately, outside
Git and Nix. Its entries contain only the sign-in address, verified SSH alias
and public host key, and [1Password identifiers](https://www.1password.dev/cli/secret-reference-syntax).
Use one item per AWS profile. The following placeholders describe the structure.

```json
{
  "host": "my-dev-host",
  "host_key": "ssh-ed25519 PUBLIC_HOST_KEY_BASE64",
  "account": "my.1password.com",
  "vault": "VAULT_ID",
  "profiles": {
    "example-dev": {
      "item": "ITEM_ID",
      "key_field": "FIELD_ID_FOR_ACCESS_KEY_ID",
      "secret_field": "FIELD_ID_FOR_SECRET_ACCESS_KEY"
    }
  }
}
```

Use the IDs of the two custom AWS fields. Keep console passwords and one-time
codes separate. A consistent pair of labels is `Access Key ID` and
`Secret Access Key`, with the second stored as a
[Password field](https://support.1password.com/custom-fields/). Titles and
labels can change. If a field is replaced, update its ID. To retrieve just a
field ID by its label, use the metadata query below, including the section
in the reference when needed. Keep the `?attribute=id` suffix.

```bash
op-shared-session read 'op://VAULT_ID/ITEM_ID/Secret Access Key?attribute=id' --account my.1password.com
./scripts/restore-aws --check-map "$host"
```

The check inspects only field types. On a replacement VM, first verify the
new public host key independently. Update `host` and `host_key` in the private
map, provision the profiles, then restore only approved accounts.

## Check and update

```bash
ssh "$host" 'sh -lc "command -v codex claude agy gh aws aws-vault"'
ssh "$host" 'sh -lc "gh --version && gh api user --silent && aws --version && aws configure list-profiles"'
```

The last command checks GitHub access and local AWS discovery. It does not
test AWS permissions. In T3, open a project on the remote environment and check
the instance before starting a thread. If a prior Codex installation is still
selected, wait until it is idle, then point its **Binary path** at
`~/.local/state/home-manager-agents/profile/bin/codex`. Preserve its home path.

Repeat the provisioning command after editing the Mac source. It preserves
unrelated commands, existing T3 choices and edited instructions. If the
package versions should change, update the intended inputs in the Mac checkout
first, for example `nix flake update codex-cli claude-code`. Review the lockfile
and run `python3 tests/test_linux_agents.py`, `python3 tests/test_provision_linux.py`
`python3 tests/test_aws_setup.py` and `python3 tests/test_restore_aws.py`, then
`nix flake check --no-build`. Reapply
once for all accounts. A login shell
opened before setup may need to be reopened for its PATH to refresh.

## Optional private route

For a new Ubuntu 24.04 machine, follow the
[signed Tailscale package instructions](https://pkgs.tailscale.com/stable/#ubuntu-2404).
On the server set `name=my-dev-host` to the desired device name, then run
`sudo tailscale up --hostname="$name"`. Approve it in the personal tailnet and
check its [device name](https://tailscale.com/docs/reference/tailscale-cli) on
the Mac. Use ordinary OpenSSH over the private route. Keep the existing session
open while testing another connection. When changing only the address of the
same verified host, retain its original known-hosts lookup name using
[`HostKeyAlias`](https://man.openbsd.org/ssh_config#HostKeyAlias). Check the
private SSH connection with strict host checking and reconnect T3 before
retiring temporary public access. The provisioner leaves network policy,
SSH configuration, disks and power untouched.
