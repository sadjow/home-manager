{ pkgs, lib, ... }:

let
  opSharedSessionBroker = pkgs.writeShellApplication {
    name = "op-shared-session-broker";
    runtimeInputs = [
      pkgs._1password-cli
      pkgs.coreutils
      pkgs.tmux
    ];
    text = builtins.readFile ../scripts/op-shared-session-broker;
  };
  opSharedSessionRuntimeInputs = [
    opSharedSessionBroker
    pkgs.coreutils
    pkgs.tmux
  ];
  # 1Password ties a desktop-app authorization to a terminal. A command that has
  # none, such as one a coding agent runs, is asked for Touch ID every time, so
  # this runs `op` in one long-lived tmux pane whose authorization is reused.
  opSharedSession = pkgs.writeShellApplication {
    name = "op-shared-session";
    runtimeInputs = opSharedSessionRuntimeInputs;
    # `op run` starts the caller's program, which must see the caller's PATH
    # instead of the one this wrapper extends.
    text = ''
      caller_path=''${PATH#${lib.makeBinPath opSharedSessionRuntimeInputs}:}
    '' + builtins.readFile ../scripts/op-shared-session;
  };
in
{
  home.packages = [
    pkgs._1password-cli
    opSharedSession
  ];
}
