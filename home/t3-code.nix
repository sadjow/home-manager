{ config, pkgs, lib, ... }:

let
  userData = ".t3/userdata";
  settings = (pkgs.formats.json { }).generate "t3-code-settings.json" {
    providers = {
      cursor.enabled = false;
      grok.enabled = false;
      opencode.enabled = false;
    };
    providerInstances = import ./t3-personal.nix // import ./t3-organizations.nix;
  };
in
{
  # T3 Code starts the Antigravity runtime with a private Gemini directory. At each
  # start it links that directory's config/skills.json to this file and removes any
  # other link it finds in that place, so the manifest is declared here. The runtime
  # neither treats ~/.agents/skills as a user skill directory nor resolves "~/" to
  # the home directory, so the shared skills are declared by absolute path.
  home.file.".gemini/config/skills.json".text = builtins.toJSON {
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
