{ ... }:

{
  programs.ssh = {
    enable = true;
    enableDefaultConfig = false;

    # Host entries carry addresses and user names, so they stay in an
    # unmanaged file outside this public repository.
    includes = [ "config.local" ];

    settings."*" = {
      # UseKeychain exists only in Apple's OpenSSH build.
      IgnoreUnknown = "UseKeychain";
      UseKeychain = true;
      AddKeysToAgent = true;

      # id_rsa remains for servers that have not received the Ed25519 public key.
      IdentityFile = [
        "~/.ssh/id_ed25519"
        "~/.ssh/id_rsa"
      ];

      # Apple's /etc/ssh/crypto.conf places ecdh-sha2-nistp256 ahead of
      # OpenSSH's post-quantum default.
      KexAlgorithms = "^mlkem768x25519-sha256";
    };
  };
}
