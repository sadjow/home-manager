{ pkgs, ghPackage, ollamaPackage, opencodePackage, piPackage }:

let
  providers = import ./t3-linux.nix;
  isolated = pkgs.lib.filter (instance: instance ? config.homePath)
    (builtins.attrValues providers);
  codexOptions = pkgs.lib.concatStringsSep " " (pkgs.lib.mapAttrsToList
    (key: value: "-c " + pkgs.lib.escapeShellArg "${key}=${builtins.toJSON value}")
    (import ./codex/profiles.nix).isolatedSettings);
  profileCommand = { driver, config, ... }:
    let
      directory = pkgs.lib.removePrefix "~/" config.homePath;
    in {
      name = "bin/${config.binaryPath}";
      path = pkgs.writeShellScript config.binaryPath ''
        set -eu
        directory="$HOME/${directory}"
        [[ -d "$directory" && ! -L "$directory" && -O "$directory" ]] || exit 1
        ${if driver == "claudeAgent" then ''
          unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR
          export CLAUDE_CONFIG_DIR="$directory"
          exec ${pkgs.lib.getExe pkgs.claude-code} "$@"
        '' else if driver == "codex" then ''
          unset OPENAI_API_KEY CODEX_API_KEY CODEX_ACCESS_TOKEN
          export CODEX_HOME="$directory"
          exec ${pkgs.lib.getExe pkgs.codex} ${codexOptions} "$@"
        '' else throw "Missing isolated launcher for ${driver}"}
      '';
    };
  # T3 requires agy >= 1.5.1 for model access. The locked nixpkgs has 1.3.5.
  # Source and SHA-512 come from Google's linux_amd64.json CLI manifest.
  antigravity = pkgs.antigravity-cli.overrideAttrs (final: previous: {
    version = "1.6.2";
    passthru = previous.passthru // { wholeVersion = "${final.version}-5702762789470208"; };
    src = pkgs.fetchurl {
      url = "https://storage.googleapis.com/antigravity-public/antigravity-cli/${final.passthru.wholeVersion}/linux-x64/cli_linux_x64.tar.gz";
      hash = "sha512-l85taWwE+MyHGpIJfAQ+D50JIpiWOn7Cr42bX3LYPcK2LrsGf78quNTQa7q7kUCFBNv9JPk/VX/TnUAIjNrpcQ==";
    };
  });
  packages = [
    ghPackage
    pkgs.awscli2
    pkgs.codex
    pkgs.claude-code
    antigravity
    piPackage
    pkgs.github-copilot-cli
    opencodePackage
    ollamaPackage
    pkgs.grok-build
    pkgs.cursor-cli
    pkgs.nodejs_22
  ];
  # Limit the profile to the primary commands. Grok's extra "agent" conflicts with Cursor.
  command = package: {
    name = "bin/${package.meta.mainProgram}";
    path = pkgs.lib.getExe package;
  };
  keyringCommand = name: args: {
    name = "bin/${name}";
    path = pkgs.writeShellScript name ''
      export PATH="${ghPackage}/bin:$PATH"
      exec /usr/bin/python3 ${../scripts/login-github-linux} ${pkgs.gnome-keyring}/bin/gnome-keyring-daemon ${args}
    '';
  };
in
pkgs.linkFarm "remote-agents" (map command packages ++ map profileCommand isolated ++ [
  (keyringCommand "gh-login" "")
  (keyringCommand "keyring-unlock" "--unlock-only")
  {
    name = "bin/aws-setup";
    path = pkgs.writeShellScript "aws-setup" ''
      exec /usr/bin/python3 -I ${../scripts/aws-setup} "$@"
    '';
  }
  {
    name = "bin/aws-vault";
    path = pkgs.writeShellScript "aws-vault" ''
      export AWS_VAULT_BACKEND=secret-service
      export AWS_VAULT_SECRET_SERVICE_COLLECTION_NAME=login
      exec ${pkgs.lib.getExe pkgs.aws-vault} "$@"
    '';
  }
  {
    name = "share/t3-providers.json";
    path = pkgs.writeText "t3-providers.json" (builtins.toJSON providers);
  }
  {
    name = "share/opencode.json";
    path = pkgs.writeText "opencode.json" (builtins.toJSON (import ./opencode-defaults.nix));
  }
])
