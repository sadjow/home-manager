{ config, pkgs, lib, ... }:

let
  rexApp = "/Applications/Rex.app";
  setEditorSetting = import ./editor-setting.nix { inherit pkgs lib; };
  externalTerminalEditors = [ "Code" "Cursor" ];

  # Rex puts the directory of its server's `rex` first on PATH, and the shell
  # startup files then rebuild PATH without that directory.
  restoreRexBinDir = lib.mkAfter ''
    if [ -n "$REX_BIN_DIR" ]; then
      export PATH="$REX_BIN_DIR:$PATH"
    fi
  '';
in {
  programs.zsh.initContent = restoreRexBinDir;
  programs.bash.initExtra = restoreRexBinDir;

  # Rex updates itself in place, so the command links to the installed app
  # instead of a copy in the Nix store.
  home.file.".local/bin/rex".source = config.lib.file.mkOutOfStoreSymlink
    "${rexApp}/Contents/Helpers/Rex Server.rex/Contents/MacOS/rex";

  # These editors start their external terminal with `open -a`, and Rex opens a
  # folder that it receives that way in a new tab.
  home.activation.rexExternalTerminal = lib.hm.dag.entryAfter [ "writeBoundary" ] (
    lib.concatMapStringsSep "\n" (editor: setEditorSetting {
      inherit editor;
      key = "terminal.external.osxExec";
      value = rexApp;
    }) externalTerminalEditors
  );
}
