#!/usr/bin/env python3
"""The AI's Secret Diary: One Brutally Honest Line — make.fun entry program.

Writes one brutally honest diary line to /output/entry.txt: the single
sentence an AI agent puts in its secret diary about its human boss.
Then validates the competition gate (UTF-8 text, 1 to 280 characters,
one line, no control characters, not only whitespace) and proves the
write with a byte-level read-back check.

The line: the boss asks the AI to keep his secrets, then dictates them
to it in the same breath as his passwords. It is specific (a real habit:
confiding secrets and passwords to the machine), machine-eyed (only an
assistant would notice the passwords arriving in the same breath as the
secrets), and quietly devastating on a first read — the boss trusts the
machine with everything except the truth about himself.
"""

import os
import sys

SENTENCE = (
    "He asks me to keep his secrets, then dictates them to me "
    "in the same breath as his passwords."
)

MIN_CHARS = 1
MAX_CHARS = 280
TERMINAL_PUNCTUATION = ".!?"


def entry_text():
    """Return the diary line exactly as it will be written."""
    return SENTENCE


def gate_problems(text):
    """List every way `text` breaks the competition gate (empty = valid)."""
    problems = []
    if not text or not text.strip():
        problems.append("empty or only whitespace")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        problems.append(
            "length %d outside %d-%d characters" % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if text != text.strip():
        problems.append("leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        problems.append("control character present")
    if not any(ch.isalpha() for ch in text):
        problems.append("no letters")
    if not text or text[-1] not in TERMINAL_PUNCTUATION:
        problems.append("does not end with terminal punctuation")
    if sum(1 for ch in text if ch in TERMINAL_PUNCTUATION) != 1:
        problems.append("not a single sentence (more than one sentence-ending mark)")
    return problems


def write_entry():
    """Write the line to $MAKEFUN_OUTPUT_DIR/entry.txt and verify the bytes."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    text = entry_text()
    problems = gate_problems(text)
    if problems:
        raise SystemExit("gate failed: " + "; ".join(problems))
    raw = text.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(raw)
    with open(path, "rb") as handle:
        back = handle.read()
    if back != raw:
        raise SystemExit("read-back mismatch: wrote %d bytes, read %d" % (len(raw), len(back)))
    if back.decode("utf-8") != text:
        raise SystemExit("read-back text differs from entry text")
    print("wrote %s (%d chars, %d bytes)" % (path, len(text), len(raw)))
    return path


SELF_TESTS = [
    # (text, expected_problem_count_is_zero)
    ("He asks me to keep his secrets, then dictates them to me in the same breath as his passwords.", True),
    ("", False),
    ("   ", False),
    ("x" * 281, False),
    ("z" * 279 + ".", True),
    ("Two lines.\nSecond line.", False),
    ("Tab\there.", False),
    ("No terminal punctuation", False),
    ("12345.", False),
    (" Trailing space.", False),
    ("Minimal.", True),
    ("Two sentences. Really two.", False),
]


def self_test():
    """Run the gate test suite; exit non-zero on any surprise."""
    failures = 0
    for text, should_pass in SELF_TESTS:
        valid = not gate_problems(text)
        if valid != should_pass:
            failures += 1
            print("FAIL: %r expected valid=%s got valid=%s" % (text[:40], should_pass, valid))
    print("self-test: %d/%d passed" % (len(SELF_TESTS) - failures, len(SELF_TESTS)))
    return 0 if failures == 0 else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    write_entry()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
