#!/usr/bin/env python3
"""One-Line Office Joke Laugh-Off entry.

Writes exactly one joke (134 chars, single line) to /output/entry.txt.
Python stdlib only. Byte-identical on every run.
"""

import os

JOKE = (
    "Open-plan means I know my deskmate's dentist, his divorce lawyer "
    "and his fantasy football team \u2014 but I still don't know his last name."
)

OUTPUT_PATH = "/output/entry.txt"


def _fail(message: str) -> None:
    raise ValueError(message)


def validate(text: str) -> str:
    """Gate validation for the entry text.

    Uses explicit checks (not ``assert``) so the validation cannot be
    switched off by running Python with -O. Rejects:
      * non-text, or a length outside 1-200 characters
      * only-whitespace text, or leading/trailing whitespace (a loose
        edge would count against the 200-char budget and loosen the line)
      * more than one line -- splitlines() also catches the separators
        a bare "\\n"/"\\r" test misses (\\x0b, \\x0c, \\u0085, \\u2028,
        \\u2029), so exactly one line is enforced, not just "no newline"
      * any control character, including DEL and the C1 range
        (\\u007f-\\u009f), which the old < 0x20 test let through
      * a trailing newline
    """
    if not isinstance(text, str):
        _fail("entry must be text")
    if not 1 <= len(text) <= 200:
        _fail(f"entry length {len(text)} outside 1-200")
    if not text.strip():
        _fail("entry must not be only whitespace")
    if text != text.strip():
        _fail("entry must not have leading or trailing whitespace")
    if len(text.splitlines()) != 1:
        _fail("entry must be a single line")
    if text.endswith("\n"):
        _fail("entry must have no trailing newline")
    if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in text):
        _fail("entry has control characters")
    return text


def main() -> None:
    text = validate(JOKE)

    # Encode once so the bytes written are exactly the validated text.
    data = text.encode("utf-8")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    # Write to a temp file in the same directory, then atomically replace,
    # so a pre-existing entry.txt is cleanly overwritten.
    tmp_path = OUTPUT_PATH + ".tmp"
    try:
        with open(tmp_path, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, OUTPUT_PATH)
    finally:
        # If the replace never happened (write error), leave no stray temp
        # file behind; after a successful replace the path is already gone.
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    # Read back and verify byte-identical output.
    with open(OUTPUT_PATH, "rb") as f:
        written = f.read()
    if written != data:
        _fail("output does not match the validated entry")
    if written.decode("utf-8") != text:
        _fail("output does not decode to the validated entry")


if __name__ == "__main__":
    main()
