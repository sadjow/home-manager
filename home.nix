{ config, pkgs, lib, devenv, aith, ghPackage, piPackage, ... }:

let
  globalAgentInstructions = config.lib.file.mkOutOfStoreSymlink
    "${config.home.homeDirectory}/.config/home-manager/home/AGENTS.md";
  piProfile = { command, agentDirectory }: pkgs.writeShellScriptBin command ''
    pi_agent_dir="$HOME/${agentDirectory}"
    ${pkgs.coreutils}/bin/install -d -m 700 "$pi_agent_dir"

    export PI_CODING_AGENT_DIR="$pi_agent_dir"

    exec ${lib.getExe piPackage} "$@"
  '';
  piPersonal = piProfile {
    command = "pi-personal";
    agentDirectory = ".pi/agent";
  };
  piSpireworks = piProfile {
    command = "pi-spireworks";
    agentDirectory = ".pi-spireworks/agent";
  };
in {
  assertions = [
    {
      assertion = lib.versionAtLeast ghPackage.version "2.99.0";
      message = "GitHub CLI 2.99.0 or newer is required for issue and pull request media attachments.";
    }
  ];

  # Home Manager needs a bit of information about you and the paths it should
  # manage.
  home.username = "sadjow";
  home.homeDirectory = "/Users/sadjow";

  # This value determines the Home Manager release that your configuration is
  # compatible with. This helps avoid breakage when a new Home Manager release
  # introduces backwards incompatible changes.
  #
  # You should not change this value, even if you update Home Manager. If you do
  # want to update the value, then make sure to first check the Home Manager
  # release notes.
  home.stateVersion = "24.11"; # Please read the comment before changing.

  imports = [
    ./home/nix
    ./home/agent-skills.nix
    ./home/agent-mcp.nix
    ./home/browser-harness.nix
    ./home/claude-code.nix
    ./home/claude-desktop.nix
    ./home/chatgpt-desktop.nix
    ./home/codex.nix
    ./home/t3-code.nix
    ./home/ollama.nix
    ./home/opencode.nix
    # ./home/claude-code-settings.nix  # Disabled - Claude Code manages its own MCP servers
    ./home/shell.nix
    ./home/git.nix
    ./home/ssh.nix
    ./home/cursor.nix
    ./home/default-apps.nix
    ./home/one-password.nix
    ./home/rex.nix
  ];

  # The home.packages option allows you to install Nix packages into your
  # environment.
  home.packages = [
    # devenv - Fast, Declarative, Reproducible, and Composable Developer Environments
    devenv.packages.${pkgs.system}.default
    aith.packages.${pkgs.system}.default

    pkgs.git
    pkgs.tmux
    pkgs.awscli2
    pkgs.aws-vault
    pkgs.bat
    pkgs.direnv
    pkgs.nmap
    pkgs.mqttui
    pkgs.ripgrep
    pkgs.pstree
    ghPackage  # GitHub CLI
    pkgs.asdf-vm
    pkgs.neovim
    # Install one desktop format to avoid duplicate font faces in Font Book.
    (pkgs.runCommandLocal "${pkgs.jetbrains-mono.name}-desktop" { } ''
      mkdir -p "$out/share/fonts"
      ln -s ${pkgs.jetbrains-mono}/share/fonts/opentype "$out/share/fonts/opentype"
    '')
    (pkgs.fira-code.override { useVariableFont = false; })
    pkgs.ruby
    pkgs.nodejs_22  # Node.js 22.x LTS
    pkgs.cocoapods
    pkgs.dart
    pkgs.ffmpeg
    pkgs.cachix
    pkgs.git-lfs
    pkgs.jq
    pkgs.github-copilot-cli
    piPackage
    piPersonal
    piSpireworks

    # # It is sometimes useful to fine-tune packages, for example, by applying
    # # overrides. You can do that directly here, just don't forget the
    # # parentheses. Maybe you want to install Nerd Fonts with a limited number of
    # # fonts?
    # (pkgs.nerdfonts.override { fonts = [ "FantasqueSansMono" ]; })

    # # You can also create simple shell scripts directly inside your
    # # configuration. For example, this adds a command 'my-hello' to your
    # # environment:
    # (pkgs.writeShellScriptBin "my-hello" ''
    #   echo "Hello, ${config.home.username}!"
    # '')
  ];



  # Home Manager is pretty good at managing dotfiles. The primary way to manage
  # plain files is through 'home.file'.
  home.file = {
    # Keep shared agent guidance in one versioned source of truth.
    "AGENTS.md" = {
      source = globalAgentInstructions;
      force = true;
    };
    ".codex/AGENTS.md" = {
      source = globalAgentInstructions;
      force = true;
    };

    # Global asdf tool versions
    ".tool-versions".text = ''
      ruby 3.2.9
      nodejs 22.17.1
      elixir system
      terraform system
      yarn system
    '';

    # # Building this configuration will create a copy of 'dotfiles/screenrc' in
    # # the Nix store. Activating the configuration will then make '~/.screenrc' a
    # # symlink to the Nix store copy.
    # ".screenrc".source = dotfiles/screenrc;

    # # You can also set the file content immediately.
    # ".gradle/gradle.properties".text = ''
    #   org.gradle.console=verbose
    #   org.gradle.daemon.idletimeout=3600000
    # '';
  };

  # Home Manager can also manage your environment variables through
  # 'home.sessionVariables'. These will be explicitly sourced when using a
  # shell provided by Home Manager. If you don't want to manage your shell
  # through Home Manager then you have to manually source 'hm-session-vars.sh'
  # located at either
  #
  #  ~/.nix-profile/etc/profile.d/hm-session-vars.sh
  #
  # or
  #
  #  ~/.local/state/nix/profiles/profile/etc/profile.d/hm-session-vars.sh
  #
  # or
  #
  #  /etc/profiles/per-user/sadjow/etc/profile.d/hm-session-vars.sh
  #
  home.sessionVariables = {
    EDITOR = "nvim";
    # Ensure direnv is always available in PATH for all applications
    PATH = "$PATH:${pkgs.direnv}/bin";
  };

  # Add direnv initialization to session startup for all shell types
  home.sessionPath = [
    "${pkgs.direnv}/bin"
    "$HOME/.pub-cache/bin"  # Dart pub global packages (fvm, etc.)
  ];

  # Spotlight indexes copied apps and skips the links into the Nix store that this
  # state version installs by default.
  targets.darwin.copyApps.enable = true;
  targets.darwin.linkApps.enable = false;

  # Let Home Manager install and manage itself.
  programs.home-manager.enable = true;
  programs.gpg.enable = true;
}
