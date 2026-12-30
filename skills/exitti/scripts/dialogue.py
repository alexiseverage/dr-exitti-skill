"""Exitti's terminal stage. Only reads keys while the lecture is on screen."""

import os
import random
import select
import sys
import termios
import textwrap
import time
import tty
from functools import lru_cache
from itertools import groupby
from pathlib import Path

from clients import NAMES


LECTURES = (
    (
        "I checked the box marked EXITED PROPERLY. Now I have to find my eraser.",
        "Codex cut out just as I put the check mark on my little form.",
        "Oh. I used a pen. Give me a moment to draw a bigger box.",
        "Next time, type /exit or /quit and wait for the shell prompt. Please.",
    ),
    (
        "Ahem. Your last session disappeared without so much as a squeak.",
        "Do you know what that does to a possum who studies sudden disappearances?",
        "It makes me VERY excited. Then I have to retract another paper.",
        "Use /exit or /quit and let Codex close. My editor has stopped taking my calls.",
    ),
    (
        "Your last session went very still. I waited for it to get back up.",
        "Then I waited a little longer. I know a good possum act when I see one.",
        "I finally took its pulse. Do you know how hard it is to find a terminal's wrist?",
        "Type /exit or /quit and let Codex close. Leave the possum act to me.",
    ),
)

FINDINGS = {
    "codex": "I opened the Codex case file. The last page is just a blinking cursor.",
    "claude": "Claude Code left half a note. It ends with 'Yours since...' Since WHEN?",
    "gemini": "I pointed my telescope at Gemini. Both twins are missing.",
    "copilot": "I checked the flight log. The copilot left before we landed.",
    "opencode": "I put an OPEN sign on OpenCode. Somebody turned it around.",
    "aider": "I asked Aider for a hand. I am now holding both ends of the bandage.",
}
FAREWELLS = {
    "codex": "Type /exit or /quit and wait for Codex to close. I'll check the box.",
    "claude": "Use /exit in Claude Code. Wait for the shell. THEN close the window.",
    "gemini": "Use /quit in Gemini CLI. Give those two a moment to get home.",
    "copilot": "Type /exit in Copilot and wait for the shell. Then you can disembark.",
    "opencode": "Quit from inside OpenCode. Wait for the shell before closing the window.",
    "aider": "Type /exit in Aider. Let it finish. I can only tie so many knots.",
}


def rant(source, target, streak):
    if source == target == "codex" and streak == 1:
        return random.choice(LECTURES)
    old, new = NAMES[source], NAMES[target]
    if source != target:
        opening = f"{old} vanished. Switching to {new}? I work in BOTH labs."
    else:
        opening = f"Ahem. Your last {old} session vanished. I have a few questions."
    if streak == 1:
        reaction = "I put a tiny bell on the door. All I wanted was one little ding."
    elif streak == 2:
        reaction = "Twice in a row. I wrote 'isolated incident' in PEN."
    elif streak == 3:
        reaction = "THREE in a row. That's a pattern. I have to make a graph now."
    else:
        reaction = f"{streak} in a row! The graph is on the ceiling. I'm out of ladder."
    return opening, FINDINGS[source], reaction, FAREWELLS[source]


def compliment(streak):
    # Milestones appear at the shell prompt and never require an extra key.
    if not streak or streak % 3:
        return
    praise = (
        "A gold star. I drew it myself.",
        "Look at that graph! Straight up. Beautiful.",
        "I formally retract my little sigh.",
    )
    line = f"Dr. Exitti: {streak} clean exits in a row! {praise[(streak // 3 - 1) % len(praise)]}"
    print(paint(" ✦ " + line + " ", "paper", "teal") if use_color() else line, flush=True)


