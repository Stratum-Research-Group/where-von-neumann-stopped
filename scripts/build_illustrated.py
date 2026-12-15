#!/usr/bin/env python3
"""Insert the project logo and one chapter banner per chapter into the clean paper source.

The illustrated Markdown is a presentation variant: the clean source plus 37
centered <img> blocks (1 logo + 1 per chapter). Nothing else changes.

    python3 scripts/build_illustrated.py \
        --src paper/where-von-neumann-stopped.md \
        --out paper/where-von-neumann-stopped.illustrated.md \
        --assets ../assets

Exit status 0 on success, 2 if the source does not contain the 36 chapter
headings the banners need.
"""
import argparse
import os
import re
import sys

LOGO_ALT = "Where Von Neumann Stopped, A Visit Flips the Cell \u2014 Stratum Research Group"
CHAPTER = re.compile(r"^# (\d+) (.+)$")
CHAPTERS = 36


def block(src, alt):
    return [
        '<p align="center">',
        '  <img src="%s" alt="%s" width="720" />' % (src, alt),
        '</p>',
        '',
    ]


def build(text, assets):
    lines = text.split("\n")
    while lines and lines[0] == "":
        lines.pop(0)               # the logo block takes the place of the leading blank lines
    out = block(assets + "/logo.jpg", LOGO_ALT)
    i = 0
    seen = 0
    while i < len(lines):
        m = CHAPTER.match(lines[i])
        if m and int(m.group(1)) == seen + 1:
            seen += 1
            num, title = int(m.group(1)), m.group(2)
            out.append(lines[i])
            i += 1
            if i < len(lines) and lines[i] == "":
                out.append(lines[i])
                i += 1
            out.extend(block("%s/chapters/ch%02d.jpg" % (assets, num),
                             "Chapter %d: %s \u2014 Stratum Research Group" % (num, title)))
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out), seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--assets", default="assets",
                    help="path from the output file's directory to assets/ (default: assets)")
    a = ap.parse_args()
    text = open(a.src, encoding="utf-8").read()
    out, seen = build(text, a.assets.rstrip("/"))
    if seen != CHAPTERS:
        sys.stderr.write("error: found %d chapter headings, expected %d\n" % (seen, CHAPTERS))
        return 2
    d = os.path.dirname(a.out)
    if d:
        os.makedirs(d, exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
