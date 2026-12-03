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


def main() -> None:
    text = JOKE

    # Gate validation: 1-200 chars, not only whitespace, single line,
    # no trailing newline.
    assert isinstance(text, str), "entry must be text"
    assert 1 <= len(text) <= 200, f"entry length {len(text)} outside 1-200"
    assert text.strip(), "entry must not be only whitespace"
    assert "\n" not in text and "\r" not in text, "entry must be a single line"
    assert not text.endswith("\n"), "entry must have no trailing newline"

    # Encode once so the bytes written are exactly the validated text.
    data = text.encode("utf-8")
    # No control characters; a stray control byte would survive the line
    # check but break the "one tight line" reading.
    assert not any(ord(ch) < 0x20 for ch in text), "entry has control characters"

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
    assert written == data, "output does not match the validated entry"
    assert written.decode("utf-8") == text


if __name__ == "__main__":
    main()
