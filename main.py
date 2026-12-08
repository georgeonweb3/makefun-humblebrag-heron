"""Honest LinkedIn Humblebrag Translation — make.fun entry (rapid-heron).

The program writes one brutally honest one-sentence translation of the
cringe LinkedIn "I'm humbled to announce..." post. The winning line
keeps the poster's first-person voice and the exact "humbled to
announce" anchor, then confesses the truth this lane names: the
humility is a performance — rehearsed for a week, then monitored
through the like count like a stock price. The target stays the
corporate tone of the format, never a real person.

The line won a 10-candidate tournament scored per judging criterion
in order (translation fidelity, truth named, funny/sharp, brevity,
pictured specificity), a criterion-order pairwise final against a
team-learning-from-the-post rival, and an extra-mile pass that kept
the active first-person confession and the single stock-price image.

Gates enforced before anything is written:
- non-empty, and not only whitespace
- exactly one visible line: no newline/carriage return, no Unicode
  line or paragraph separators (U+2028, U+2029), no zero-width or
  format characters, and no C0/C1 control characters (including DEL
  and NEL U+0085) that some tools split on
- exactly one sentence: a single terminal punctuation mark, at the
  end, with no other sentence-ending punctuation inside the line
- translation anchor: the line contains "humbled to announce", so it
  reads as a translation of that post and not a generic brag joke
- at most 240 characters, and encodable as UTF-8

Writes the line plus a trailing newline to entry.txt inside
$MAKEFUN_OUTPUT_DIR (or /output when unset), creating the directory.
Deterministic: no network, no randomness, no clock.
"""

import os
import sys

LINE = (
    "I'm humbled to announce I rehearsed this humility for a week "
    "and will now watch the likes like a stock price."
)

MAX_CHARS = 240
ANCHOR = "humbled to announce"
TERMINALS = ".!?"

FORBIDDEN_CHARS = {
    "\u2028": "Unicode line separator U+2028",
    "\u2029": "Unicode paragraph separator U+2029",
    "\u200b": "zero-width space U+200B",
    "\u200c": "zero-width non-joiner U+200C",
    "\u200d": "zero-width joiner U+200D",
    "\u2060": "word joiner U+2060 (zero-width)",
    "\u180e": "Mongolian vowel separator U+180E (zero-width)",
    "\ufeff": "zero-width no-break space / BOM U+FEFF",
}


def _is_control(ch):
    """True for C0/C1 control characters and DEL, tab excepted."""
    if ch == "\t":
        return False
    return ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F


def check_line(line):
    """Return None when the line passes every gate, else the reason."""
    if not line:
        return "line is empty"
    if not line.strip():
        return "line is only whitespace"
    if "\n" in line or "\r" in line:
        return "line contains a newline or carriage return"
    for ch in line:
        if ch in FORBIDDEN_CHARS:
            return f"line contains {FORBIDDEN_CHARS[ch]}"
        if _is_control(ch):
            return f"line contains control character U+{ord(ch):04X}"
    if len(line) > MAX_CHARS:
        return f"line is {len(line)} chars, over the {MAX_CHARS}-char gate"
    if line != line.strip() or "  " in line:
        return "line has leading, trailing, or doubled whitespace"
    if ANCHOR not in line.lower():
        return f"line is missing the translation anchor {ANCHOR!r}"
    endings = [ch for ch in line if ch in TERMINALS]
    if len(endings) != 1 or line[-1] not in TERMINALS:
        return "line is not exactly one sentence ending in . ! or ?"
    try:
        line.encode("utf-8")
    except UnicodeEncodeError as exc:
        return f"line is not encodable as UTF-8: {exc}"
    return None


def main():
    reason = check_line(LINE)
    if reason is not None:
        print(f"gate failure: {reason}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(LINE + "\n")
    print(f"wrote {path} ({len(LINE)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
