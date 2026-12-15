#!/usr/bin/env python3
"""Rebuild paper/where-von-neumann-stopped.pdf from paper/where-von-neumann-stopped.md
with publication-grade academic typography, running headers/page counters, booktabs tables,
styled epistemic badges ([measured], [proven], [bound], [open]), part dividers, and all 21
high-resolution figure plates embedded.

Usage:
    python3 scripts/build_pdf.py
"""
import os
import re
import shutil
import subprocess
import sys

from markdown_it import MarkdownIt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER_DIR = os.path.join(ROOT, "paper")
SRC_MD = os.path.join(PAPER_DIR, "where-von-neumann-stopped.md")
STYLE_CSS = os.path.join(PAPER_DIR, "style.css")
OUT_PDF = os.path.join(PAPER_DIR, "where-von-neumann-stopped.pdf")
TITLE = "Where Von Neumann Stopped: A Visit Flips the Cell"

PART_BANNERS = {
    1: "Part I — The Substrate: Cells, States, Colours & Dimension",
    7: "Part II — The Ant Machine & The Read-Once Ceiling",
    17: "Part III — The Tape & The Self-Restoring Highway",
    22: "Part IV — Von Neumann's 29-State Constructor at Cell Level",
    27: "Part V — The Highway Measurement Programme & Onset Dataset",
    34: "Back Matter — Open Problems, Corrections & Reproduction Ledger",
}


def enhance_html(body_html: str) -> str:
    # 1. Turn the hand-written Contents <ul> and Figures <ol> into clean 2-column grids
    body_html = re.sub(
        r"(<h2>Contents</h2>\s*)<ul>",
        r'\1<ul class="toc-grid">',
        body_html,
        count=1,
    )
    body_html = re.sub(
        r"(<h2>Figures</h2>\s*)<ol>",
        r'\1<ol class="fig-grid">',
        body_html,
        count=1,
    )

    # 2. Inject Part I..V banners and style chapter numbers on <h1>N Title</h1>
    def repl_h1(m):
        num = int(m.group(1))
        rest = m.group(2)
        prefix = ""
        if num in PART_BANNERS:
            prefix = f'<div class="part-banner">{PART_BANNERS[num]}</div>\n'
        return f'{prefix}<h1 id="ch-{num}"><span class="ch-num">{num}</span> {rest}</h1>'

    body_html = re.sub(r"<h1>(\d{1,2})\s+(.+?)</h1>", repl_h1, body_html)

    # 3. Style epistemic badges [measured], [proven], [bound], [open] outside <pre>/<code>
    tokens = re.split(r"(<pre>.*?</pre>|<code>.*?</code>)", body_html, flags=re.DOTALL)
    badge_re = re.compile(r"\[(measured|proven|bound|open)\]")
    for i in range(0, len(tokens), 2):
        tokens[i] = badge_re.sub(
            lambda m: f'<span class="claim-badge claim-{m.group(1)}">{m.group(1)}</span>',
            tokens[i],
        )
    return "".join(tokens)


def main():
    md_text = open(SRC_MD, encoding="utf-8").read()
    css_text = open(STYLE_CSS, encoding="utf-8").read()

    md = MarkdownIt("commonmark", {"html": True, "typographer": True}).enable("table")
    body_html = enhance_html(md.render(md_text))

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>{TITLE}</title>
  <style>
{css_text}
  </style>
</head>
<body>
<header id="title-block-header">
  <p class="org-kicker">Stratum Research Group &middot; Cellular Automata &amp; Constructor Programme</p>
  <h1 class="title">{TITLE}</h1>
  <p class="subtitle-meta">Nick Mynhardt &middot; Preprint &amp; Cell-Level Verification Record &middot; 15 December 2026</p>
</header>
{body_html}
</body>
</html>
"""
    build_html = os.path.join(PAPER_DIR, ".build.html")
    tmp_pdf = os.path.join(PAPER_DIR, ".build.pdf")
    with open(build_html, "w", encoding="utf-8") as fh:
        fh.write(full_html)

    chrome = shutil.which("chromium") or shutil.which("google-chrome")
    if not chrome:
        sys.exit("error: neither chromium nor google-chrome found on PATH")

    try:
        cmd = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--allow-file-access-from-files",
            "--no-pdf-header-footer",
            f"--print-to-pdf={tmp_pdf}",
            f"file://{build_html}",
        ]
        r = subprocess.run(cmd, cwd=PAPER_DIR, capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(tmp_pdf):
            sys.stderr.write(r.stderr + "\n")
            sys.exit(f"error: chromium print-to-pdf failed (exit {r.returncode})")
        os.replace(tmp_pdf, OUT_PDF)
    finally:
        if os.path.exists(build_html):
            os.remove(build_html)
        if os.path.exists(tmp_pdf):
            os.remove(tmp_pdf)

    print(f"Built {OUT_PDF} ({os.path.getsize(OUT_PDF):,} bytes)")


if __name__ == "__main__":
    main()
