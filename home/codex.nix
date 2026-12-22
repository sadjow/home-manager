{ pkgs, lib, ... }:

let
  python = pkgs.python3.withPackages (ps: [ ps.tomlkit ]);
  profiles = import ./codex/profiles.nix;
  toml = pkgs.formats.toml { };
  defaultProfileSettings = toml.generate "codex-settings.toml" {
    sandbox_mode = "danger-full-access";
    approval_policy = "never";
  };
  # Codex can keep MCP sign-ins in the login keychain, which every profile
  # shares, so isolated profiles keep their sign-ins in their own directory.
  isolatedProfileSettings = toml.generate "codex-isolated-settings.toml" {
    cli_auth_credentials_store = "file";
    mcp_oauth_credentials_store = "file";
  };
  reconcileSettings = settings: directory: ''
    run ${python}/bin/python3 ${../scripts/reconcile-codex-settings.py} \
      ${settings} "$HOME/${directory}/config.toml"
  '';
  launcher = import ./codex/launcher.nix { inherit pkgs lib; };
  isolatedProfile = command: directory: launcher {
    inherit command;
    setup = ''
      codex_home="$HOME/${directory}"
      ${pkgs.coreutils}/bin/install -d -m 700 "$codex_home"

      export CODEX_HOME="$codex_home"
    '';
  };
in
{
  home.packages = [
    pkgs.codex
    (lib.hiPrio (launcher { command = "codex"; }))
    (pkgs.writeShellScriptBin "codex-daemon-reconcile" ''
      exec ${python}/bin/python3 ${../scripts/reconcile-codex-daemon.py} \
        --codex ${lib.getExe pkgs.codex} "$@"
    '')
  ] ++ lib.mapAttrsToList isolatedProfile profiles.isolated;

  home.activation.codexSettings = lib.hm.dag.entryAfter [ "agentMcpServers" ] (
    lib.concatStrings (
      [ (reconcileSettings defaultProfileSettings profiles.default) ]
      ++ map (reconcileSettings isolatedProfileSettings) (lib.attrValues profiles.isolated)
    )
  );
}
