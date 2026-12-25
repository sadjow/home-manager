{ pkgs }:

let
  inherit (pkgs) lib;
  directories = profiles: [ profiles.default ] ++ lib.attrValues profiles.isolated;
  claude = directories (import ./claude/profiles.nix);
  codex = directories (import ./codex/profiles.nix);
  privateDirectories = map (directory: "${directory}/skills")
    ([ ".agents" ".cursor" ] ++ claude ++ codex);
  python = pkgs.python3.withPackages (packages: [ packages.pyyaml ]);
in {
  inherit claude codex;
  commands = {
    agent-private-skills = pkgs.writeShellScriptBin "agent-private-skills" ''
      if (( $# )); then
        echo "Usage: agent-private-skills" >&2
        exit 2
      fi
      exec ${pkgs.bash}/bin/bash ${../scripts/link-private-skills} \
        "$HOME/.config/skills-private" ${lib.escapeShellArgs privateDirectories}
    '';
    agent-harness = pkgs.writeShellScriptBin "agent-harness" ''
      export PATH="${pkgs.git}/bin:$PATH"
      exec ${python}/bin/python3 -I ${../scripts/agent-harness} "$@"
    '';
  };
}
