# Isolated profiles sign in to their own account and keep separate runtime state
# under their own CODEX_HOME.
{
  default = ".codex";
  isolated = {
    codex-spireworks = ".codex-spireworks";
  };
  # The login keychain is shared by every profile. Store both kinds of sign-in in CODEX_HOME.
  isolatedSettings = {
    cli_auth_credentials_store = "file";
    mcp_oauth_credentials_store = "file";
  };
}
