{ config, pkgs, lib, ... }:

let
  rexApp = "/Applications/Rex.app";
  rexCommand = "${rexApp}/Contents/Helpers/Rex Server.rex/Contents/MacOS/rex";
  profilesOf = agent: variable: profiles:
    map (directory: { inherit agent variable directory; })
      ([ profiles.default ] ++ lib.attrValues profiles.isolated);
  agentProfiles =
    profilesOf "claude" "CLAUDE_CONFIG_DIR" (import ./claude/profiles.nix)
    ++ profilesOf "codex" "CODEX_HOME" (import ./codex/profiles.nix);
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
  home.file.".local/bin/rex".source = config.lib.file.mkOutOfStoreSymlink rexCommand;

  # `rex skill setup` writes Rex's skill and session-start hook into the one
  # configuration directory that the agent's variable names, so each profile
  # needs its own run. The runs follow the settings reconciliation, which can
  # replace the hook list that holds Rex's hook.
  home.activation.rexForAgents = lib.hm.dag.entryAfter [ "claudeWritableSettings" ] ''
    if [ -x ${lib.escapeShellArg rexCommand} ]; then
      ${lib.concatMapStringsSep "\n" ({ agent, variable, directory }: ''
        run --quiet env ${variable}="$HOME/${directory}" ${lib.escapeShellArg rexCommand} \
          skill setup --agent ${agent} ||
          warnEcho "Rex for Agents was not set up in ~/${directory}. Run: ${variable}=~/${directory} rex skill status"
      '') agentProfiles}
    else
      warnEcho "Rex for Agents was not set up, because Rex is not installed in ${rexApp}."
    fi
  '';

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
