{ config, pkgs, lib, ... }:

let
  profiles = import ./codex/profiles.nix;
  organizations = import ./organizations.nix;
  desktopLauncher = import ./desktop-launcher { inherit config pkgs lib; };
  launcher = profile: codexHome:
    let
      organization = lib.removePrefix "codex-" profile;
    in
    desktopLauncher {
      command = "chatgpt-desktop-${organization}";
      product = "ChatGPT";
      organization = organizations.${organization};
      tile = {
        top = "#ffffff";
        bottom = "#dfe2ea";
      };
      start = ''
        codex_home="$HOME/${codexHome}"
        ${pkgs.coreutils}/bin/install -d -m 700 "$codex_home"

        export CODEX_HOME="$codex_home"
        exec /Applications/ChatGPT.app/Contents/MacOS/ChatGPT \
          --user-data-dir="$HOME/Library/Application Support/ChatGPT-${organization}"
      '';
    };
in
{
  home.packages = lib.mapAttrsToList launcher profiles.isolated;
}
