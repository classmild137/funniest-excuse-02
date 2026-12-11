#!/usr/bin/env python3
"""Funniest One-Line Excuse for Being Late — make.fun entry
Bounty: u-quiet-lynx-90-1758-funniest-one-line-excuse-for-4af5b0ab

The program writes one line, 1-200 characters, to /output/entry.txt:
the funniest excuse for being late.

The joke: the alarm clock — the one thing whose entire job is waking
you up on time — has unionised overnight and refused the 6 a.m. shift,
so the lateness is not the owner's fault but a labour dispute. The
turn snaps the expectation: an alarm clock is supposed to be the
reliable witness for the prosecution, but here it is the defendant
going on strike, and the owner arrives "on management time" as if the
clock were the boss. The wording is tight, the culprit is not the
obvious traffic or cat, and it retells cleanly — everyone has blamed
an alarm, nobody has blamed its union rep.

Deterministic: the same bytes on every run, as the harness requires
(byte-identical runs) and the gate requires 1-200 UTF-8 characters.
Stdlib only, no network, no environment secrets, no input data.
An optional argv[1] overrides the output path for local testing only;
the harness runs it with no arguments, writing /output/entry.txt.
"""

import os
import sys

LINE = "My alarm clock unionised overnight and refused the 6 a.m. shift, so I arrived on management time."

# The sealed scorer's gate: exactly one line, 1-200 characters.
MAX_CHARS = 200


def resolve_output_path():
    """Work out where entry.txt goes: argv[1] may name a file or a
    directory (handy for local testing); otherwise the harness
    output directory, defaulting to /output."""
    if len(sys.argv) > 1:
        path = sys.argv[1]
        if os.path.isdir(path):
            path = os.path.join(path, "entry.txt")
        return path
    return os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.txt")


def validate_line(text, what="entry line"):
    """Guard the gate the sealed scorer enforces: 1 to 200 characters,
    one line, not only whitespace. Fail loudly instead of shipping
    an invalid entry. The file holds the line plus one trailing
    newline, so the line itself stays at most MAX_CHARS - 1 chars."""
    assert 1 <= len(text) <= MAX_CHARS - 1, f"{what} outside 1-199 chars"
    assert "\n" not in text.strip(), f"{what} must be a single line"
    assert text == text.strip(), f"{what} must not carry surrounding whitespace"
    assert text.strip(), f"{what} must not be blank"


def main():
    validate_line(LINE)

    path = resolve_output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Atomic write: write the bytes to a temp file in the same directory
    # then os.replace() it onto the target, so a crash mid-write can never
    # leave a partial entry.txt behind.
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(LINE + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)
    os.chmod(path, 0o644)

    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    assert written == LINE + "\n", "entry.txt round-trip mismatch"
    validate_line(written.rstrip("\n"), "written entry.txt")
    assert 1 <= len(written) <= MAX_CHARS, "entry.txt outside 1-200 chars"
    print(f"wrote {path} ({len(LINE)} chars, {len(written.encode('utf-8'))} bytes)")
    print(LINE)


if __name__ == "__main__":
    main()
