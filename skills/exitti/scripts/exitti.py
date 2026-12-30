#!/usr/bin/env python3
"""Launch a supported AI CLI under Exitti, or preview a lecture offline."""

import argparse
import fcntl
import os
import shlex
import shutil
import signal
import subprocess
import sys
import termios
from pathlib import Path

# Allow python3 -I and keep a copied skill directory read-only.
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from clients import NAMES, conversation
from dialogue import LECTURES, compliment, frame, lecture, rant, use_color
from memory import owner, session, state_dir, update


HELP = """Usage: python3 -I exitti.py COMMAND
  run [--cli NAME] [ARGS...]  Launch a CLI (default codex)
  preview [--still] [--from NAME] [--to NAME] [--streak N]
                              Preview a lecture without changing history
  shell [NAME...]             Print Bash/Zsh functions (default all installed)
  status                      Show pending sessions, CLI counts and streaks
Supported names: """ + ", ".join(NAMES)


def supervise(command, marker):
    saved = termios.tcgetattr(0)
    try:
        child = subprocess.Popen(command)
    except OSError:
        marker.unlink()
        raise

    interrupted = False

    def forward(signum, _frame):
        nonlocal interrupted
        interrupted = True
        child.send_signal(signum)

    for sig in (signal.SIGHUP, signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, forward)

    # Distinguish a configuration/argument error before the TUI from an
    # error inside it. Sample terminal flags only, never the user's input.
    entered_tui = False
    try:
        while child.poll() is None:
            if not termios.tcgetattr(0)[3] & termios.ICANON:
                entered_tui = True
                break
            try:
                child.wait(timeout=0.1)
            except subprocess.TimeoutExpired:
                pass
    except termios.error:
        interrupted = True
    code = child.wait()
    if not interrupted and code == 0:
        _, _, history = update(marker.parent, clean=marker)
        compliment(history["clean_streak"])
    elif not interrupted and not entered_tui and 0 < code < 128:
        marker.unlink()
    else:
        marker.touch()
        if os.isatty(0):
            # A killed TUI may have left the shell in raw mode.
            termios.tcsetattr(0, termios.TCSANOW, saved)
            sys.stdout.write("\033[?2004l\033[?1049l\033[0m\033[?25h")
            sys.stdout.flush()
    return 128 - code if code < 0 else code


def run(cli, args):
    executable = shutil.which(cli)
    if executable is None:
        print(f"Exitti could not find {cli} on PATH.", file=sys.stderr)
        return 127
    command = [executable, *args]
    if not (os.isatty(0) and os.isatty(1) and conversation(cli, args)):
        os.execv(executable, command)

    directory = state_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Serialize the check, not the CLI sessions. Opening another tab
    # during a lecture must not get around the final acknowledgement.
    with (directory / "launch.lock").open("a") as guard:
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Waiting for Dr. Exitti in another terminal...", flush=True)
            fcntl.flock(guard, fcntl.LOCK_EX)
        _, pending, history = update(directory)
        if pending:
            last = pending[-1]
            streak = history["seen"][last.name]
            lecture(rant(owner(last), cli, streak), streak)
            update(directory, acknowledged=pending)

    with session(directory, cli) as marker:
        return supervise(command, marker)


def shell(names):
    script = shlex.quote(str(Path(__file__).resolve()))
    print("# BEGIN Exitti")
    for cli in names:
        print(f"""if command -v {cli} >/dev/null 2>&1 && ! alias {cli} >/dev/null 2>&1 && ! typeset -f {cli} >/dev/null 2>&1; then
    function {cli} {{
        if [ -r {script} ] && command -v python3 >/dev/null 2>&1; then
            command python3 -I {script} run --cli {cli} "$@"
        else
            command {cli} "$@"
        fi
    }}
fi""")
    print("# END Exitti")


def status():
    active, pending, history = update(state_dir(), readonly=True)
    print(f"{active} active, {len(pending)} unfinished")
    if pending:
        print("Pending from " + ", ".join(NAMES[owner(p)] for p in pending))
    print(f"Clean streak {history['clean_streak']} | Interruption streak {history['bad_streak']}")
    print(f"Clean exits {history['clean']} | Interruptions {sum(history['offenses'].values())}")
    for cli, name in NAMES.items():
        if cli in history["offenses"]:
            print(f"  {name} {history['offenses'][cli]}")


def preview(args):
    parser = argparse.ArgumentParser(prog="exitti.py preview")
    parser.add_argument("--still", action="store_true")
    parser.add_argument("--from", dest="source", choices=NAMES, default="codex")
    parser.add_argument("--to", choices=NAMES)
    parser.add_argument("--streak", type=int, default=1)
    opt = parser.parse_args(args)
    if not 1 <= opt.streak <= 999999:
        parser.error("choose a streak between 1 and 999999")
    target = opt.to or opt.source
    pages = (LECTURES[0] if opt.source == target == "codex" and opt.streak == 1
             else rant(opt.source, target, opt.streak))
    if opt.still:
        width = shutil.get_terminal_size().columns if os.isatty(1) else 80
        lines, _ = frame(pages[0], 0, 999, width, 24, os.isatty(1) and use_color(),
                         mood=min(opt.streak, 3))
        print("\n".join(lines))
    elif os.isatty(0) and os.isatty(1):
        lecture(pages, opt.streak)
    else:
        print("Exitti needs a terminal. Try preview --still.", file=sys.stderr)
        return 2
    return 0


def main(args):
    if args in ([], ["-h"], ["--help"]):
        print(HELP)
    elif args[0] == "shell" and all(cli in NAMES for cli in args[1:]):
        shell(dict.fromkeys(args[1:]) or NAMES)
    elif args == ["status"]:
        status()
    elif args[0] == "preview":
        return preview(args[1:])
    elif args[0] == "run":
        if args[1:2] == ["--cli"]:
            if len(args) < 3 or args[2] not in NAMES:
                print(HELP, file=sys.stderr)
                return 2
            return run(args[2], args[3:])
        return run("codex", args[1:])
    else:
        print(HELP, end="", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    def terminate(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGHUP, terminate)
    signal.signal(signal.SIGTERM, terminate)
    try:
        sys.exit(main(sys.argv[1:]))
    except (KeyboardInterrupt, EOFError):
        sys.exit(130)
    except (OSError, termios.error) as exc:
        print(f"Exitti: {exc}", file=sys.stderr)
        sys.exit(1)
