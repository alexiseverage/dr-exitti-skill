"""Shared streaks and anonymous session markers. No prompts or workspace paths."""

import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path

from clients import NAMES


def state_dir():
    root = os.getenv("XDG_STATE_HOME")
    base = Path(root) if root and os.path.isabs(root) else Path.home() / ".local/state"
    return base / "exitti"


def owner(marker):
    # The original Codex-only launcher used unprefixed filenames.
    prefix = marker.name.split(".", 1)[0]
    return prefix if prefix in NAMES else "codex"


@contextmanager
def session(directory, cli):
    # Publish only after locking. A dead launcher leaves an unlocked file.
    with tempfile.NamedTemporaryFile(dir=directory, prefix=cli + ".", delete=False) as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        marker = Path(handle.name + ".session")
        os.rename(handle.name, marker)
        yield marker


def inspect_sessions(directory):
    stale = {}
    active = 0
    for path in directory.glob("*.session"):
        try:
            with path.open("rb") as handle:
                fcntl.flock(handle, fcntl.LOCK_SH | fcntl.LOCK_NB)
                stale[path] = path.stat().st_mtime_ns
        except FileNotFoundError:
            continue
        except BlockingIOError:
            active += 1
    return active, sorted(stale, key=stale.get)


def read_history(path):
    fresh = {"clean": 0, "clean_streak": 0, "bad_streak": 0, "offenses": {}, "seen": {}}
    try:
        data = json.loads(path.read_text("utf-8"))
        for key in ("clean", "clean_streak", "bad_streak"):
            if type(data[key]) is int and data[key] >= 0:
                fresh[key] = data[key]
        for key in ("offenses", "seen"):
            fresh[key] = {k: n for k, n in data[key].items() if type(n) is int and n > 0}
    except (FileNotFoundError, ValueError, KeyError, AttributeError, TypeError):
        pass
    return fresh


def save_history(path, history):
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as handle:
        json.dump(history, handle)
    os.replace(handle.name, path)


def update(directory, *, clean=None, acknowledged=(), readonly=False):
    """Count each abandoned terminal once, even if the lecture is interrupted.

    This lock is never held while waiting for a key or running a CLI. Live
    terminals can finish and get credit while another tab listens to Quill.
    """
    path = directory / "history.json"
    guard = directory / "history.lock"
    if readonly and not guard.exists():
        return snapshot(directory, read_history(path))
    with guard.open("rb" if readonly else "a") as handle:
        fcntl.flock(handle, fcntl.LOCK_SH if readonly else fcntl.LOCK_EX)
        history = read_history(path)
        for marker in acknowledged:
            marker.unlink(missing_ok=True)
        active, pending, history = snapshot(directory, history)
        if clean is not None:
            clean.unlink()
            history["clean"] += 1
            history["clean_streak"] += 1
            history["bad_streak"] = 0
        if not readonly:
            save_history(path, history)
        return active, pending, history


def snapshot(directory, history):
    active, pending = inspect_sessions(directory)
    # Store the severity at the time each incident was first discovered. A
    # clean exit in another tab must not erase an outstanding lecture.
    seen = history["seen"]
    counts = history["offenses"]
    for marker in pending:
        if marker.name not in seen:
            cli = owner(marker)
            counts[cli] = counts.get(cli, 0) + 1
            history["clean_streak"] = 0
            history["bad_streak"] += 1
            seen[marker.name] = history["bad_streak"]
    history["seen"] = {p.name: seen[p.name] for p in pending}
    return active, pending, history
