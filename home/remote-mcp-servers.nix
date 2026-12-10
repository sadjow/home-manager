{
  everyAgent = {
    excalidraw = "https://mcp.excalidraw.com";
  };

  # `codex mcp add` waits for a browser sign-in when a server uses OAuth, which
  # would stall activation, so a server that needs a sign-in is installed for
  # Claude Code alone, where `/mcp` starts the sign-in on request.
  claudeCodeOnly = {
    builder-clock = "https://mcp.builderclock.com/mcp";
  };
}
