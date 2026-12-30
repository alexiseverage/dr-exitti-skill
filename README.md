<p align="center">
  <img src="docs/assets/exitti-logo.png" width="414" alt="Exitti">
</p>

<p align="center">
  <strong>Close your terminal mid-session and Dr. Exitti will have a word with you.</strong>
</p>

## Quick install

Copy the whole block and run it once in **Bash or Zsh**. You’ll need macOS or Linux, Python 3.9+, Node.js 22.20+, npm and Git access.

```sh
npx -y skills add -g -a codex -y \
  alexiseverage/dr-exitti-skill &&
source ~/.agents/skills/exitti/setup.sh
```

Launch any supported CLI **in this terminal**. Setup adds one marked block to your shell startup file for future sessions. Quill tracks all six by default. Codex itself is optional.

<p align="center">
  <a href="#preview">Preview</a> &nbsp;·&nbsp;
  <a href="#shell-setup">Setup</a> &nbsp;·&nbsp;
  <a href="#quills-notebook">Streaks</a> &nbsp;·&nbsp;
  <a href="#faq">FAQ</a> &nbsp;·&nbsp;
  <a href="#uninstall">Uninstall</a>
</p>

<p align="center">
  <img src="docs/assets/exitti-demo.gif" width="840" alt="A Claude Code window closes without /exit. On the next Codex launch, Quill delivers four pages about the interrupted Claude Code session. Each Space press advances one page. Codex opens and exits cleanly with /exit.">
</p>

<p align="center">
  Codex &nbsp;·&nbsp; Claude&nbsp;Code &nbsp;·&nbsp; Gemini&nbsp;CLI &nbsp;·&nbsp; GitHub&nbsp;Copilot&nbsp;CLI &nbsp;·&nbsp; OpenCode &nbsp;·&nbsp; Aider
</p>

Meet **Quill**, the possum scientist behind this [Agent Skill](https://agentskills.io/). He keeps one notebook for all six labs. If you leave Claude Code hanging and open Codex tomorrow, he’ll be there with four pages of findings.

## Preview

Try the scene above from a checkout without installing anything. The preview runs offline and leaves your streak alone.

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

Quill automatically tracks all six supported commands he finds. He skips missing commands and leaves existing aliases and functions alone. The `codex` installer target selects the shared `~/.agents/skills` directory. Codex itself is optional.

<details>
<summary>Optional · Watch only specific CLIs</summary>

After installation, pass the commands you want to [setup.sh](skills/exitti/setup.sh). For example, to track only Claude Code and Codex, run

```sh
source ~/.agents/skills/exitti/setup.sh claude codex
```

Choose from `codex`, `claude`, `gemini`, `copilot`, `opencode` and `aider`. Run setup without names to restore the default. When narrowing the list, open a fresh terminal to drop the old functions.

</details>

<details>
<summary>What changes in my shell?</summary>

The first command installs the skill. The two `-y` flags accept the npm and skills CLI prompts. The second command runs [setup](skills/exitti/scripts/setup_shell.py) only if installation succeeds. It loads the functions now and maintains a single block between `# BEGIN Exitti` and `# END Exitti`.

Zsh uses `~/.zshrc` or `$ZDOTDIR/.zshrc`. Bash uses `~/.bashrc` or the active login profile for a login shell. Setup prints the file it selected. Run the quick install again to update Exitti. If you customized the command list, keep those names after `setup.sh`.

To review the generated block without applying it, run `python3 -I skills/exitti/scripts/exitti.py shell` from a checkout.

</details>

<details>
<summary>Optional · Install from a checkout or disable installer telemetry</summary>

From the repository root, replace `alexiseverage/dr-exitti-skill` with `.` in the quick install command. To disable CLI telemetry and audit requests, put `DISABLE_TELEMETRY=1` before `npx`.

</details>

<details>
<summary>Optional · Try one session without editing your shell</summary>

Run only the installer, then start the launcher directly. Replace `claude` with another supported command as needed.

```sh
npx skills add alexiseverage/dr-exitti-skill -g -a codex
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

## Uninstall

In the same type of shell you used for setup, disconnect Quill before removing the installed files.

```sh
source ~/.agents/skills/exitti/setup.sh --remove &&
  npx skills remove exitti -g -a codex
```

Open a fresh terminal to clear the loaded functions. Running sessions and local history stay intact. If you enabled Exitti in multiple shells, run the first line without `&&` in each one before removing the skill.

---

<p align="center">
  <a href="skills/exitti/SKILL.md">Skill instructions</a> &nbsp;·&nbsp;
  <a href="skills/exitti/scripts/dialogue.py">Dialogue</a> &nbsp;·&nbsp;
  <a href="CONTRIBUTING.md">Contributing</a> &nbsp;·&nbsp;
  <a href="SECURITY.md">Security</a> &nbsp;·&nbsp;
  <a href="LICENSE">MIT license</a>
</p>
