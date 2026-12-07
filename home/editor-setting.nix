{ pkgs, lib }:

let
  jsoncParser = pkgs.callPackage ../pkgs/jsonc-parser.nix { };
in
# `editor` is the editor's folder name in ~/Library/Application Support.
{ editor, key, value }: ''
  run env JSONC_PARSER=${jsoncParser} ${pkgs.nodejs}/bin/node ${../scripts/set-jsonc-setting.js} \
    "$HOME/Library/Application Support/${editor}/User/settings.json" \
    ${lib.escapeShellArgs [ key (builtins.toJSON value) ]}
''
