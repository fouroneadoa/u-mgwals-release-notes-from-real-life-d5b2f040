"""Release Notes From Real Life — one brutally honest changelog line.

Writes a single release-note line (at most 160 characters, one line,
no trailing newline) to entry.txt in the grader output directory.

Output directory resolution (in order):
  1. MAKEFUN_OUTPUT_DIR (the directory the grader sets and mounts)
  2. OUT_DIR (fallback)
  3. /output (last resort)

The program validates the line before writing, re-reads the file after
writing, re-validates the exact bytes on disk, and prints the sha256 so
a run can be checked byte-for-byte against any other run.
"""

import hashlib
import os
import sys

# The entry: one line, 97 characters, flat release-note tone.
# Three beats: the limit was raised (5 -> 9 alarms), the user is still
# late, and the root cause is named last, with no explanation.
LINE = "v9.1.0 - Snooze limit raised from 5 to 9 alarms. User still late. Root cause confirmed: the user."

MAX_CHARS = 160


def resolve_output_dir():
    """Return the output directory, honouring the grader's variable first."""
    for var in ("MAKEFUN_OUTPUT_DIR", "OUT_DIR"):
        value = os.environ.get(var)
        if value:
            return value
    return "/output"


def validate(text):
    """Check the entry against the competition gate. Returns a list of problems."""
    problems = []
    if not (1 <= len(text) <= MAX_CHARS):
        problems.append(
            "length %d is outside the 1-%d character gate" % (len(text), MAX_CHARS)
        )
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    # ASCII-only: the tie-break favours fewer bytes, so a plain-ASCII line
    # costs the least; the chosen line is ASCII-only, this just enforces it.
    if not text.isascii():
        problems.append("entry must be plain ASCII")
    if not text.strip():
        problems.append("entry is only whitespace")
    return problems


def main():
    problems = validate(LINE)
    if problems:
        for problem in problems:
            print("INVALID: %s" % problem, file=sys.stderr)
        return 1

    out_dir = resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")

    # Write exactly the line: no trailing newline, UTF-8, deterministic.
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(LINE)

    # Re-read the bytes on disk and validate what was actually written.
    with open(path, "rb") as handle:
        raw = handle.read()
    written = raw.decode("utf-8")
    if written != LINE:
        print("INVALID: file content does not match the entry line", file=sys.stderr)
        return 1
    problems = validate(written)
    if problems:
        for problem in problems:
            print("INVALID: %s" % problem, file=sys.stderr)
        return 1

    digest = hashlib.sha256(raw).hexdigest()
    print("entry.txt: %d chars, %d bytes" % (len(written), len(raw)))
    print("sha256: %s" % digest)
    print("entry: %s" % written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
