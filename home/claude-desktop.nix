{ config, pkgs, lib, ... }:

let
  profiles = import ./claude/profiles.nix;
  organizations = import ./organizations.nix;
  installedApplications = "$HOME/${config.targets.darwin.copyApps.directory}";
  iconFile = "AppIcon.icns";
  launcher = profile: configDirectory:
    let
      organization = lib.removePrefix "claude-" profile;
      command = "claude-desktop-${organization}";
      inherit (organizations.${organization}) displayName accentColor;
      application = "Claude ${displayName}";
      initials = lib.concatMapStrings (lib.substring 0 1) (lib.splitString " " displayName);
      iconSource = pkgs.replaceVars ./claude-desktop/icon.svg {
        inherit initials accentColor;
        # One capital is about 0.8 em wide, and the icon's tile is 824 units wide.
        fontSize = toString (lib.min 600 (820 / lib.stringLength initials));
      };
      icon = pkgs.runCommandLocal "${command}.icns"
        { nativeBuildInputs = [ pkgs.resvg pkgs.libicns ]; } ''
        for size in 16 32 128 256 512 1024; do
          resvg --skip-system-fonts \
            --use-font-file ${pkgs.montserrat}/share/fonts/ttf/Montserrat-Black.ttf \
            --width "$size" ${iconSource} "$size.png"
        done
        png2icns "$out" ./*.png
      '';
      # Signed Claude Desktop builds ignore CLAUDE_USER_DATA_DIR, so the switch is
      # the only way to give an account its own data folder.
      claudeDesktop = pkgs.writeShellScript command ''
        export CLAUDE_CONFIG_DIR="$HOME/${configDirectory}"
        exec /Applications/Claude.app/Contents/MacOS/Claude \
          --user-data-dir="$HOME/Library/Application Support/Claude-${organization}"
      '';
      # Claude Desktop takes no lock on its data folder. macOS keeps one instance
      # per installed launcher and brings a running one to the front.
      openInstalledLauncher = pkgs.writeShellScript command ''
        exec /usr/bin/open "${installedApplications}/${application}.app"
      '';
      infoPlist = pkgs.writeText "Info.plist" (lib.generators.toPlist { escape = true; } {
        CFBundleExecutable = command;
        CFBundleIconFile = iconFile;
        CFBundleIdentifier = "org.nix-community.home.${command}";
        CFBundleName = application;
        CFBundlePackageType = "APPL";
      });
    in
    pkgs.runCommandLocal command { } ''
      contents="$out/Applications/${application}.app/Contents"
      install -D -m 555 ${openInstalledLauncher} "$out/bin/${command}"
      install -D -m 555 ${claudeDesktop} "$contents/MacOS/${command}"
      install -D -m 444 ${infoPlist} "$contents/Info.plist"
      install -D -m 444 ${icon} "$contents/Resources/${iconFile}"
    '';
in
{
  home.packages = lib.mapAttrsToList launcher profiles.isolated;
}
