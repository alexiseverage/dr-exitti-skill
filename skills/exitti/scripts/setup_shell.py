"""Install or remove one marked startup block for the shell running setup.sh."""

from contextlib import ExitStack
import fcntl
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

START = b"# BEGIN Exitti"
END = b"# END Exitti"
LAUNCHER = Path(__file__).resolve().with_name("exitti.py")


def startup_file(shell, directory):
    if not directory.is_absolute():
        raise ValueError("Expected an absolute shell configuration directory.")
    if shell == "zsh":
        return directory / ".zshrc"
    if shell == "bash":
        return directory / ".bashrc"
    if shell == "login":
        for name in (".bash_profile", ".bash_login", ".profile"):
            path = directory / name
            if path.is_file() and os.access(path, os.R_OK):
                return path
        return directory / ".bash_profile"
    raise ValueError("Use setup.sh from Bash or Zsh.")


def shell_block(path, names):
    # Validate names and reuse exactly the same wrappers as the manual setup.
    block = subprocess.check_output([sys.executable, "-I", LAUNCHER, "shell", *names])
    if path.name != ".profile":
        return block
    # Keep a shared login profile parseable by /bin/sh. Bash alone loads the
    # wrappers. The --load route never edits any files.
    clients = b"".join(b" " + name.encode("ascii") for name in names)
    return b"\n".join([
        START,
        b'if [ -n "${BASH_VERSION:-}" ] && [ -r "$HOME/.agents/skills/exitti/setup.sh" ]; then',
        b'    . "$HOME/.agents/skills/exitti/setup.sh" --load' + clients,
        b"fi", END, b"",
    ])


def revised(original, block):
    lines = original.splitlines(keepends=True)
    markers = [(i, line.strip()) for i, line in enumerate(lines) if line.strip() in (START, END)]
    if not markers:
        if not block:
            return original
        separator = b"\n" if original and not original.endswith(b"\n") else b""
        return original + separator + block
    if [marker for _, marker in markers] != [START, END]:
        raise ValueError("Incomplete or duplicate Exitti markers. Left the file unchanged.")
    first, last = markers[0][0], markers[1][0]
    return b"".join(lines[:first]) + block + b"".join(lines[last + 1:])


def update(path, block):
    # Resolve a dotfiles symlink without replacing it or creating a missing target.
    target = path.resolve(strict=path.is_symlink())
    if not target.exists() and not block:
        return False
    with ExitStack() as stack:
        directory = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
        stack.callback(os.close, directory)
        fcntl.flock(directory, fcntl.LOCK_EX)
        exists = target.exists()
        mode = 0o600
        if exists:
            info = target.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
                raise ValueError(f"Expected a regular, user-owned startup file with one link at {path}.")
            mode = stat.S_IMODE(info.st_mode)
        original = target.read_bytes() if exists else b""
        changed = revised(original, block)
        if changed == original:
            return False
        with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".exitti-", delete=False) as tmp:
            temp_path = Path(tmp.name)
            try:
                tmp.write(changed)
                tmp.flush()
                os.fchmod(tmp.fileno(), mode)
                os.fsync(tmp.fileno())
                if target.exists() != exists or (exists and target.read_bytes() != original):
                    raise ValueError(f"{path} changed during setup. Try again.")
                os.replace(temp_path, target)
            finally:
                temp_path.unlink(missing_ok=True)
    return True


def main(args):
    shell, folder, *names = args
    path = startup_file(shell, Path(folder))
    remove = names == ["--remove"]
    block = b"" if remove else shell_block(path, names)
    changed = update(path, block)
    print(f"Exitti {'updated' if changed else 'left unchanged'}: {path}")
    if remove:
        print("Open a new terminal for removal to take effect. Session history is unchanged.")
    else:
        print("Existing functions and aliases take priority. New terminals use the saved selection.")
        print("To disconnect, source ~/.agents/skills/exitti/setup.sh --remove")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
    except (OSError, ValueError, RuntimeError) as exc:
        sys.exit(f"Exitti setup failed: {exc}")
