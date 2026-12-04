{ config, pkgs, lib, ... }:

let
  claudeProfiles = import ./claude/profiles.nix;
  codexProfiles = import ./codex/profiles.nix;
  userData = ".t3/userdata";
  # T3 Code starts the Antigravity runtime with this Gemini directory instead of
  # ~/.gemini. Its name was observed to be the SHA-256 of "antigravity".
  antigravityGeminiDirectory =
    "${userData}/providers/antigravity/${builtins.hashString "sha256" "antigravity"}";
  organizations = {
    spireworks = {
      displayName = "Spireworks";
      accentColor = "#7c3aed";
    };
    stackbuilders = {
      displayName = "Stack Builders";
      accentColor = "#ea580c";
    };
  };
  # Isolated profiles run through their wrapper command, and homePath points the
  # driver at the same config directory the wrapper exports.
  profileInstance = { driver, profiles, profile, organization }: organization // {
    inherit driver;
    enabled = true;
    config = {
      binaryPath = profile;
      homePath = "~/${profiles.isolated.${profile}}";
    };
  };
  claudeProfileInstance = instance: profileInstance (instance // {
    driver = "claudeAgent";
    profiles = claudeProfiles;
  });
  codexProfileInstance = instance: profileInstance (instance // {
    driver = "codex";
    profiles = codexProfiles;
  });
  settings = (pkgs.formats.json { }).generate "t3-code-settings.json" {
    providers = {
      cursor.enabled = false;
      grok.enabled = false;
      opencode.enabled = false;
    };
    providerInstances = {
      claudeAgent = {
        driver = "claudeAgent";
        enabled = true;
        config.binaryPath = "claude";
      };
      codex = {
        driver = "codex";
        enabled = true;
        config.binaryPath = "codex";
      };
      # T3 Code downloads the agy runtime it was released against and keeps the
      # Google sign-in in its own profile, so no binaryPath or homePath applies.
      antigravity = {
        driver = "antigravity";
        enabled = true;
      };
      claude_spireworks = claudeProfileInstance {
        profile = "claude-spireworks";
        organization = organizations.spireworks;
      };
      claude_stackbuilders = claudeProfileInstance {
        profile = "claude-stackbuilders";
        organization = organizations.stackbuilders;
      };
      codex_spireworks = codexProfileInstance {
        profile = "codex-spireworks";
        organization = organizations.spireworks;
      };
      cursor_spireworks = organizations.spireworks // {
        driver = "cursor";
        enabled = true;
        config.binaryPath = "cursor-agent";
      };
    };
  };
in
{
  # Started this way, the runtime neither discovers ~/.agents/skills nor resolves
  # "~/" to the home directory, so the shared skills are declared by absolute path.
  home.file."${antigravityGeminiDirectory}/config/skills.json".text = builtins.toJSON {
    entries = [{ path = "${config.home.homeDirectory}/.agents/skills"; }];
  };

  # T3 Code rewrites settings.json from its Settings UI and reloads it whenever
  # the file changes, so the declared providers merge into the writable runtime
  # file instead of replacing it with a store symlink.
  home.activation.t3CodeSettings = lib.hm.dag.entryAfter [ "linkGeneration" ] ''
    run ${pkgs.python3}/bin/python3 ${../scripts/reconcile-json-settings.py} \
      ${settings} \
      "$HOME/${userData}/settings.json" \
      "$HOME/${userData}/.home-manager-settings/settings.json"
  '';
}
