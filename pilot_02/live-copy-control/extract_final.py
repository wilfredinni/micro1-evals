"""Take only the final reply, never the transcript or intermediate model reasoning."""
import json
import re
import sys
from pathlib import Path


def extract(text):
    try:
        value = json.loads(text)
    except ValueError:
        blocks = re.findall(r"^```json[^\S\n]*\n(.*?)^\x60\x60\x60[^\S\n]*$", text, flags=re.MULTILINE|re.DOTALL|re.IGNORECASE)
        if len(blocks) != 1:
            raise ValueError("expected one unambiguous JSON block in the final reply")
        text = blocks[0]
        value = json.loads(text)
    if not isinstance(value, list):
        raise ValueError("expected a list")
    return text


if __name__ == "__main__":
    source, dest = map(Path,sys.argv[1:])
    with dest.open("x") as out:
        out.write(extract(source.read_text()))
