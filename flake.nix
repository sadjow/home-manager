{
  description = "Home Manager configuration";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

    # Keep GitHub CLI current without forcing all Home Manager packages to update.
    nixpkgs-gh.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

    # Keep Ollama current without forcing all Home Manager packages to update.
    nixpkgs-ollama.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

    # Home manager - using master branch to match nixpkgs-unstable
    home-manager = {
      url = "github:nix-community/home-manager/master";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    # Needed for macOS support
    darwin = {
      url = "github:lnl7/nix-darwin";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    devenv = {
      url = "github:cachix/devenv/latest";
    };

    claude-code = {
      url = "github:sadjow/claude-code-nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    codex-cli = {
      url = "github:sadjow/codex-cli-nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    # Keep OpenCode current without forcing all Home Manager packages to update.
    nixpkgs-opencode.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

    skills = {
      url = "github:sadjow/skills";
      flake = false;
    };

    rex = {
      url = "https://pkgs.superlogical.com/rex/nix/stable.tar.gz";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    pi-nix.url = "github:sadjow/pi-nix";

    aith = {
      url = "github:sadjow/aith";
      inputs.nixpkgs.follows = "nixpkgs";
    };

  };

  outputs = { self, nixpkgs, nixpkgs-gh, nixpkgs-ollama, nixpkgs-opencode, pi-nix, home-manager, darwin, devenv, claude-code, codex-cli, aith, skills, rex, ... }:
    let
      darwinSystem = "aarch64-darwin";
      linuxSystem = "x86_64-linux";
      agentPackagesFor = system: {
        ghPackage = nixpkgs-gh.legacyPackages.${system}.gh;
        ollamaPackage = nixpkgs-ollama.legacyPackages.${system}.ollama;
        opencodePackage = nixpkgs-opencode.legacyPackages.${system}.opencode;
        piPackage = pi-nix.packages.${system}.default;
      };
      nixpkgsFor = nixpkgs.lib.genAttrs [ darwinSystem linuxSystem ] (system: import nixpkgs {
        inherit system;
        config = {
          allowUnfree = true;
        };
        overlays = [
          claude-code.overlays.default
          codex-cli.overlays.default
        ];
      });
    in
    {
      packages.${linuxSystem} = {
        remote-rex =
          let
            pkgs = nixpkgsFor.${linuxSystem};
            package = rex.packages.${linuxSystem}.default;
          in pkgs.linkFarm "remote-rex" [
            { name = "bin/rex"; path = pkgs.lib.getExe package; }
            { name = "bin/tmux"; path = pkgs.lib.getExe pkgs.tmux; }
            { name = "bin/jq"; path = pkgs.lib.getExe pkgs.jq; }
            { name = "share/terminfo"; path = "${package}/share/terminfo"; }
            { name = "share/skills/rex-project-services"; path = "${skills}/skills/rex-project-services"; }
            { name = "share/skills/tmux-project-services"; path = "${skills}/skills/tmux-project-services"; }
          ];

        remote-harness =
          let
            pkgs = nixpkgsFor.${linuxSystem};
            tools = import ./home/agent-tools.nix { inherit pkgs; };
            commands = pkgs.lib.mapAttrsToList (name: package: {
              name = "bin/${name}";
              path = pkgs.lib.getExe package;
            }) tools.commands;
            portableSkills = map (name: {
              name = "share/skills/${name}";
              path = "${skills}/skills/${name}";
            }) [
              "evolve-agent-harness"
              "github-media-attachments"
              "improve-project-agent-harness"
              "reorderable-list-ux"
            ];
          in pkgs.linkFarm "remote-harness" (commands ++ portableSkills);

        remote-agents = import ./home/remote-agents.nix (
          agentPackagesFor linuxSystem // { pkgs = nixpkgsFor.${linuxSystem}; }
        );
      };

      checks = nixpkgs.lib.genAttrs [ darwinSystem ] (system:
        let
          pkgs = nixpkgsFor.${system};
          linuxHarness = self.packages.${linuxSystem}.remote-harness.entries;
        in
        {
          claude-settings = pkgs.runCommand "claude-settings-check" {
            nativeBuildInputs = [ pkgs.python3 ];
          } ''
            cp -R ${self} source
            chmod -R u+w source
            cd source
            python3 tests/test_claude_settings.py SettingsReconciliationTest
            touch "$out"
          '';

          editor-settings = pkgs.runCommand "editor-settings-check" {
            nativeBuildInputs = [ pkgs.nodejs pkgs.python3 ];
            JSONC_PARSER = pkgs.callPackage ./pkgs/jsonc-parser.nix { };
          } ''
            cp -R ${self} source
            chmod -R u+w source
            cd source
            python3 tests/test_editor_settings.py
            touch "$out"
          '';

          codex-settings = pkgs.runCommand "codex-settings-check" {
            nativeBuildInputs = [ (pkgs.python3.withPackages (ps: [ ps.tomlkit ])) ];
          } ''
            cp -R ${self} source
            chmod -R u+w source
            cd source
            python3 tests/test_codex_settings.py
            python3 tests/test_codex_daemon.py
            touch "$out"
          '';

          agent-mcp-servers = pkgs.runCommand "agent-mcp-servers-check" {
            nativeBuildInputs = [ pkgs.bash pkgs.coreutils pkgs.jq pkgs.python3 ];
          } ''
            cp -R ${self} source
            chmod -R u+w source
            cd source
            python3 tests/test_agent_mcp_servers.py
            touch "$out"
          '';

          agent-skills = pkgs.runCommand "agent-skills-check" {
            nativeBuildInputs = [
              pkgs.bash
              pkgs.git
              (pkgs.python3.withPackages (packages: [ packages.pyyaml ]))
              pkgs.coreutils
              pkgs.findutils
              pkgs.gnugrep
              pkgs.gnused
            ];
          } ''
            cp -R ${self} source
            chmod -R u+w source
            cd source
            bash scripts/check-agent-skills
            # Validate the selected sources without building Linux executables on the Mac.
            test -s ${linuxHarness."share/skills/reorderable-list-ux"}/SKILL.md
            test -s ${linuxHarness."share/skills/improve-project-agent-harness"}/SKILL.md
            python3 tests/test_agent_harness.py
            python3 tests/test_linux_agents.py
            python3 tests/test_provision_linux.py
            touch "$out"
          '';

          agent-instructions = pkgs.runCommand "agent-instructions-check" {
            nativeBuildInputs = [ pkgs.bash pkgs.coreutils pkgs.diffutils pkgs.python3 ];
          } ''
            cp -R ${self} source
            chmod -R u+w source
            cd source
            bash scripts/check-agent-instructions
            touch "$out"
          '';

          claude-agents = pkgs.runCommand "claude-agents-check" {
            nativeBuildInputs = [ pkgs.bash pkgs.coreutils pkgs.gnused ];
          } ''
            cp -R ${self} source
            chmod -R u+w source
            cd source
            bash scripts/check-claude-agents
            touch "$out"
          '';

          codex-launcher =
            let
              launcher = import ./home/codex/launcher.nix { inherit pkgs; inherit (pkgs) lib; };
              printsArguments = pkgs.writeShellScriptBin "codex" ''
                printf '%s\n' "$@"
              '';
              launch = pkgs.lib.getExe (launcher {
                command = "codex";
                codex = printsArguments;
              });
            in
            pkgs.runCommand "codex-launcher-check" {
              nativeBuildInputs = [ pkgs.git pkgs.python3 ];
            } ''
              export HOME="$TMPDIR/home"
              mkdir -p "$HOME" repository/nested 'outside "quoted" \folder'
              git -C repository init --quiet
              git -C repository -c user.name=check -c user.email=check@example.invalid \
                commit --quiet --allow-empty --message "chore: start the repository"
              git -C repository worktree add --quiet ../linked
              mkdir linked/nested
              check="python3 ${./tests/check_codex_launcher_arguments.py}"

              (cd repository/nested && ${launch} resume --last) > in-repository
              $check in-repository --trusted "$(cd repository && pwd -P)" -- resume --last

              (cd linked/nested && ${launch}) > in-linked-worktree
              $check in-linked-worktree \
                --trusted "$(cd linked && pwd -P)" --trusted "$(cd repository && pwd -P)"

              (cd 'outside "quoted" \folder' && ${launch}) > outside-repository
              $check outside-repository --trusted "$(cd 'outside "quoted" \folder' && pwd -P)"

              mkdir -p "$HOME/.codex" "$HOME/.codex-work"
              physical_home=$(cd "$HOME" && pwd -P)
              (cd "$HOME" && CODEX_HOME="$HOME/.codex" ${launch}) > personal-home
              $check personal-home --trusted "$physical_home"
              (cd "$HOME" && CODEX_HOME="$HOME/.codex-work" ${launch} resume --last) > isolated-home
              $check isolated-home --untrusted "$physical_home" -- resume --last
              (cd repository/nested && CODEX_HOME="$HOME/.codex-work" ${launch}) > isolated-repository
              $check isolated-repository --trusted "$(cd repository && pwd -P)"
              touch "$out"
            '';

          desktop-launchers =
            let
              launchersOf = product: { command, profiles }:
                pkgs.lib.mapAttrsToList (profile: profileDirectory:
                  let
                    organization = pkgs.lib.removePrefix "${command}-" profile;
                  in
                  {
                    inherit product organization profileDirectory;
                    package = pkgs.lib.findSingle
                      (package: pkgs.lib.getName package == "${pkgs.lib.toLower product}-desktop-${organization}")
                      (throw "No ${product} launcher app for ${profile}")
                      (throw "Several ${product} launcher apps for ${profile}")
                      self.homeConfigurations.sadjow.config.home.packages;
                  }) profiles.isolated;
              launchers = pkgs.lib.concatLists (pkgs.lib.mapAttrsToList launchersOf {
                Claude = { command = "claude"; profiles = import ./home/claude/profiles.nix; };
                ChatGPT = { command = "codex"; profiles = import ./home/codex/profiles.nix; };
              });
            in
            pkgs.runCommand "desktop-launchers-check" { nativeBuildInputs = [ pkgs.python3 ]; } ''
              python3 ${./tests/check_desktop_launchers.py} \
                ${pkgs.writeText "desktop-launchers.json" (builtins.toJSON launchers)}
              touch "$out"
            '';

          claude-wrapper = pkgs.runCommand "claude-wrapper-check" { } ''
            export HOME="$TMPDIR/home"
            mkdir -p "$HOME"
            ${self.homeConfigurations.sadjow.config.home.activation.claudeStableLink.data}

            usage=$("$HOME/.local/bin/claude" mcp --help)
            if [[ "$usage" != "Usage: claude mcp "* ]]; then
              echo "The claude wrapper did not pass its first argument to Claude Code as the subcommand:" >&2
              echo "$usage" >&2
              exit 1
            fi
            touch "$out"
          '';
        });

      homeConfigurations."sadjow" = home-manager.lib.homeManagerConfiguration {
        pkgs = nixpkgsFor.${darwinSystem};

        modules = [
          ./home.nix
          { _module.args.devenv = devenv; }
          { _module.args.aith = aith; }
          { _module.args.skills = skills; }
          { _module.args = agentPackagesFor darwinSystem; }
        ];
      };

      darwinConfigurations."codecraft" = darwin.lib.darwinSystem {
        system = "aarch64-darwin";
        modules = [
          ./darwin-configuration.nix
        ];
      };
    };
}
