let
  modelName = "qwen3.6:35b";
  model = "ollama/${modelName}";
in
{
  "$schema" = "https://opencode.ai/config.json";

  autoupdate = false;
  share = "disabled";
  enabled_providers = [ "ollama" ];

  inherit model;
  small_model = model;

  provider.ollama = {
    npm = "@ai-sdk/openai-compatible";
    name = "Ollama (local)";
    options = {
      baseURL = "http://127.0.0.1:11434/v1";
      timeout = 600000;
      chunkTimeout = 60000;
    };
    models.${modelName} = {
      name = "Qwen 3.6 35B (local)";
      limit = {
        context = 65536;
        output = 16384;
      };
    };
  };
}
