"""Source the installed setup in disposable Bash and Zsh homes."""

import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

SKILL = Path(sys.argv[1])
SETUP = 'source "$HOME/.agents/skills/exitti/setup.sh"'
BASH = ["bash", "--noprofile", "--norc"]
CLIENTS = ("codex", "claude", "gemini", "copilot", "opencode", "aider")


def check(shell, rc_name, login=False):
    with tempfile.TemporaryDirectory(prefix="exitti shell 'test ") as tmp:
        home = Path(tmp)
        env = dict(HOME=tmp, LANG="en_US.UTF-8", PATH=tmp + ":" + os.environ["PATH"])
        shutil.copytree(SKILL, home / ".agents/skills/exitti")
        for name in CLIENTS:
            client = home / name
            client.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            client.chmod(0o700)

        if shell[0] == "zsh":
            config = home / "custom zsh"
            config.mkdir()
            env["ZDOTDIR"] = str(config)
        else:
            config = home
        startup = config / rc_name
        target = home / "tracked dotfile"
        original = b"# before\nexport QUIET=1\n"
        target.write_bytes(original)
        target.chmod(0o640)
        startup.symlink_to(target)

        def run(code, ok=True):
            result = subprocess.run([*shell, "-c", code], cwd=home, env=env, text=True,
                                    capture_output=True, timeout=12)
            assert (result.returncode == 0) == ok, (code, result.stdout, result.stderr)
            return result.stdout

        # Both the invoking shell and subsequent shells should see the wrappers.
        all_wrapped = " && ".join(f"typeset -f {name} >/dev/null" for name in CLIENTS)
        run(SETUP + " && " + all_wrapped)
        assert startup.is_symlink() and stat.S_IMODE(target.stat().st_mode) == 0o640
        first = target.read_bytes()
        assert first.startswith(original) and first.count(b"# BEGIN Exitti") == 1
        target.write_bytes(first + b"# after\n")
        run(SETUP)
        assert target.read_bytes() == first + b"# after\n"
        load = 'source "' + str(startup) + '" && '
        run(load + all_wrapped)
        assert run(load + 'codex exec "two words"').splitlines() == ["exec", "two words"]
        if rc_name == ".profile":
            subprocess.run(["/bin/sh", "-n", startup], check=True)
        run(SETUP + " bogus", ok=False)
        assert target.read_bytes() == first + b"# after\n"
        run(SETUP + " claude codex")
        run(load + "typeset -f claude && typeset -f codex && ! typeset -f aider")
        run(SETUP + " --remove")
        run(SETUP + " --remove")
        assert target.read_bytes() == original + b"# after\n"

        for malformed in (b"# BEGIN Exitti\n", first + first):
            target.write_bytes(malformed)
            run(SETUP, ok=False)
            assert target.read_bytes() == malformed
        assert not (home / ".local/state/exitti").exists()

        startup.unlink()
        run(SETUP + " && " + all_wrapped)
        expected = config / (".bash_profile" if login else rc_name)
        assert expected.is_file() and stat.S_IMODE(expected.stat().st_mode) == 0o600


check(BASH, ".bashrc")
check(BASH + ["-l"], ".profile", login=True)
if shutil.which("zsh"):
    check(["zsh", "-df"], ".zshrc")
