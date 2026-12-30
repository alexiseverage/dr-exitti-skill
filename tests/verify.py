"""Exercise the installed copy in private PTYs with six stand-in CLIs."""

import fcntl
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import textwrap
import time
from contextlib import contextmanager
from pathlib import Path

SCRIPT = Path(sys.argv[1])
COMMAND = [sys.executable, "-I", str(SCRIPT)]
STUB = """#!/bin/sh
printf 'STARTED: <%s>\\n' "$@"
case "$TEST_CASE" in
    killed) kill -KILL $$ ;;
    invalid) exit 2 ;;
    error) stty raw -echo; sleep 0.4; exit 1 ;;
    wait) read -r reply ;;
esac
exit 0
"""


class Screen:
    def __init__(self, process, master):
        self.process = process
        self.master = master
        self.buffer = b""

    def expect(self, token, timeout=6):
        deadline = time.monotonic() + timeout
        while token not in self.buffer:
            assert time.monotonic() < deadline, (token, self.buffer[-500:])
            if select.select([self.master], [], [], 0.1)[0]:
                self.buffer += os.read(self.master, 65536)
            else:
                assert self.process.poll() is None, self.buffer[-500:]
        output, _, self.buffer = self.buffer.partition(token)
        return output

    def send(self, keys):
        os.write(self.master, keys)


@contextmanager
def terminal(*args, cli=None, case="normal", color=False, code=0):
    master, slave = pty.openpty()
    original = termios.tcgetattr(slave)
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 80, 0, 0))
    env = dict(ENV, TEST_CASE=case, NO_COLOR="" if color else "1")
    selector = ["--cli", cli] if cli else []
    child = subprocess.Popen([*COMMAND, "run", *selector, *args], env=env, cwd=home,
                             stdin=slave, stdout=slave, stderr=slave)
    try:
        yield Screen(child, master)
        assert child.wait(timeout=4) == code
        # Darwin may set PENDIN when switching back to canonical input.
        restored = termios.tcgetattr(slave)
        restored[3] &= ~getattr(termios, "PENDIN", 0)
        assert restored == original
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()
        os.close(master)
        os.close(slave)


def capture(*args):
    return subprocess.check_output([*COMMAND, *args], env=ENV, cwd=home, text=True)


def verify():
    assert "Dr. Exitti" in capture("preview", "--still")
    assert "Gemini CLI" in capture("preview", "--from", "gemini", "--to", "aider", "--still")
    assert "0 active, 0 unfinished" in capture("status")
    assert not (home / "state").exists()
    with terminal(case="invalid", code=2):
        pass
    with terminal(case="wait") as live:
        live.expect(b"STARTED")
        assert "1 active, 0 unfinished" in capture("status")
        with terminal("resume", "--last") as second:
            second.expect(b"STARTED")
        with terminal(cli="claude", case="killed", code=137):
            pass
        assert "1 active, 1 unfinished" in capture("status")
        live.send(b"/exit\n")
    assert "0 active, 1 unfinished" in capture("status")
    assert "Pending from Claude Code" in capture("status")
    assert "Clean streak 1" in capture("status")

    for args in (("--version",), ("-c", "model=x", "exec", "test"), ("resume", "--help"),
                 ("review",), ("login", "status")):
        with terminal(*args) as utility:
            utility.expect(b"STARTED")
    assert "STARTED" in capture("run", "piped prompt")
    function = capture("shell")
    wrappers = re.compile(r"function (\w+) \{")
    assert set(wrappers.findall(function)) == {
        "codex", "claude", "gemini", "copilot", "opencode", "aider"
    }
    selected = capture("shell", "claude", "codex")
    assert set(wrappers.findall(selected)) == {"claude", "codex"}
    for shell in (["bash", "--noprofile", "--norc"], ["zsh", "-df"]):
        if shell[0] == "zsh" and not Path("/bin/zsh").exists():
            continue
        script = ('alias aider="echo old"\nfunction claude { echo existing; }\n' + function +
                  '\nclaude\ntypeset -f copilot\nalias aider\ncodex exec "two words"')
        out = subprocess.check_output([*shell, "-c", script], env=ENV, text=True)
        assert "<two words>" in out and "existing" in out and "echo old" in out
        assert "--cli copilot" in out
    for cli, args in (("claude", ["--print", "test"]), ("gemini", ["-p", "hey"]),
                      ("opencode", ["run", "go"]), ("copilot", ["--acp"]),
                      ("aider", ["--message=review"])):
        with terminal(*args, cli=cli) as utility:
            utility.expect(b"STARTED")
    assert "0 active, 1 unfinished" in capture("status")
    assert "Interruptions 1" in capture("status")

    with terminal(color=True, code=130) as aborted:
        raw = aborted.expect(b"DR. EXITTI")
        assert "▀".encode() in raw and b"STARTED" not in raw
        aborted.expect("◆".encode())
        with terminal(cli="gemini", code=130) as concurrent:
            concurrent.expect(b"Waiting for Dr. Exitti")
            assert "0 active, 1 unfinished" in capture("status")
            concurrent.process.send_signal(signal.SIGINT)
        aborted.process.send_signal(signal.SIGINT)
        aborted.expect(b"\033[?1049l")
    assert "0 active, 1 unfinished" in capture("status")
    assert "Interruptions 1" in capture("status")

    with terminal("fork", "--last") as next_session:
        for page in range(1, 5):
            before = next_session.expect(f"{page}/4".encode())
            assert b"STARTED" not in before
            next_session.send(b"q\x1b  \n" * 4)
            # A busy runner can take several seconds to render a page one glyph at a time.
            speech = next_session.expect(b"Press any key", timeout=18)
            assert b"STARTED" not in speech and speech.count(b"\033[K") > 10
            if page == 1:
                assert b"Claude Code vanished." in speech and b"Codex?" in speech
            if page == 4:
                assert b"/exit in Claude Code" in speech
            time.sleep(0.12)
            assert not select.select([next_session.master], [], [], 0)[0]
            assert next_session.process.poll() is None
            next_session.send(b"y")
        next_session.expect(b"STARTED")
    assert "0 active, 0 unfinished" in capture("status")
    assert "Clean streak 2" in capture("status")
    with terminal("--continue", cli="copilot") as third:
        third.expect(b"3 clean exits in a row!")
    assert "Clean streak 3" in capture("status")
    with terminal(case="error", code=1):
        pass
    assert "0 active, 1 unfinished" in capture("status")
    assert "Clean streak 0 | Interruption streak 1" in capture("status")
    assert all(path.read_bytes() == b"" for path in (home / "state/exitti").glob("*.session"))
    assert "piped prompt" not in (home / "state/exitti/history.json").read_text()


