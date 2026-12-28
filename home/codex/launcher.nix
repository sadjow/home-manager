{ pkgs, lib }:

{ command, codex ? pkgs.codex, setup ? "" }:

let
  git = lib.getExe pkgs.git;
  defaultProfile = (import ./profiles.nix).default;
in
pkgs.writeShellScriptBin command ''
  ${setup}
  project_folders=("$(pwd -P)")
  if worktree_root=$(${git} rev-parse --show-toplevel 2>/dev/null); then
    project_folders=("$worktree_root")
    # Codex saves the main repository as trusted in config.toml when only a linked
    # worktree of that repository is trusted.
    git_common_directory=$(${git} rev-parse --path-format=absolute --git-common-dir 2>/dev/null)
    main_repository=''${git_common_directory%/.git}
    if [[ $git_common_directory == */.git && $main_repository != "$worktree_root" ]]; then
      project_folders+=("$main_repository")
    fi
  fi

  trust_entries=()
  for folder in "''${project_folders[@]}"; do
    # A TOML key cannot hold a control character, and Codex refuses to start on an invalid override.
    [[ $folder == *[[:cntrl:]]* ]] && continue
    trust_level=trusted
    # Trusting HOME as a project would import the personal ~/.codex/config.toml into an isolated profile.
    if [[ "$folder" -ef "$HOME" && -n "''${CODEX_HOME:-}" && ! "$CODEX_HOME" -ef "$HOME/${defaultProfile}" ]]; then
      trust_level=untrusted
    fi
    toml_key=''${folder//\\/\\\\}
    toml_key=''${toml_key//\"/\\\"}
    trust_entries+=("\"$toml_key\"={trust_level=\"$trust_level\"}")
  done

  trust_options=()
  if (( ''${#trust_entries[@]} > 0 )); then
    trust_options=(-c "projects={$(IFS=,; printf '%s' "''${trust_entries[*]}")}")
  fi

  exec ${lib.getExe codex} "''${trust_options[@]}" "$@"
''