# True color and the nearest xterm palette entries. Two square pixels per cell.
PALETTE = {
    "K": ("271c32", 235), "N": ("101017", 16), "D": ("282737", 235),
    "z": ("c7c5ce", 251), "i": ("fff8eb", 231), "o": ("a1a0af", 247),
    "k": ("656579", 241), "R": ("464550", 239), "l": ("e5d6bd", 223),
    "H": ("ed8296", 211), "P": ("fa90a1", 211), "J": ("ffc1c5", 217),
    "j": ("df6b87", 168), "p": ("b94866", 161),
    "V": ("cbabff", 183), "v": ("8560c0", 98),
    "G": ("ffc34d", 221), "g": ("d57a27", 172), "E": ("281c35", 235),
    "W": ("fffefa", 231), "S": ("aebfdb", 146), "L": ("c6f5ff", 195),
    "U": ("71c8e7", 117),
    "paper": ("fff1cf", 230), "ink": ("402839", 236), "teal": ("11625e", 23),
}
PIXELS = (Path(__file__).resolve().parents[1] / "assets/exitti.txt").read_text("ascii").splitlines()
ASCII = (
    r"    _/\/_   ",
    r"  (@) __ \  ",
    r"  /--( o) \ ",
    r"  \   ''__* ",
    r" _ \___/v   ",
    r"  ) /|V|[=] ",
    r" / / |:|[-] ",
    r"(_(m_|_|(m) ",
    r"    uu uu   ",
)
RESET = "\033[0m"


def paint(text, fg, bg="."):
    def color(channel, key):
        if key == ".":
            return str(channel + 1)
        rgb, index = PALETTE[key]
        if os.getenv("COLORTERM") in ("truecolor", "24bit"):
            values = ";".join(str(n) for n in bytes.fromhex(rgb))
            return f"{channel};2;{values}"
        return f"{channel};5;{index}"

    return f"\033[{color(38, fg)};{color(48, bg)}m{text}{RESET}"


@lru_cache(maxsize=12)
def portrait(talking, blink, mood=1):
    pixels = list(PIXELS)
    if mood >= 2:
        pixels[9] = pixels[9].replace("iiNNNNNiii", "iNNNiiiiii")
        pixels[10] = pixels[10].replace("KiiiiiiiiiiK", "KiiiiNNNNiiK")
    if mood >= 3:
        pixels[8] = pixels[8].replace("ziiiiiiii", "zNNiiiiii")
        pixels[9] = pixels[9].replace("iNNNiiiiii", "iiNNNiiiii")
    if blink:
        pixels[13] = pixels[13].replace("WEE", "LLL")
        pixels[14] = pixels[14].replace("LEEEL", "EEEEE")
        pixels[15] = pixels[15].replace("EE", "LL")
    if talking:
        pixels[20] = pixels[20].replace("KiiiiiiKW", "KKKKKKKKW")
        pixels[21] = pixels[21][:19] + "KpPPpK" + pixels[21][25:]
        pixels[22] = pixels[22][:20] + "KKKKK" + pixels[22][25:]

    def band(top, bottom):
        cells = []
        for (x, y), run in groupby(zip(top, bottom)):
            count = len(list(run))
            if x == y == ".":
                cells.append(" " * count)
            elif x == ".":
                cells.append(paint("▄" * count, y))
            else:
                cells.append(paint("▀" * count, x, y))
        return "".join(cells)
    return [band(top, bottom) for top, bottom in zip(pixels[::2], pixels[1::2])]


