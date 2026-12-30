"""Only foreground, interactive conversations belong to Quill."""

NAMES = {
    "codex": "Codex",
    "claude": "Claude Code",
    "gemini": "Gemini CLI",
    "copilot": "GitHub Copilot",
    "opencode": "OpenCode",
    "aider": "Aider",
}

# The same short option can mean different things. In particular, -p selects
# a profile in Codex, but runs a single prompt in several other clients.
BATCH = {
    "codex": "-V",
    "claude": "-v -p --print --bg --background --tmux --sdk-url",
    "gemini": ("-v -p --prompt -l --list-extensions --list-sessions --delete-session "
               "--experimental-acp --experimental-zed-integration --acp"),
    "copilot": "-v -p --prompt --acp",
    "opencode": "-v -V",
    "aider": ("-m --message --msg -f --message-file --apply --apply-clipboard-edits --exit "
              "--show-repo-map --show-prompts --commit --lint --test --list-models "
              "--models --gui --browser --shell-completions --check-update --upgrade "
              "--install-main-branch --show-release-notes"),
}
UTILITIES = {
    "codex": ("agents exec e review login logout mcp plugin app-server remote-control app "
              "completion update doctor sandbox debug apply a queue archive delete "
              "migrate-rollouts migrate-nfs-db unarchive cloud exec-server features help"),
    "claude": ("agents auth auto-mode doctor install mcp plugin plugins setup-token "
               "update upgrade help gateway daemon logs purge remote-control rc respawn "
               "rm self-hosted-agent-proxy self-hosted-runner stop kill ultrareview"),
    "gemini": "mcp extensions skills hooks agents update help",
    "copilot": "completion help init login logout mcp plugin plugins skill update version",
    "opencode": ("run mini session auth models mcp plugin stats serve pair service reload "
                 "api acp debug upgrade uninstall completion generate agent export import "
                 "github pr web db help"),
    "aider": "",  # Positional arguments are files.
}
# Skip option operands when finding the subcommand, e.g. codex -p review exec.
VALUES = {
    "codex": ("-c --config --enable --disable --remote --remote-auth-token-env "
              "-i --image -m --model --local-provider -p --profile -s --sandbox "
              "-C --cd --add-dir -a --ask-for-approval"),
    "claude": ("--model --agent --agents --permission-mode --system-prompt --effort "
               "--append-system-prompt --settings --session-id -n --name --add-dir "
               "--plugin-dir --tools --mcp-config --setting-sources --fallback-model"),
    "gemini": ("-i --prompt-interactive -m --model -r --resume --approval-mode -o "
               "--output-format -e --extensions --include-directories"),
    "copilot": ("--agent --model -C --effort --reasoning-effort -i --interactive "
                "-n --name --add-dir --log-dir --log-level --mode --session-id "
                "--plugin-dir --attachment --context"),
    "opencode": ("-m --model --log-level -s --session --agent --port --hostname "
                 "--prompt --command --config --profile"),
    "aider": "--model --editor-model --weak-model --config --read --file",
}


def conversation(cli, args):
    batch = BATCH[cli].split()
    values = VALUES[cli].split()
    words = iter(args)
    first = None
    for word in words:
        if word == "--":
            break
        flag, equals, _ = word.partition("=")
        if flag in ("--help", "-h", "--version") or flag in batch:
            return False
        if len(word) > 2 and word[:2] in ("-p", "-m", "-f") and word[:2] in batch:
            return False
        if flag in values and not equals:
            next(words, None)
        elif not word.startswith("-") and first is None:
            first = word
    return first not in UTILITIES[cli].split()
