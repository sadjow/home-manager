{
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
  # T3 can use agy on PATH or its own managed runtime, with a separate Google sign-in.
  antigravity = {
    driver = "antigravity";
    enabled = true;
  };
}
