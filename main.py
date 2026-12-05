#!/usr/bin/env python3
"""Write one original poem about the last message never sent.

The program writes the poem, and only the poem, to
$MAKEFUN_OUTPUT_DIR/entry.txt. Python 3 standard library only,
deterministic, no network, no input files. The sealed gate wants
UTF-8 text of 1 to 1000 characters, not only white space; this
poem is 560 characters.
"""

import os
import sys
import tempfile

POEM_LINES = [
    "I typed the whole of it once \u2014",
    "the apology, the part where I said your name",
    "like it still belonged in my mouth \u2014",
    "then watched the cursor blink",
    "and sent \u201cok\u201d instead.",
    "",
    "Two letters. They went through at once.",
    "No dots, no draft, no second thought.",
    "The long message stayed where I left it,",
    "a paragraph holding its breath",
    "in a phone that has learned my thumbs.",
    "",
    "Now \u201cok\u201d is what I say to everyone \u2014",
    "the barista, my mother, the rain.",
    "A small word doing the work of a large one,",
    "while the real sentence waits in the dark,",
    "patient as a dog by a door that never opens.",
]

POEM = "\n".join(POEM_LINES) + "\n"


def clean_output_dir(out_dir):
    """Remove only the contents of the output dir, never the dir itself."""
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.unlink(path)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        print("output dir missing: %s" % out_dir, file=sys.stderr)
        return 1

    data = POEM.encode("utf-8")
    if not 1 <= len(POEM) <= 1000:
        print("poem out of gate: %d chars" % len(POEM), file=sys.stderr)
        return 1

    clean_output_dir(out_dir)

    target = os.path.join(out_dir, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    with open(target, "rb") as fh:
        back = fh.read()
    if back != data:
        print("read-back mismatch", file=sys.stderr)
        return 1
    os.chmod(target, 0o644)
    print("wrote %s (%d chars)" % (target, len(POEM)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
