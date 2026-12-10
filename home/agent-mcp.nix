{ pkgs, lib, ... }:

let
  remoteMcpServers = import ./remote-mcp-servers.nix;
  claudeProfiles = import ./claude/profiles.nix;
  # The default profile keeps its state beside its directory, isolated ones inside theirs.
  claudeStateFiles = [ ".claude.json" ]
    ++ map (directory: "${directory}/.claude.json") (lib.attrValues claudeProfiles.isolated);
  reconcileAgentMcpServers = pkgs.writeShellApplication {
    name = "reconcile-agent-mcp-servers";
    runtimeInputs = [
      pkgs.codex
      pkgs.coreutils
      pkgs.gnugrep
      pkgs.jq
    ];
    text = builtins.readFile ../scripts/reconcile-agent-mcp-servers;
  };
  reconcileServers = audienceOption: lib.mapAttrsToList (name: url: ''
    ${lib.getExe reconcileAgentMcpServers} ${audienceOption} \
      ${lib.escapeShellArg name} \
      ${lib.escapeShellArg url} \
      ${lib.escapeShellArgs claudeStateFiles}
  '');
in
{
  home.activation.agentMcpServers = lib.hm.dag.entryAfter
    [ "restoreClaudeConfig" "restoreCursorConfig" ]
    (lib.concatStringsSep "\n" (
      reconcileServers "" remoteMcpServers.everyAgent
      ++ reconcileServers "--claude-code-only" remoteMcpServers.claudeCodeOnly
    ));
}
