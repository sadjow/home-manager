{ config, pkgs, lib, ... }:

let
  profiles = import ./claude/profiles.nix;
  organizations = import ./organizations.nix;
  desktopLauncher = import ./desktop-launcher { inherit config pkgs lib; };
  launcher = profile: configDirectory:
    let
      organization = lib.removePrefix "claude-" profile;
    in
    desktopLauncher {
      command = "claude-desktop-${organization}";
      product = "Claude";
      organization = organizations.${organization};
      tile = {
        top = "#23252d";
        bottom = "#0d0e12";
      };
      # Signed Claude Desktop builds ignore CLAUDE_USER_DATA_DIR, so the switch is
      # the only way to give an account its own data folder.
      start = ''
        export CLAUDE_CONFIG_DIR="$HOME/${configDirectory}"
        exec /Applications/Claude.app/Contents/MacOS/Claude \
          --user-data-dir="$HOME/Library/Application Support/Claude-${organization}"
      '';
    };
in
{
  home.packages = lib.mapAttrsToList launcher profiles.isolated;
}
