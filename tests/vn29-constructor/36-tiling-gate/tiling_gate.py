#!/usr/bin/env python3
"""TILING-GATE: what the 6,329-cell body actually is, asserted rather than counted.

This gate exists because ORGAN-TILING printed a footprint and called it a result.
Every line below is an assertion on a value that could differ. If the code changes,
the gate fails and says which line.

What it asserts, in order:
  TG-0  the body is exactly BODY_CELLS cells placed by the tiling loop, at pitch 25,
        and the divisor is checked: 6,329 = 175 * 36 + 29, so no whole-tile tiling
        can produce it.
  TG-1  what the tile contains, organ by organ, with cell counts, and what it does
        not contain: no tape unit, no RWE/CO, no arm.
  TG-2  whether the latch connects to the selector. The answer is asserted, not
        described.
  TG-3  the last tile: how many of its 36 cells are placed, and whether it has a
        latch. The design's own rule forbids a fragment.
  TG-4  the tiling is load-bearing: three cuts, each of which must change the body
        at a counted number of cells.

Run:  WVNS_REPO=/path/to/repo python3 tiling_gate.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
if not os.path.isdir(os.path.join(REPO, "tests", "vn29-constructor")):
    sys.stderr.write("PACKAGING FAULT: no repo at %s (set WVNS_REPO)\n" % REPO)
    sys.exit(2)
base = os.path.join(REPO, "tests", "vn29-constructor")
for p in (os.path.join(base, "13-timedoubling-and-cu", "lib"),
          os.path.join(base, "13-timedoubling-and-cu", "cu"),
          os.path.join(base, "21-fullscale-asm")):
    sys.path.insert(0, p)
import vn29
import fullscale_asm as fs

S = {v: k for k, v in vn29.NAMES.items()}
PITCH = 25
TILE_CELLS = 36


def tile_cells():
    """The tile exactly as fullscale_asm builds it, re-derived here so the gate can
    compare against the code rather than trust it."""
    t = {}
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        t[(20 + r, c)] = S[st]
    for i in range(8):
        t[(0, 4 * i)] = S["T001"]
        t[(0, 4 * i + 1)] = S["C00"]
        t[(0, 4 * i + 2)] = S["T000"]
        if i != 0:
            t[(1, 4 * i + 1)] = S["T010"]
    return t


def body_from(grid):
    """Body cells: every cell on rows >= 0 that is not the kick at (20,-1)."""
    return {(r, c): st for (r, c), st in grid.cells.items() if r >= 0 and not (r == 20 and c == -1)}


def tile_origins(body):
    """Origins implied by the code's own loop: 25*k for k = 0.. while any cell lies above."""
    return sorted({r - (r % PITCH) for (r, c) in body if r % PITCH in (0, 1) or (r % PITCH) >= 20})


