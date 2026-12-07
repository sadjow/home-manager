{ config, pkgs, lib }:

let
  installedApplications = "$HOME/${config.targets.darwin.copyApps.directory}";
  iconFile = "AppIcon.icns";
in
{ command, product, organization, tile, start }:

let
  inherit (organization) displayName accentColor;
  application = "${product} ${displayName}";
  initials = lib.concatMapStrings (lib.substring 0 1) (lib.splitString " " displayName);
  iconSource = pkgs.replaceVars ./icon.svg {
    inherit initials accentColor;
    tileTop = tile.top;
    tileBottom = tile.bottom;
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
  startAccountInstance = pkgs.writeShellScript command start;
  # macOS keeps one instance per installed launcher app and brings a running
  # one to the front, which starting the desktop app directly does not ensure.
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
  install -D -m 555 ${startAccountInstance} "$contents/MacOS/${command}"
  install -D -m 444 ${infoPlist} "$contents/Info.plist"
  install -D -m 444 ${icon} "$contents/Resources/${iconFile}"
''
