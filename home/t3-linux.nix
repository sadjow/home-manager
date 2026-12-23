let
  organizations = import ./t3-organizations.nix;
in
import ./t3-personal.nix // organizations // {
  cursor_spireworks = organizations.cursor_spireworks // { enabled = false; };
  antigravity_stackbuildersantigravity = {
    driver = "antigravity";
    displayName = "StackBuildersAntigravity";
    enabled = false;
  };
}