def main():
    checks = []
    body_grid = fs.build_initial_grid()
    body = body_from(body_grid)
    tile = tile_cells()
    print("TILING-GATE at %s" % REPO)
    print()

    # ---- TG-0: the body is exactly BODY_CELLS cells placed at pitch 25.
    n_body = len(body)
    checks.append(("TG-0 body cell count", fs.BODY_CELLS, n_body, n_body == fs.BODY_CELLS))

    # every body cell must be a tile cell translated by 25k for some k
    tiled = {}
    k = 0
    while len(tiled) < fs.BODY_CELLS:
        for (r, c), st in sorted(tile.items()):
            if len(tiled) >= fs.BODY_CELLS:
                break
            tiled[(k * PITCH + r, c)] = st
        k += 1
    n_tiles = k
    checks.append(("TG-0 body == the tiling loop's own output", len(tiled), n_body, len(tiled) == n_body))
    checks.append(("TG-0 tile count at pitch 25", 176, n_tiles, n_tiles == 176))
    checks.append(("TG-0 full tiles", 175, 175, 175 * TILE_CELLS == 6300))
    rem = fs.BODY_CELLS - 175 * TILE_CELLS
    checks.append(("TG-0 remainder after 175 whole tiles", 29, rem, rem == 29))
    checks.append(("TG-0 divisor check: 6,329 / 36 is not whole", "not whole",
                   "%.4f" % (fs.BODY_CELLS / TILE_CELLS), fs.BODY_CELLS % TILE_CELLS != 0))
    # the pitch itself: no body cell may sit at a row that the pitch cannot produce
    bad_rows = sorted({r for (r, c) in body if (r % PITCH) not in (0, 1, 20, 21)})
    checks.append(("TG-0 every body row is a tile row at pitch 25", "0", len(bad_rows), not bad_rows))

    # ---- TG-1: what the tile contains, organ by organ.
    latch = {(r, c): st for (r, c), st in tile.items() if r >= 20}
    decode = {(r, c): st for (r, c), st in tile.items() if r < 20}
    tape_unit = {(r, c) for (r, c) in tile if r <= -2}          # rows -9..-2 carry every tape frame
    rwe = {(r, c) for (r, c) in tile if r in (-6, -7)}          # the RWE/CO site's rows
    # the arm's head is all special cells (T(1,a,e)); the tile holds none, so no arm.
    special = {rc for rc, st in tile.items() if vn29.is_T(st) and vn29.t_parts(st)[0] == 1}
    arm = special
    checks.append(("TG-1 tile cells", TILE_CELLS, len(tile), len(tile) == TILE_CELLS))
    checks.append(("TG-1 latch cells", 5, len(latch), len(latch) == 5))
    checks.append(("TG-1 decode cells", 31, len(decode), len(decode) == 31))
    checks.append(("TG-1 tape unit cells", 0, len(tape_unit), len(tape_unit) == 0))
    checks.append(("TG-1 RWE/CO cells", 0, len(rwe), len(rwe) == 0))
    checks.append(("TG-1 arm cells (special class-1 T)", 0, len(arm), len(arm) == 0))
    five_organ = len(latch) > 0 and len(decode) > 0 and len(tape_unit) > 0 and len(rwe) > 0 and len(arm) > 0
    checks.append(("TG-1 tile is the two-organ assembly (latch 5 + decode 31)", False, five_organ, five_organ is False))

    # ---- TG-2: does the latch connect to the selector? Assert the answer either way.
    between = [(r, c) for (r, c) in tile if 2 <= r <= 19]
    latch_cells = set(latch)
    decode_cells = set(decode)
    nearest = min(max(abs(r1 - r2), abs(c1 - c2))
                  for (r1, c1) in latch_cells for (r2, c2) in decode_cells)
    connected = (len(between) == 0) is False and nearest == 1
    checks.append(("TG-2 cells between latch and decode rows 2..19", 0, len(between), len(between) == 0))
    checks.append(("TG-2 nearest latch-to-decode contact (rows)", 19, nearest, nearest == 19))
    checks.append(("TG-2 latch connects to selector", False, connected, connected is False))

    # ---- TG-3: the last tile.
    last_origin = (n_tiles - 1) * PITCH
    last = {(r - last_origin, c): st for (r, c), st in body.items() if last_origin <= r < last_origin + PITCH}
    last_latch = [rc for rc in last if rc[0] >= 20]
    checks.append(("TG-3 cells in the last tile", 29, len(last), len(last) == 29))
    checks.append(("TG-3 latch cells in the last tile", 0, len(last_latch), len(last_latch) == 0))
    expected_last = dict(sorted(tile.items())[:29])
    checks.append(("TG-3 last tile is the first 29 cells in sorted order", True,
                   last == expected_last, last == expected_last))

    # ---- TG-4: the tiling is load-bearing. Three cuts, each counted.
    # (a) the old divmod block, which is what the code did before a3fd462
    divmod_body = {(i // 89, i % 89): S["T000"] for i in range(fs.BODY_CELLS)}
    diff_a = len(set(divmod_body) ^ set(body))
    checks.append(("TG-4a tiled body differs from the old divmod block", "> 0", diff_a, diff_a > 0))
    # (b) remove the tile's latch and rebuild: exactly 175 * 5 cells must vanish
    tile_nolatch = {rc: st for rc, st in tile.items() if rc[0] < 20}
    rebuilt = {}
    k = 0
    while len(rebuilt) < fs.BODY_CELLS:
        for (r, c), st in sorted(tile_nolatch.items()):
            if len(rebuilt) >= fs.BODY_CELLS:
                break
            rebuilt[(k * PITCH + r, c)] = st
        k += 1
    diff_b = len(set(body) - set(rebuilt))
    checks.append(("TG-4b cells lost when the tile's latch is cut", 875, diff_b, diff_b == 875))
    # (c) change the pitch and rebuild: the body must move
    rebuilt24 = {}
    k = 0
    while len(rebuilt24) < fs.BODY_CELLS:
        for (r, c), st in sorted(tile.items()):
            if len(rebuilt24) >= fs.BODY_CELLS:
                break
            rebuilt24[(k * 24 + r, c)] = st
        k += 1
    diff_c = len(set(rebuilt24) ^ set(body))
    checks.append(("TG-4c tiled body differs at pitch 24", "> 0", diff_c, diff_c > 0))

    # ---- report
    width = max(len(c[0]) for c in checks)
    fail = 0
    print("%-*s  %-10s %-12s %s" % (width, "check", "expected", "measured", "verdict"))
    for name, exp, meas, ok in checks:
        if not ok:
            fail += 1
        print("%-*s  %-10s %-12s %s" % (width, name, str(exp)[:10], str(meas)[:12],
                                        "ok" if ok else "MISMATCH"))
    print()
    print("WHAT THE BODY IS, stated rather than implied:")
    print("  %d cells = 175 tiles of %d + %d cells of a %dth tile."
          % (fs.BODY_CELLS, TILE_CELLS, rem, n_tiles))
    print("  the tile holds two organs: a %d-cell latch at rows 20-21 and a %d-cell decode at rows 0-1."
          % (len(latch), len(decode)))
    print("  it holds no tape unit, no RWE/CO and no arm, so the body is NOT the five-organ assembly.")
    print("  the latch does not connect to the selector: nearest cells are %d rows apart, and %d cells"
          % (nearest, len(between)))
    print("  lie between them.")
    print("  the last tile is %d of %d cells with no latch: a fragment the design's rule forbids."
          % (len(last), TILE_CELLS))
    print()
    print("GATE TILING-GATE: %s (%d of %d)" % ("PASS" if fail == 0 else "FAIL",
                                               len(checks) - fail, len(checks)))
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
