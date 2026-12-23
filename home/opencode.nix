{ pkgs, lib, opencodePackage, ... }:

let
  remoteMcpServers = import ./remote-mcp-servers.nix;
  json = pkgs.formats.json { };
in
{
  home.packages = [ opencodePackage ];

  # Use only the local Ollama service. Project-level opencode.json files can
  # still override these global defaults when a repository needs them to.
  xdg.configFile."opencode/opencode.json".source = json.generate "opencode.json" (
    import ./opencode-defaults.nix // {
      mcp = lib.mapAttrs (_: url: {
        type = "remote";
        inherit url;
      }) remoteMcpServers.everyAgent;
    }
  );
}
