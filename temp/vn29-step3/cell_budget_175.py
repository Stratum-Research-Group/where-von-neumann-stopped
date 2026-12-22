#!/usr/bin/env python3
"""175-character and 6,499-character cell-budget arithmetic against the 1,528-cell body."""

BODY_CELLS = 1528
FULL_CHARS = 6499
TILE_CHARS = 175
TAPE_UNIT_CELLS = 89
READER_CELLS = 106


def main():
    tape_175 = TILE_CHARS * TAPE_UNIT_CELLS
    reader_175 = TILE_CHARS * READER_CELLS
    delta_175 = reader_175 - tape_175
    full_reader = FULL_CHARS * READER_CELLS
    print(f"175 chars x {TAPE_UNIT_CELLS} (tape unit) = {tape_175}")
    print(f"175 chars x {READER_CELLS} (reader)    = {reader_175} (+{delta_175}, +{delta_175 / tape_175 * 100:.1f}%)")
    print(f"{FULL_CHARS} chars x {READER_CELLS}       = {full_reader} ({full_reader / BODY_CELLS:.1f}x {BODY_CELLS}-cell body)")


if __name__ == "__main__":
    main()
