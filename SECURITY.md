# Security

Report vulnerabilities privately to [@alexiseverage](https://github.com/alexiseverage). Use GitHub’s [private reporting form](https://github.com/alexiseverage/dr-exitti-skill/security/advisories/new) when available. If you can’t access it, use a private contact method on the maintainer’s profile or ask for a private channel without sharing details.

Include the affected commit, OS, shell, Python and CLI versions, the impact and a minimal reproduction with dummy input. Omit credentials, personal paths, chat content, terminal recordings and real history files. Please coordinate disclosure with the maintainer.

Security fixes target the latest version on `main`.

## Trust boundary

Enabling Exitti gives a local Python launcher control of how your shell starts selected commands. The quick install sources [setup.sh](skills/exitti/setup.sh) after installation and updates your shell startup file. Review the [launcher](skills/exitti/scripts/exitti.py) and [setup code](skills/exitti/scripts/setup_shell.py) before enabling them. Keep the installation directory writable only by trusted users.

Exitti uses local process status and file locks. It records counters and interrupted sessions in `$XDG_STATE_HOME/exitti` (default `~/.local/state/exitti`). The launcher sees CLI arguments to classify the command. It does not store prompts, arguments or transcripts. The skills installer and the CLIs you launch have their own network and privacy settings.

To disconnect immediately in a fresh shell, remove the marked Exitti block from your shell startup file before opening that shell. See [uninstall instructions](README.md#uninstall).
