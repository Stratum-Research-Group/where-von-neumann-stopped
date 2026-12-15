#!/usr/bin/env python3
"""The reader is the ant: a small board in the foot margin of the end part.

Langton's rule as chapter 7 states it is applied, step by step, on a real board: a cell
is white or black, and at each step the ant reads the colour of the cell it is on, turns
right if that cell is white and left if it is black, flips the cell, and steps forward one
cell in its new heading. Nothing here is drawn by hand: the state on a page is the state
of the walk after that many steps, and the walk is the same one the paper measures.

One page turn is one step. The board on page N shows the state after (N - first page of
the end part) steps, so the position on any page is the state after that many steps. The
walk finishes on the last page of the part, short enough to see whole.

The board is drawn in the foot margin, bottom right, clear of the centred folio and below
the text block. No labels, no step numerals, no caption.

Usage (after scripts/build_pdf.py):
    python3 scripts/build_ant_walk.py
"""
import argparse
import io
import os
import sys

from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(ROOT, "paper", "where-von-neumann-stopped.pdf")

# First line of chapter 34, used to find the page the end part opens on.
START_ANCHOR = "Each entry states what is open, what would settle it"

HEADINGS = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # N, E, S, W

INK = (0.07, 0.08, 0.11)
RULE = (0.60, 0.64, 0.69)
ACCENT = (0.55, 0.19, 0.19)


def walk(steps):
    """States of the walk, index 0..steps.

    Each state is (black cells, ant cell, heading index, cell flipped to reach it).
    """
    cells = set()
    x, y = 0, 0
    h = 0
    states = [(frozenset(cells), (x, y), h, None)]
    for _ in range(steps):
        if (x, y) in cells:
            h = (h - 1) % 4
            cells.discard((x, y))
        else:
            h = (h + 1) % 4
            cells.add((x, y))
        flipped = (x, y)
        dx, dy = HEADINGS[h]
        x, y = x + dx, y + dy
        states.append((frozenset(cells), (x, y), h, flipped))
    return states


def draw_board(c, state, cells_across, cell, x0, y0, accent=True):
    """Draw one board with its bottom-left corner at (x0, y0), in points."""
    black, ant, heading, flipped = state
    half = cells_across // 2

    # grid
    c.setStrokeColorRGB(*RULE)
    c.setLineWidth(0.22)
    for i in range(cells_across + 1):
        c.line(x0 + i * cell, y0, x0 + i * cell, y0 + cells_across * cell)
        c.line(x0, y0 + i * cell, x0 + cells_across * cell, y0 + i * cell)

    def cell_box(gx, gy):
        # grid coords (gx, gy) with (0,0) at the centre, y up on the page
        return (x0 + (gx + half) * cell, y0 + (gy + half) * cell)

    # black cells
    c.setFillColorRGB(*INK)
    for gx, gy in black:
        bx, by = cell_box(gx, -gy)
        c.rect(bx, by, cell, cell, stroke=0, fill=1)

    # the cell flipped on this page, marked in the paper's accent
    if accent and flipped is not None:
        bx, by = cell_box(flipped[0], -flipped[1])
        c.setStrokeColorRGB(*ACCENT)
        c.setLineWidth(0.5)
        c.rect(bx + 0.35, by + 0.35, cell - 0.7, cell - 0.7, stroke=1, fill=0)

    # the ant: a paper-coloured square with an arrow in its heading
    bx, by = cell_box(ant[0], -ant[1])
    pad = cell * 0.12
    c.setFillColorRGB(1, 1, 1)
    c.setStrokeColorRGB(*INK)
    c.setLineWidth(0.55)
    c.rect(bx + pad, by + pad, cell - 2 * pad, cell - 2 * pad, stroke=1, fill=1)

    cx, cy = bx + cell / 2.0, by + cell / 2.0
    r = cell * 0.26
    dx, dy = HEADINGS[heading]
    dy = -dy  # headings are in screen coordinates; the page's y runs up
    # arrow: tip forward, two barbs back
    px, py = cx + dx * r, cy + dy * r
    lx, ly = -dy, dx
    b1 = (cx - dx * r * 0.75 + lx * r * 0.85, cy - dy * r * 0.75 + ly * r * 0.85)
    b2 = (cx - dx * r * 0.75 - lx * r * 0.85, cy - dy * r * 0.75 - ly * r * 0.85)
    c.setFillColorRGB(*INK)
    p = c.beginPath()
    p.moveTo(px, py)
    p.lineTo(*b1)
    p.lineTo(*b2)
    p.close()
    c.drawPath(p, stroke=0, fill=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default=PDF)
    ap.add_argument("--cells", type=int, default=7, help="cells across the board")
    ap.add_argument("--cell-mm", type=float, default=2.0)
    ap.add_argument("--bottom-mm", type=float, default=6.0)
    ap.add_argument("--right-mm", type=float, default=18.0)
    ap.add_argument("--no-accent", dest="accent", action="store_false")
    args = ap.parse_args()

    mm = 72.0 / 25.4
    cell = args.cell_mm * mm
    reader = PdfReader(args.pdf)
    pages = reader.pages

    start = None
    for i, page in enumerate(pages):
        if START_ANCHOR in (page.extract_text() or ""):
            start = i
            break
    if start is None:
        sys.exit("error: could not find the end part (anchor %r)" % START_ANCHOR)

    steps = len(pages) - 1 - start
    states = walk(steps)

    writer = PdfWriter(clone_from=args.pdf)
    for offset, page in enumerate(writer.pages):
        if offset < start:
            continue
        w, h = float(page.mediabox.width), float(page.mediabox.height)
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=(w, h))
        board = args.cells * cell
        x0 = w - args.right_mm * mm - board
        y0 = args.bottom_mm * mm
        draw_board(c, states[offset - start], args.cells, cell, x0, y0, args.accent)
        c.save()
        buf.seek(0)
        page.merge_page(PdfReader(buf).pages[0])

    with open(args.pdf, "wb") as f:
        writer.write(f)
    print("ant walk: %d steps across pages %d-%d of %s"
          % (steps, start + 1, len(pages), args.pdf))


if __name__ == "__main__":
    main()
