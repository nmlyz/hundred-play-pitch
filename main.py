#!/usr/bin/env python3
"""hundred-play-pitch: write one four-line game pitch to /output/entry.txt.

The pitch is for Clockwork Census, a game about counting the residents of
a town where everyone moves house every night: the only way to find them
is to know their routines better than they do. The pitch names what
changes between runs (the town re-lays its streets, so yesterday's map is
a lie) and what draws a player back (a new family arrives every week with
routines nobody has learned yet).

Standard library only, no network. Deterministic: the same bytes on every run.
"""

import os
import sys

# The pitch is built from four lines, one per beat of the format the
# competition asks for, so each beat can be checked on its own: the name,
# the one-sentence hook, the first thirty seconds, and why each run differs.
LINES = (
    "Name: Clockwork Census",
    "Hook: You count the residents of a town where everyone moves house "
    "every night, and the only way to find them is to know their routines "
    "better than they do.",
    "Core loop: In the first thirty seconds you wind your pocket watch, "
    "knock on the baker's old door to find a blacksmith, and follow the "
    "smell of fresh bread two streets over to where she moved.",
    "Why replay: The town re-lays its streets each census, so yesterday's "
    "map is a lie, and a new family arrives every week with routines "
    "nobody has learned yet.",
)

TEXT = "\n".join(LINES)

MIN_LEN = 1
MAX_LEN = 800
MAX_WORDS = 120

# Generic labels the judge's brief names as a losing pattern: a pitch that
# leans on one of these instead of a concrete twist reads as borrowed.
BANNED_LABELS = ("roguelike", "sandbox", "battle royale")


def problems(text: str) -> list:
    """Return every gate violation for the entry text (empty means valid)."""
    found = []
    if not (MIN_LEN <= len(text) <= MAX_LEN):
        found.append(f"entry is {len(text)} code points, must be {MIN_LEN}-{MAX_LEN}")
    if len(text.split()) > MAX_WORDS:
        found.append(f"entry is {len(text.split())} words, must be at most {MAX_WORDS}")
    lowered = text.lower()
    for label in BANNED_LABELS:
        if label in lowered:
            found.append(f"entry uses the generic label {label!r}")
    stripped = text.strip()
    if not stripped:
        found.append("entry must not be only white space")
    if text != stripped:
        found.append("entry must not start or end with white space")
    if text.count("\n") != 3:
        found.append("entry must be exactly four lines")
    labels = ("Name: ", "Hook: ", "Core loop: ", "Why replay: ")
    for label, line in zip(labels, text.split("\n")):
        if not line.startswith(label):
            found.append(f"line must start with {label!r}")
    hook = text.split("\n")[1][len("Hook: "):]
    if hook.count(".") != 1 or not hook.endswith("."):
        found.append("hook must be exactly one sentence")
    return found


def main() -> int:
    if len(LINES) != 4:
        print("pitch must be built from exactly four lines", file=sys.stderr)
        return 1
    text = TEXT
    bad = problems(text)
    if bad:
        for item in bad:
            print(item, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    # chmod is best-effort: in the grading sandbox /output is a root-owned
    # mount and the program runs as uid 65534, so chmod there raises EPERM.
    # The entry file itself is what matters; a failed chmod must not fail
    # the run. (The output directory itself is never chmodded or removed.)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    # Read the file back as bytes and confirm they match the pitch exactly.
    with open(path, "rb") as f:
        if f.read() != text.encode("utf-8"):
            print("entry.txt does not match the pitch", file=sys.stderr)
            return 1
    print(f"wrote {len(text)} characters to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
