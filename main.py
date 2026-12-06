#!/usr/bin/env python3
"""Entry generator for the make.fun bounty "Call the Bitcoin number".

Writes the Bitcoin price-call entry to /output/entry.txt.

Design notes:
  - Python 3.13 standard library only; no network, no third-party deps.
  - Fully deterministic: every run writes byte-identical output.
  - The entry text is validated (1-280 UTF-8 characters) before anything
    is written, so a bad edit fails loudly instead of producing a
    gate-rejected entry.
"""

from __future__ import annotations

import os
import sys

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")

MIN_ENTRY_CHARS = 1
MAX_ENTRY_CHARS = 280

# The entry text, assembled from its two sentences so each claim is
# readable and independently checkable. The joined result must match
# the approved entry exactly -- do not change any word, number, or
# punctuation.
_SENTENCE_1 = "Bitcoin: $43,100 at 00:00 UTC on 8 December 2026."
_SENTENCE_2 = (
    "The bounce from the $40,807 low was rejected at $45,355, "
    "so price fades to the 50% retracement of that $4,548 recovery, "
    "near $43,081."
)

ENTRY_TEXT = _SENTENCE_1 + " " + _SENTENCE_2


def build_entry() -> str:
    """Return the entry text after validating it against the bounty gate."""
    text = ENTRY_TEXT
    char_count = len(text)
    if not MIN_ENTRY_CHARS <= char_count <= MAX_ENTRY_CHARS:
        raise ValueError(
            f"Entry must be {MIN_ENTRY_CHARS}-{MAX_ENTRY_CHARS} characters, "
            f"got {char_count}: {text!r}"
        )
    # The gate counts UTF-8 characters; guard against a stray
    # non-ASCII character sneaking in through an edit.
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:  # pragma: no cover - defensive
        raise ValueError(f"Entry is not valid UTF-8: {exc}") from exc
    return text


def write_entry(path: str = OUTPUT_PATH) -> int:
    """Write the validated entry to *path* (no trailing newline).

    Returns the number of characters written.
    """
    text = build_entry()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # newline="" keeps the write byte-exact on every platform; the
    # entry must end at the final "." with no trailing newline.
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return len(text)


def main(argv: list[str] | None = None) -> int:
    """Entry point: write the entry and report what was done."""
    try:
        chars = write_entry()
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {chars} characters to {OUTPUT_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
