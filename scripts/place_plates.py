#!/usr/bin/env python3
"""Place the textless cover plates through the paper as full-page visual breaks.

Each plate goes on its own page, the drawing alone: no caption, no figure number, no
running head, no folio. The plates are not figures. They are not numbered, they do not
enter the Figures list, and they do not enter the Contents. Nothing else in the
document is touched: no prose is edited, no figure is moved or renumbered.

The placement is anchored to chapter boundaries only, by chapter number, so it can be
re-run at any time. Re-running removes the previous plate blocks and re-inserts them,
which makes the script idempotent and lets the map below be edited and re-applied.

Usage:
    python3 scripts/place_plates.py --plates-src /path/to/textless
    python3 scripts/build_pdf.py

The source markdown is edited in place (paper/where-von-neumann-stopped.md).
"""
import argparse
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER_DIR = os.path.join(ROOT, "paper")
SRC_MD = os.path.join(PAPER_DIR, "where-von-neumann-stopped.md")
PLATE_DIR = os.path.join(PAPER_DIR, "plates")

# chapter number -> plate file. The plate lands on its own page immediately before that
# chapter's heading, so it falls at a chapter boundary and never inside a sentence.
PLACEMENTS = [
    (2, "cover-01-pulse-on-a-wire-textless-white-b3d4e97f.png"),
    (4, "cover-09-two-colour-descent-textless-white-0ce97fd3.png"),
    (7, "cover-03-langtons-ant-textless-white-b7504afa.png"),
    (11, "cover-13-impossible-crossing-textless-white-243a7f33.png"),
    (16, "cover-11-the-grid-as-a-room-textless-white-09bc212f.png"),
    (20, "cover-05-tape-and-highway-textless-white-96c9ebc7.png"),
    (22, "cover-02-29-state-specimen-textless-white-e86883e6.png"),
    (25, "cover-12-the-constructor-draws-itself-textless-white-65be5d8e.png"),
    (29, "cover-15-constellation-textless-white-66fad69f.png"),
    (34, "cover-16-door-in-the-grid-textless-white-ef9397cc.png"),
]

BLOCK_RE = re.compile(
    r"\n?<!-- plate [^\n]*?-->\n<div class=\"plate\">.*?</div>\n<!-- /plate -->\n*",
    re.DOTALL,
)


def block_for(name):
    # Blank lines on both sides: without them the HTML block swallows the chapter
    # heading that follows it, and the heading stops being a heading.
    return (
        "\n<!-- plate %s -->\n"
        '<div class="plate"><img src="plates/%s" alt=""></div>\n'
        "<!-- /plate -->\n" % (name, name)
    )


def strip_existing(md):
    return BLOCK_RE.sub("", md)


def insert(md, chapter, name):
    """Insert the plate block immediately before the '# <chapter> ' heading line."""
    lines = md.split("\n")
    pattern = re.compile(r"^# %d " % chapter)
    hits = [i for i, line in enumerate(lines) if pattern.match(line)]
    if len(hits) != 1:
        sys.exit(
            "error: expected exactly one chapter heading '# %d ', found %d"
            % (chapter, len(hits))
        )
    i = hits[0]
    lines[i:i] = block_for(name).split("\n")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--plates-src",
        help="directory holding the plate PNGs; they are copied into paper/plates/",
    )
    args = ap.parse_args()

    md = open(SRC_MD, encoding="utf-8").read()
    before = md

    if args.plates_src:
        os.makedirs(PLATE_DIR, exist_ok=True)
        for _, name in PLACEMENTS:
            src = os.path.join(args.plates_src, name)
            if not os.path.exists(src):
                sys.exit("error: plate missing: %s" % src)
            shutil.copy2(src, os.path.join(PLATE_DIR, name))

    for _, name in PLACEMENTS:
        if not os.path.exists(os.path.join(PLATE_DIR, name)):
            sys.exit("error: plate not in paper/plates/: %s" % name)

    md = strip_existing(md)
    for chapter, name in PLACEMENTS:
        md = insert(md, chapter, name)

    if md != before:
        open(SRC_MD, "w", encoding="utf-8").write(md)
        print("wrote %s" % SRC_MD)
    else:
        print("%s already up to date" % SRC_MD)

    for chapter, name in PLACEMENTS:
        print("  plate %-52s before chapter %d" % (name, chapter))


if __name__ == "__main__":
    main()
