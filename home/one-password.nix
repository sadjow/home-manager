{ config, pkgs, lib, ... }:

let
  sessionName = "op-shared-session";
  stateDirectory = "${config.xdg.stateHome}/${sessionName}";
  tmuxSocket = "${stateDirectory}/tmux.sock";
  requestsVariable = "OP_SHARED_SESSION_REQUESTS";
  agentLabel = config.launchd.agents.${sessionName}.config.Label;

  opSharedSessionBroker = pkgs.writeShellApplication {
    name = "op-shared-session-broker";
    runtimeInputs = [
      pkgs._1password-cli
      pkgs.coreutils
      pkgs.tmux
    ];
    text = builtins.readFile ../scripts/op-shared-session-broker;
  };
  tmuxConfiguration = pkgs.writeText "op-shared-session-tmux.conf" ''
    new-session -d -s ${sessionName} "${lib.escapeShellArgs [
      (lib.getExe opSharedSessionBroker)
      sessionName
      stateDirectory
      requestsVariable
    ]}"
    # A foreground server starts with exit-empty off; with it on, the server
    # stops with the broker, so the next command starts both again.
    set-option -g exit-empty on
  '';
  opSharedSessionServer = pkgs.writeShellApplication {
    name = "op-shared-session-server";
    runtimeInputs = [
      pkgs.coreutils
      pkgs.tmux
    ];
    # `exec` and the foreground flag keep tmux as the process launchd started.
    text = ''
      install -d -m 700 ${lib.escapeShellArg stateDirectory}
      exec tmux -S ${lib.escapeShellArg tmuxSocket} -f ${tmuxConfiguration} -D
    '';
  };
  opSharedSessionRuntimeInputs = [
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
      session_name=${lib.escapeShellArg sessionName}
      tmux_socket=${lib.escapeShellArg tmuxSocket}
      requests_variable=${lib.escapeShellArg requestsVariable}
      agent_label=${lib.escapeShellArg agentLabel}
    '' + builtins.readFile ../scripts/op-shared-session;
  };
in
{
  home.packages = [
    pkgs._1password-cli
    opSharedSession
  ];

  # macOS asks "would like to access data from other apps" on behalf of the
  # application that started the process tree `op` runs in, and discards the
  # answer once that application quits; from then on it asks on every command.
  # A tmux server that launchd starts is its own responsible process and lives
  # as long as the pane does, and macOS shows no such prompt for it.
  launchd.agents.${sessionName} = {
    enable = true;
    config.ProgramArguments = [ (lib.getExe opSharedSessionServer) ];
  };
}
