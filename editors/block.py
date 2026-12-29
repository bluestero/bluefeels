"""Print a VS Code / Zed keymap (a JSON list with comments) with a block put in at the top of the
list, so the person's own entries come after it and win.

    python3 -I editors/block.py <keymap> <block's first line> <block's last line> <body file>

Exit 1 when the file isn't a list. The keymap may be missing or empty."""
import os
import re
import sys

path, start, end, body = sys.argv[1:]
text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
if not text.strip():
    text = "[\n]\n"
opening = re.match(r"(?:\s|//[^\n]*\n|/\*.*?\*/)*\[", text, re.S)
if not opening:
    sys.exit(1)
block = open(body, encoding="utf-8").read().rstrip("\n")
at = opening.end()
print(f"{text[:at]}\n{start}\n{block}\n{end}\n{text[at:].lstrip(chr(10))}", end="")
