"""Prepare the review copy of the archived Vila-seca Calc demonstration."""

import argparse
import hashlib
import re
import zipfile
from pathlib import Path


def build(source: Path, output: Path):
    # This edition concerns one identified workbook, not arbitrary team files.
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != "84c537fee05e995a7f5f0bbb5b5105bdfbb6ee2e6ab4c48d7df57421a34d201d":
        raise ValueError("Unexpected source: inspect sheet contents and references first")
    with zipfile.ZipFile(source) as src:
        content = src.read("content.xml")
        sheet = re.search(rb'<table:table table:name="Sheet1".*?</table:table>', content)
        if not sheet or content.count(b"Sheet1") != 1:
            raise ValueError("Sheet1 has changed or is referenced")
        content = content[:sheet.start()] + content[sheet.end():]
        settings = src.read("settings.xml")
        settings = re.sub(rb'<config:config-item-map-entry config:name="Sheet1">.*?</config:config-item-map-entry>',
                          b"", settings, flags=re.DOTALL)
        settings = settings.replace(b'>Sheet1</config:config-item>', b'>places_vila_seca</config:config-item>')
        if b"Sheet1" in settings:
            raise ValueError("Unexpected reference in view settings")
        changes = {"content.xml": content, "settings.xml": settings}
        output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(output, "x") as dest:
            for entry in src.infolist():
                dest.writestr(entry, changes.get(entry.filename, src.read(entry)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.source, args.output)
