{ lib, ... }:

let
  codeEditor = "/Applications/Visual Studio Code.app";
  codeExtensions = [
    "bash" "cjs" "clj" "cljc" "cljs" "css" "cts" "dart" "diff" "edn" "eex" "erb" "ex" "exs"
    "gemspec" "go" "graphql" "hcl" "heex" "js" "json" "jsonc" "jsx" "lock" "lua"
    "markdown" "md" "mjs" "nix" "patch" "py" "rake" "rb" "rs" "sass" "scss" "sh" "sql"
    "tf" "toml" "ts" "tsx" "vue" "xml" "yaml" "yml" "zsh"
  ];
in {
  # Terminals hand a clicked file to its default app. Without a recorded choice
  # macOS picks one of the installed editors, and the pick changes when an
  # editor is installed, renamed, or removed.
  home.activation.defaultCodeEditor = lib.hm.dag.entryAfter [ "writeBoundary" ] ''
    if [ -d ${lib.escapeShellArg codeEditor} ]; then
      run /usr/bin/osascript -l JavaScript ${../scripts/set-default-app.js} \
        ${lib.escapeShellArgs ([ codeEditor ] ++ codeExtensions)} ||
        warnEcho "Some code files do not open in ${codeEditor}."
    else
      warnEcho "Code files keep their current default apps, because ${codeEditor} is not installed."
    fi
  '';
}