def check_memory():
    import memory
    directory = home / "history"
    directory.mkdir()
    # Old installs left anonymous Codex markers. Replays must not count twice.
    old = directory / "tmpabc.session"
    old.touch()
    _, pending, history = memory.update(directory)
    assert pending == [old] and history["offenses"] == {"codex": 1}
    assert memory.update(directory)[2] == history
    memory.update(directory, acknowledged=pending)
    for n, cli in enumerate(("claude", "gemini", "copilot", "opencode", "aider"), 2):
        with memory.session(directory, cli) as live:
            assert memory.update(directory, readonly=True)[:2] == (1, [])
        _, pending, history = memory.update(directory)
        assert pending == [live] and history["seen"][live.name] == n
        assert history["bad_streak"] == n
        memory.update(directory, acknowledged=pending)
    assert sum(history["offenses"].values()) == 6
    with memory.session(directory, "codex") as clean:
        history = memory.update(directory, clean=clean)[2]
        assert history["bad_streak"] == 0 and history["clean_streak"] == 1
    assert not list(directory.glob("*.session"))


def check_modes():
    from clients import NAMES, conversation
    for cli in NAMES:
        assert conversation(cli, [])
        assert not conversation(cli, ["--help"])
        assert not conversation(cli, ["--version"])
    for cli, args in (
        ("codex", ["-p", "review", "resume", "--last"]),
        ("claude", ["-r", "discussion"]), ("gemini", ["-i", "extensions"]),
        ("copilot", ["--interactive", "version"]), ("opencode", ["./run"]),
        ("aider", ["--model", "example", "run"]),
    ):
        assert conversation(cli, args)
    for cli, args in (
        ("codex", ["-p", "default", "exec", "hello"]),
        ("claude", ["--model", "sample", "mcp", "list"]), ("claude", ["-phello"]),
        ("gemini", ["--list-sessions"]), ("copilot", ["--prompt=hello"]),
        ("opencode", ["--log-level", "INFO", "serve"]), ("aider", ["--msg", "hello"]),
    ):
        assert not conversation(cli, args)


def check_layout():
    sys.path.insert(0, str(SCRIPT.parent))
    sys.dont_write_bytecode = True
    import dialogue
    def plain(line):
        return re.sub(r"\033\[[0-9;]+m", "", line)

    assert len({len(line) for line in dialogue.ASCII}) == 1
    assert len({len(line) for line in dialogue.PIXELS}) == 1
    poses = [dialogue.portrait(talking, blink)
             for talking in (False, True) for blink in (False, True)]
    assert len({tuple(pose) for pose in poses}) == 4
    assert len({tuple(dialogue.portrait(False, False, n)) for n in (1, 2, 3)}) == 3
    for pose in poses:
        assert len(pose) * 2 == len(dialogue.PIXELS)
        assert all(len(plain(line)) == len(dialogue.PIXELS[0]) for line in pose)
    variations = set(dialogue.LECTURES)
    for source in dialogue.NAMES:
        for target in dialogue.NAMES:
            for streak in (1, 2, 3, 4):
                pages = dialogue.rant(source, target, streak)
                if source != target:
                    assert all(dialogue.NAMES[key] in pages[0] for key in (source, target))
                if streak == 2:
                    assert "Twice" in pages[2]
                if streak == 3:
                    assert "THREE" in pages[2]
                variations.add(pages)
    for pages in variations:
        assert len(pages) == 4
        for number, page in enumerate(pages):
            for w, h in [(40, 10), (60, 15), (70, 18), (70, 20), (80, 24), (120, 32)]:
                for color in (False, True):
                    screen, ready = dialogue.frame(page, number, len(page), w, h, color)
                    lines = [plain(line) for line in screen]
                    assert ready and len(lines) <= h and max(map(len, lines)) < w
                    assert "Press any key" in "\n".join(lines)
                    if (w, h) == (40, 10):
                        for part in textwrap.wrap(page, width=19):
                            assert any(part in line for line in lines)
    small, ready = dialogue.frame("hello", 0, 5, 30, 7, True)
    assert not ready and "Resize" in small[0]


with tempfile.TemporaryDirectory(prefix="exitti test ") as work:
    home = Path(work)
    ENV = dict(HOME=work, XDG_STATE_HOME=str(home / "state"), PATH=work + ":/usr/bin:/bin",
               TERM="xterm-256color", LANG="en_US.UTF-8")
    for name in ("codex", "claude", "gemini", "copilot", "opencode", "aider"):
        cli = home / name
        cli.write_text(STUB)
        cli.chmod(0o700)
    check_layout()
    check_memory()
    check_modes()
    verify()
