{ config, lib, ... }:

let
  rexApp = "/Applications/Rex.app";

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
}