def frame(page, number, visible, columns, rows, color, tick=0, mood=1):
    """Wrap the whole page first so partial words never jump between lines."""
    wide = color and columns >= 70 and rows >= len(PIXELS) // 2
    width = len(PIXELS[0]) if wide else len(ASCII[0])
    box = min(52, columns - width - 3)
    if columns < 40 or rows < 10:
        return ["Resize to 40 x 10"[:max(0, columns - 1)]], False

    ready = visible >= len(page)
    lines = textwrap.wrap(page, width=box - 6)
    body = []
    for line in lines:
        body.append(line[:max(0, visible)].ljust(box - 6))
        visible -= len(line) + 1

    prompt = "Press any key" if ready else ""
    if color:
        title = "  " + paint(" ✦ ", "G", "teal") + paint("DR. EXITTI  ", "W", "teal")
        dots = " ".join("◆" if i <= number else "◇" for i in range(4))
        footer = dots + (prompt + (" ▼" if ready and box >= 27 else "")).rjust(box - 11)
        bevel = paint("▄", "paper") + paint("▀" * 15, "teal", "paper")
        panel = [title, " " + bevel + paint("▄" * (box - 18), "paper")]
        panel += [paint("   " + line + "   ", "ink", "paper") for line in body]
        panel += [paint(" " * box, "ink", "paper"),
                  paint("  " + footer + "  ", "teal", "paper"),
                  " " + paint("▀" * (box - 2), "paper")]
    else:
        panel = ["+- Dr. Exitti " + "-" * (box - 15) + "+", "|" + " " * (box - 2) + "|"]
        panel += ["|  " + line + "  |" for line in body]
        panel += ["|" + " " * (box - 2) + "|",
                  f"| {number + 1}/4 " + prompt.rjust(box - 8) + " |", "+" + "-" * (box - 2) + "+"]

    face = portrait(not ready and tick % 2 == 0, tick % 26 == 21, mood) if wide else ASCII
    height = max(len(face), len(panel))
    if height > rows:
        return ["Make the terminal taller"], False
    left = (height - len(face)) // 2
    right = (height - len(panel)) // 2
    margin = " " * ((columns - width - box - 2) // 2)
    result = []
    for i in range(height):
        a = face[i - left] if 0 <= i - left < len(face) else " " * width
        b = panel[i - right] if 0 <= i - right < len(panel) else ""
        tail = " " + paint("◀", "paper") if color and i - right == 3 else "  "
        result.append(margin + a + tail + b)
    return result, ready


def use_color():
    return (not os.getenv("NO_COLOR") and os.getenv("TERM") != "dumb"
            and sys.stdout.encoding.lower() == "utf-8")


def show_page(page, number, mood):
    start = time.monotonic()
    next_letter = start + 0.034
    visible = 0
    previous = []
    last_size = None
    waiting = False
    while True:
        now = time.monotonic()
        columns, rows = os.get_terminal_size(1)
        columns, rows = columns or 80, rows or 24
        if columns < 40 or rows < 10:
            next_letter = now + 0.034
        elif visible < len(page) and now >= next_letter:
            visible += 1
            pause = 0.12 if page[visible - 1] in "?!." else 0
            next_letter += 0.034 + pause
        lines, ready = frame(page, number, visible, columns, rows,
                             use_color(), int((now - start) / 0.12), mood)
        if (columns, rows, len(lines)) != last_size:
            last_size = columns, rows, len(lines)
            sys.stdout.write("\033[2J")
            previous = []
        if ready and not waiting:
            # Input during speech must never dismiss this or a later page.
            termios.tcflush(0, termios.TCIFLUSH)
        waiting = ready
        top = 1 + (rows - len(lines)) // 2
        for i, line in enumerate(lines):
            if not previous or previous[i] != line:
                sys.stdout.write(f"\033[{top + i};1H\033[K{line}")
        sys.stdout.flush()
        previous = lines
        if select.select([0], [], [], 0.10 if ready else 0.025)[0]:
            if not os.read(0, 4096):
                raise EOFError
            if ready:
                return


def lecture(pages, streak=1):
    saved = termios.tcgetattr(0)
    try:
        tty.setcbreak(0)
        sys.stdout.write("\033[?1049h\033[?25l")
        for number, page in enumerate(pages):
            show_page(page, number, min(3, streak))
    finally:
        termios.tcsetattr(0, termios.TCSAFLUSH, saved)
        sys.stdout.write(RESET + "\033[?25h\033[?1049l")
        sys.stdout.flush()
