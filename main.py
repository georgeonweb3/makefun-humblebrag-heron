#!/usr/bin/env python3
"""Honest LinkedIn Humblebrag Translation -- the post, translated.

This program writes one sentence that keeps the familiar humbled-to-
announce opening and then says what the post is really doing: the
humility was rehearsed and the like count will be watched like a
market price. The sentence is gate-checked before it is written to
entry.txt. Standard library only; no network, clock, or randomness.

Why this line: it keeps the poster's own first-person voice and the
exact anchor phrase, so it reads as a translation rather than a
generic brag joke. The confession names the staged performance, and
watching likes like a stock price gives the truth one picture a
reader can repeat.
"""

import os
import sys

LINE = "I'm humbled to announce I rehearsed this humility for a week and will now watch the likes like a stock price."
MAX_CHARS = 240
ANCHOR = "humbled to announce"
ENDINGS = ".!?"
HIDDEN = {"\u2028", "\u2029", "\u200b", "\u200c", "\u200d", "\u2060", "\u180e", "\ufeff"}


def check_line(line):
    """Return None when the line passes, else the failure reason."""
    if not line.strip():
        return "line must not be empty or whitespace only"
    if "\n" in line or "\r" in line:
        return "line must be a single visible line"
    for char in line:
        code = ord(char)
        if char in HIDDEN:
            return f"line contains invisible character U+{code:04X}"
        if char != "\t" and (code < 0x20 or 0x7F <= code <= 0x9F):
            return f"line contains control character U+{code:04X}"
    if len(line) > MAX_CHARS:
        return f"line is {len(line)} chars; gate allows {MAX_CHARS}"
    if line != line.strip() or "  " in line:
        return "line must not have leading, trailing, or doubled whitespace"
    if ANCHOR not in line.lower():
        return f"line is missing the anchor {ANCHOR!r}"
    found = [char for char in line if char in ENDINGS]
    if len(found) != 1 or line[-1] not in ENDINGS:
        return "line must be exactly one sentence ending in . ! or ?"
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as err:
        return f"line is not valid UTF-8 text: {err}"
    return None


def main():
    reason = check_line(LINE)
    if reason is not None:
        print(f"gate failure: {reason}", file=sys.stderr)
        return 1
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(LINE + "\n")
    print(f"wrote {path} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
