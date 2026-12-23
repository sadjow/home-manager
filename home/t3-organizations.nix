let
  claudeProfiles = import ./claude/profiles.nix;
  codexProfiles = import ./codex/profiles.nix;
  organizations = import ./organizations.nix;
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
in
{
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
}
