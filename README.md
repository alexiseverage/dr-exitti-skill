<p align="center">
  <img src="docs/assets/exitti-logo.png" width="414" alt="Exitti">
</p>

<p align="center">
  <strong>Close your terminal mid-session and Dr. Exitti will have a word with you.</strong>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="#shell-setup">Shell setup</a> &nbsp;·&nbsp;
  <a href="#quills-notebook">Streaks</a> &nbsp;·&nbsp;
  <a href="#faq">FAQ</a>
</p>

<p align="center">
  <img src="docs/assets/exitti-demo.gif" width="840" alt="After Claude Code closes abruptly, Quill appears on the next Codex launch. His dialogue types out one page at a time. Four Space presses later, Codex opens.">
</p>

<p align="center">
  Codex &nbsp;·&nbsp; Claude&nbsp;Code &nbsp;·&nbsp; Gemini&nbsp;CLI &nbsp;·&nbsp; GitHub&nbsp;Copilot&nbsp;CLI &nbsp;·&nbsp; OpenCode &nbsp;·&nbsp; Aider
</p>

Meet **Quill**, the possum scientist behind the clipboard. He keeps one notebook for all six labs. If you leave Claude Code hanging and open Codex tomorrow, he’ll be there with four pages of findings.

## Quick start

Dr. Exitti is an [Agent Skill](https://agentskills.io/) with a small Python launcher. It runs locally on **macOS and Linux** with **Python 3.9+** and an interactive terminal. Bash and Zsh can launch it automatically.

From a checkout, try the scene above without installing anything. The preview runs offline and leaves your streak alone.

```sh
python3 -I skills/exitti/scripts/exitti.py preview \
  --from claude --to codex --streak 3
```

Wait for **Press any key** on each page. Quill ignores early keypresses. If you interrupt a real lecture, he starts again on page one next time.

<details>
<summary>Read the demo dialogue</summary>

> Claude Code vanished. Switching to Codex? I work in BOTH labs.
>
> Claude Code left half a note. It ends with 'Yours since...' Since WHEN?
>
> THREE in a row. That's a pattern. I have to make a graph now.
>
> Use /exit in Claude Code. Wait for the shell. THEN close the window.

</details>

## Shell setup

**1. Install with [skills.sh](https://skills.sh).** Run this from any directory with Node.js 22.20+ and npm. You need Git access to this repository.

```sh
npx skills add alexiseverage/dr-exitti-skill --skill exitti \
  --global --agent codex --copy
```

If you already cloned the repository, run `npx skills add . --skill exitti --global --agent codex --copy` from its root. To disable CLI telemetry and audit requests, prefix either command with `DISABLE_TELEMETRY=1`.

**2. Choose the commands Quill watches.** The install above puts the skill in the shared agent directory. The launcher handles tracking across all six CLIs.

```sh
quill="$HOME/.agents/skills/exitti/scripts/exitti.py"
python3 -I "$quill" shell
```

This prints a block for Bash or Zsh. To watch only two clients, use `python3 -I "$quill" shell claude codex` instead. The block skips missing commands and preserves existing aliases and functions.

**3. Enable it.** Paste the printed block into your current shell to try it, or put it once at the end of `~/.zshrc` or `~/.bashrc` and open a new terminal. Replace any earlier Exitti block. Start your CLI as usual.

<details>
<summary>Prefer a single session without editing your shell?</summary>

Run the installed launcher from your project. Replace `claude` with `codex`, `gemini`, `copilot`, `opencode` or `aider` as needed. The launcher forwards any following arguments.

```sh
python3 -I "$HOME/.agents/skills/exitti/scripts/exitti.py" run --cli claude
```

Only sessions started through the launcher count. Run it again to hear any pending lecture.

</details>

## Quill’s notebook

| What happened | What Quill does |
| --- | --- |
| You quit cleanly | Resets his frustration and adds one to your clean streak. |
| You quit cleanly three times in a row | Gives you a compliment. Every third clean exit earns another. |
| A session disappears | Waits for your next interactive launch, even if you switch CLIs. |
| It happens again | Raises an eyebrow. By the third interruption, he’s making a graph. |
| Another tab is still running | Leaves it alone. Each live session has its own lock. |

Check your streaks, open sessions and pending lectures without changing them.

```sh
python3 -I "$HOME/.agents/skills/exitti/scripts/exitti.py" status
```

## FAQ

<details>
<summary>How does Quill know I left?</summary>

The launcher watches the process and its terminal. A normal zero exit counts as clean, whichever quit command you used. A killed process, a closed terminal or a failure after the interactive interface opens can leave an unfinished session. Quill can’t tell an accidental crash from a deliberate close.

</details>

<details>
<summary>What does he save?</summary>

Local counts, streaks and temporary identifiers for unfinished sessions. Files live in `$XDG_STATE_HOME/exitti`, usually `~/.local/state/exitti`. Exitti checks command-line options to distinguish an interactive launch from a batch command. It never saves arguments, prompts or transcripts. It reads keys only while its own dialogue is on screen.

</details>

<details>
<summary>Will he interrupt scripts or CI?</summary>

Pipes, help, version checks and recognized batch commands pass through without affecting your streak. Examples include `codex exec`, `claude -p`, `gemini -p`, `copilot -p`, `opencode run` and `aider -m`.

</details>

<details>
<summary>Why am I seeing a tiny ASCII possum?</summary>

Use a UTF-8 color terminal at least **70 columns × 20 rows** for the full portrait. Smaller windows and `NO_COLOR=1` use the text version. The minimum window is 40 × 10.

</details>

<details>
<summary>How do I update or uninstall it?</summary>

Repeat the installation command to refresh your copy. After an update, regenerate the shell block if the launcher path or supported commands changed.

To disconnect, remove the block from `# BEGIN Exitti` through `# END Exitti` in your shell startup file and open a new terminal. To also uninstall the skill, run `npx skills remove exitti --global --agent codex`. Your existing sessions and local history stay intact.

</details>

---

<p align="center">
  <a href="skills/exitti/SKILL.md">Skill instructions</a> &nbsp;·&nbsp;
  <a href="skills/exitti/scripts/dialogue.py">Dialogue</a> &nbsp;·&nbsp;
  <a href="CONTRIBUTING.md">Contributing</a> &nbsp;·&nbsp;
  <a href="SECURITY.md">Security</a> &nbsp;·&nbsp;
  <a href="LICENSE">MIT license</a>
</p>
