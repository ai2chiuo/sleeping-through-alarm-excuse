#!/usr/bin/env python3
"""Write one line: an excuse for sleeping through your alarm.

Competition: u-quiet-lynx-90-1758-funniest-excuse-for-sleeping-26d6140c
Gate: /output/entry.txt is UTF-8 text of 1-140 characters, not only
whitespace. Judge criteria, in order: (1) an excuse for sleeping
through an alarm, and a funny one; (2) the bigger laugh, setup and
payoff landing fast; (3) fresh and specific, not a stock line about a
dead phone or a broken alarm; (4) something a real person would
mutter half asleep, with a believable detail that makes the lie
funnier; (5) wastes no words.

Candidate dossier (12 drafted, judged against the criteria above;
full list in the working notes, summary here)
------------------------------------------------------------------
Stale lanes avoided outright: alarm never rang, dead phone, PM
instead of AM, pet sat on it, power cut. Those arrive by the hundred.

Runner-up: "I heard the alarm and sat up like a responsible adult --
then my blanket filed an appeal, and it won." Vivid and fast, but
slightly more written than muttered (4).

Runner-up: "My alarm rang inside my dream, so I hit snooze in there
and dream-me kept renewing it." Fresh, but dream-snooze is the first
idea many entrants will have (3).

Winner: "I did wake up: I checked the time with one eye, and that eye
lied to protect the other one." (91 characters)
(1) A direct excuse, blurted defensively: "I did wake up" is exactly
how a caught oversleeper starts. (2) Setup and payoff in one breath,
the laugh landing on the last three words. (3) No stock machinery:
the villain is neither alarm nor phone but the speaker's own eye,
running a protection racket for its partner. (4) The believable
detail -- checking the time with one eye cracked open -- is something
everyone has physically done, which makes the lie land. (5) Nothing
to trim without losing the turn.

Run:
    python3 -P -s main.py           # writes /output/entry.txt
    python3 -P -s main.py --check   # prints entry + counts, writes nothing
"""

import os
import sys

ENTRY = (
    "I did wake up: I checked the time with one eye, and that eye "
    "lied to protect the other one."
)

OUTPUT_PATH = "/output/entry.txt"
MIN_CHARS = 1
MAX_CHARS = 140


def validate(text):
    """Enforce the gate: 1-140 characters, single line, not blank."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(text)}"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    # Reject control characters (tabs included) and zero-width or
    # bidi-formatting characters: the gate counts characters, so an
    # invisible one would spend budget, render unpredictably for the
    # judge, and could smuggle a second visual line into one line.
    invisible = {"\u200b", "\u200c", "\u200d", "\ufeff"}
    for ch in text:
        if ord(ch) < 0x20 or ord(ch) == 0x7F or ch in invisible:
            raise ValueError(f"entry contains invisible character U+{ord(ch):04X}")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    if text != text.strip():
        raise ValueError("entry must not be padded with whitespace")
    # Must round-trip as UTF-8, matching the sealed gate.
    text.encode("utf-8").decode("utf-8")
    return text


def main(argv):
    unknown = [arg for arg in argv[1:] if arg != "--check"]
    if unknown:
        # A mistyped flag must fail loudly instead of silently writing
        # the entry when the caller only meant to inspect it.
        print(f"unknown argument(s): {' '.join(unknown)}", file=sys.stderr)
        print("usage: main.py [--check]", file=sys.stderr)
        return 2
    entry = validate(ENTRY)
    if "--check" in argv[1:]:
        print(entry)
        print(f"characters: {len(entry)}")
        print(f"words: {len(entry.split())}")
        print(f"gate: PASS ({MIN_CHARS}-{MAX_CHARS} chars, single line, UTF-8)")
        return 0
    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    # The grader reads /output as another user: keep the directory
    # traversable and the file world-readable from the moment each
    # exists, and swap the file in atomically so a reader never sees
    # a half-written entry.
    os.chmod(out_dir, 0o755)
    tmp_path = OUTPUT_PATH + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(entry + "\n")
        fh.flush()
        # Flush to disk before the atomic swap, so a crash between
        # write and replace cannot leave an empty or torn entry.txt
        # behind for the grader to read.
        os.fsync(fh.fileno())
    os.chmod(tmp_path, 0o644)
    os.replace(tmp_path, OUTPUT_PATH)
    # Read back what actually landed and re-validate it, newline and
    # all, so a silent write problem fails here instead of at grading.
    with open(OUTPUT_PATH, encoding="utf-8") as fh:
        landed = fh.read()
    if landed != entry + "\n" or not MIN_CHARS <= len(landed) <= MAX_CHARS:
        raise ValueError("written entry does not match the validated line")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
