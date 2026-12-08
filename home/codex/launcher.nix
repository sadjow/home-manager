{ pkgs, lib }:

{ command, codex ? pkgs.codex, setup ? "", options ? [ ] }:

let
  git = lib.getExe pkgs.git;
in
pkgs.writeShellScriptBin command ''
  ${setup}
  # Codex has no setting that trusts every folder, and it matches trust entries by
  # exact path, so each start trusts the project it starts in, for that session only.
  trusted_folders=("$(pwd -P)")
  if worktree_root=$(${git} rev-parse --show-toplevel 2>/dev/null); then
    trusted_folders=("$worktree_root")
    # Codex saves the main repository as trusted in config.toml when only a linked
    # worktree of that repository is trusted.
    git_common_directory=$(${git} rev-parse --path-format=absolute --git-common-dir 2>/dev/null)
    main_repository=''${git_common_directory%/.git}
    if [[ $git_common_directory == */.git && $main_repository != "$worktree_root" ]]; then
      trusted_folders+=("$main_repository")
    fi
  fi

  trust_entries=()
  for folder in "''${trusted_folders[@]}"; do
    # A TOML key cannot hold a control character, and Codex refuses to start on an invalid override.
    [[ $folder == *[[:cntrl:]]* ]] && continue
    toml_key=''${folder//\\/\\\\}
    toml_key=''${toml_key//\"/\\\"}
    trust_entries+=("\"$toml_key\"={trust_level=\"trusted\"}")
  done

  trust_options=()
  if (( ''${#trust_entries[@]} > 0 )); then
    trust_options=(-c "projects={$(IFS=,; printf '%s' "''${trust_entries[*]}")}")
  fi

  exec ${lib.getExe codex} ${lib.escapeShellArgs options} "''${trust_options[@]}" "$@"
''
