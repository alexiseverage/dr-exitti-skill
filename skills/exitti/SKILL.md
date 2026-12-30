---
name: exitti
description: Set up, preview, troubleshoot or remove Dr. Exitti, a pixel-art terminal companion for Codex CLI, Claude Code, Gemini CLI, GitHub Copilot CLI, OpenCode and Aider. Use when someone asks for Exitti, Quill, an interactive lecture after an interrupted AI session, or clean exit streaks across coding agents.
license: MIT
metadata:
  author: alexiseverage
  source: alexiseverage/dr-exitti-skill
---

# Dr. Exitti

Dr. Exitti keeps watch between interactive AI CLI sessions on macOS and Linux. Installing this skill makes it discoverable. The [launcher](scripts/exitti.py) must start each session to track it. If Claude Code disappears and the next launch is Codex, Quill remembers both labs.

## Preview Dr. Exitti

Resolve commands from this installed skill's directory. Use Python 3.9+ with the standard library. Previews run offline without an account, a CLI installation or changes to history.

```sh
python3 -I scripts/exitti.py preview --still
python3 -I scripts/exitti.py preview
python3 -I scripts/exitti.py preview --from claude --to codex --streak 3
```

Use the still for an agent shell or captured output. Play the animated preview only in a terminal where the user can press keys. Give the user the absolute command if they need to run it in their own terminal.

Use a UTF-8 color terminal at least 70 columns by 20 rows for the full [Quill portrait](assets/exitti.txt). Dr. Exitti wears black glasses and a lab coat and carries a clipboard. Smaller windows and `NO_COLOR=1` use a compact text portrait. The minimum is 40 by 10.

## Enable tracking

1. Check the user's shell, `python3` and the requested executable names on PATH. The supported names are `codex`, `claude`, `gemini`, `copilot`, `opencode` and `aider`. Keep existing customizations intact.
2. For a single session use the absolute launcher path from the intended project. For example, run `python3 -I /path/to/exitti/scripts/exitti.py run --cli claude --continue`. Bare `run` still launches Codex. Arguments after the selector go to the CLI unchanged.
3. For Bash or Zsh run `python3 -I scripts/exitti.py shell` to print a block covering all supported clients. For example, use `shell codex claude` to track just those two commands. At shell startup the block skips missing executables, aliases and existing functions. If a command is skipped, report the collision before changing it.
4. For a requested persistent setup from the global `~/.agents/skills/exitti` installation, run `source ~/.agents/skills/exitti/setup.sh` in the intended Bash or Zsh shell. [Setup](setup.sh) loads the functions there and [maintains one marked block](scripts/setup_shell.py) in that shell’s startup file. By default it covers all supported commands. Pass names after `setup.sh` to limit the list. A separate agent process cannot change a parent terminal’s functions. For a temporary setup, use only the printed block.
5. In a new shell check each requested command with `type` and `--version`. Run `python3 -I scripts/exitti.py status` to inspect the counts. Report the path, scope and checks. Avoid opening a nested interactive session in the user's profile to test setup.

To disconnect, run `source ~/.agents/skills/exitti/setup.sh --remove` in the same shell type before uninstalling and start a new shell. If setup is missing, remove only the block between `# BEGIN Exitti` and `# END Exitti`. Preserve unrelated settings, running sessions, and state.

## Check memory and streaks

Use `status` to see active and unfinished sessions, the CLI responsible for each pending lecture, both streaks and totals. Reading status leaves state untouched.

- Quill gets more annoyed with consecutive interruptions. One clean exit resets his frustration. Every third consecutive clean exit earns a short compliment as the CLI closes. No keypress is required for a compliment.
- The next tracked launch collects abandoned sessions into one four-page lecture. It counts each interruption once and uses the most recent marker to name the previous CLI. A second launch during the lecture waits. Live sessions in other tabs can finish normally.
- [Memory](scripts/memory.py) lives in `$XDG_STATE_HOME/exitti` or `~/.local/state/exitti`. Each live launcher locks an empty `.session` file. The local `history.json` stores counters by CLI, streaks and temporary marker IDs for pending lectures. Older unprefixed markers belong to Codex. Lock files can remain after clean exits.

## Diagnose a lecture

- A normal zero exit is clean, regardless of the exact command used. The launcher never reads CLI keystrokes or transcripts. It cannot reconstruct sessions launched outside Exitti.
- A killed launcher, a signal, or a failure after the terminal UI takes over can leave an unfinished session. An ordinary argument or setup error before the UI starts is ignored. A zero-status shutdown is indistinguishable from any other clean exit.
- Pipes, help, version checks and recognized [batch commands](scripts/clients.py) pass through without changing streaks or dismissing lectures. Examples include `codex exec`, `claude -p`, `gemini -p`, `copilot -p`, `opencode run` and `aider -m`. A CLI update can introduce new flags. Check its help when diagnosing a misclassified command.
- The [dialogue player](scripts/dialogue.py) types each page, discards early keystrokes and waits for a new key at every prompt, including the last. Interrupting exits the launcher and keeps the lecture pending. There is no skip control.
- `run` returns the CLI status, or 128 plus the signal number for a signaled exit. A missing executable returns 127. Other commands return 0 on success, 2 for incorrect usage or missing interactive input, 130 on interruption and 1 on a local I/O error.
