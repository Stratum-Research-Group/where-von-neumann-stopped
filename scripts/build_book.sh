#!/bin/sh
# Build the book end to end, from the canonical markdown to the finished PDF.
#
#   1. place the ten textless plates as full-page breaks (idempotent; safe to re-run)
#   2. typeset the PDF from the canonical markdown (headless Chromium)
#   3. draw the reader-as-ant boards in the foot margin of the end part
set -e
cd "$(dirname "$0")/.."
python3 scripts/place_plates.py
python3 scripts/build_pdf.py
python3 scripts/build_ant_walk.py
