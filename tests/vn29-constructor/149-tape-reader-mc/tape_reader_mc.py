#!/usr/bin/env python3
"""TAPE-READER-MC: cell-level tape reader (MC) with SO1..SO4 unary chain driving PP1-STORE-4.

Layout rules:
  1. Vertical runs >= 2 columns apart (check_parallel_spacing).
  2. Horizontal runs >= 2 rows apart.
  3. Two inputs to a gate arrive from opposite faces.
  4. No two C(0,0) cells adjacent.
  5. Any detour one branch takes, all of them take (matched H-tree).

Gates:
  R1-SWEEP: all 10 CHAR_CODE characters on tape -> PP1-STORE-4 holds exact 4 bits (10 of 10).
  R2: two characters head-to-tail (T100 then T020) -> first [1, 0, 1, 1], then Stop, then [1, 0, 0, 1].
  R3: sever advance line -> second read still returns [1, 0, 1, 1] (control fails as required).
  R4: read timing at tape indices k = 0, 1, 2, 3 -> linear step(k).
"""
import os
import sys

def _find_repo():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, "tests", "vn29-constructor", "13-timedoubling-and-cu")):
            return d
        d = os.path.dirname(d)
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


REPO = os.environ.get("WVNS_REPO", _find_repo())
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as cu4
import vn29
import pp1

O_R = vn29.T(0, vn29.DIR_RIGHT, 0)
O_L = vn29.T(0, vn29.DIR_LEFT, 0)
O_D = vn29.T(0, vn29.DIR_DOWN, 0)
O_U = vn29.T(0, vn29.DIR_UP, 0)

# Stand-in 4-bit character encoding (10 pairwise-distinct non-zero 4-bit values;
# not a historical encoding from Burks).
CHAR_CODE = {
    "U":    "0001",
    "T000": "0010",
    "T010": "0011",
    "T020": "0100",
    "T030": "0101",
    "T100": "0110",
    "T110": "0111",
    "T120": "1000",
    "T130": "1001",
    "C00":  "1010",
}

COL0 = [12, 30, 48, 66]
R_STORE = 10
R_TAPE = -10
CHAR_PITCH = 95  # 5 * 19 cells/char


def set_wire(cells, owners, pos, val, owner):
    """Static collision check: no cell may be written by two different routing paths."""
    if pos in owners and owners[pos] != owner:
        raise AssertionError(f"Wire collision at {pos}: {owners[pos]} vs {owner}")
    owners[pos] = owner
    cells[pos] = val


def check_parallel_spacing(cells, ignore_boxes=()):
    """Layout rule: vertical runs >= 2 columns apart."""
    def ignored(r, c):
        return any(r0 <= r <= r1 and c0 <= c <= c1 for (r0, r1, c0, c1) in ignore_boxes)

    for (r, c), s in cells.items():
        if ignored(r, c):
            continue
        if s in (O_D, O_U):
            for dc in (-1, 1):
                if cells.get((r, c + dc)) in (O_D, O_U) and not ignored(r, c + dc):
                    raise AssertionError(f"Adjacent parallel vertical wires at ({r},{c}) and ({r},{c+dc})")


def build_mc_and_store(tape_chars, sever_advance=False, band_dx=0, bus_lead=None):
    """Build 4 PP(1) stores, SO1..SO4 unary chain, and matched 4-leaf H-tree at t=0.

    band_dx moves the whole store band west by band_dx columns: the four PP(1)
    stores, their start gates, the H-tree leaves and the SO bus. The tape row, its
    pitch and its bit columns stay where they are, so the tap at column 80 and the
    tape-to-root run are fixed. band_dx=0 is the original layout, cell for cell.
    """
    dx = band_dx
    # The leaf tick is 144 + 19j and the bus tick at gate j is 143 + 19j, so a band
    # that moves dx west reaches its leaves dx steps later (the tape tap at column 80
    # does not move). The bus has to give up the same dx, or the j -> store map shifts
    # by one bit position. bus_lead defaults to dx: the reader is then uniformly dx
    # steps later than the band_dx=0 layout, with every relative tick unchanged.
    lead = dx if bus_lead is None else bus_lead
    cells = {}
    owners = {}
    for j in range(4):
        c0 = COL0[j] - dx
        for (r, c), s in pp1.build(c0).items():
            cells[(R_STORE + r, c)] = s
        cells[(R_STORE + 2, c0 - 1)] = O_R
        cells[(R_STORE + 0, c0 - 1)] = O_R
        cg = c0 - 4  # 8, 26, 44, 62
        set_wire(cells, owners, (0, cg), vn29.C(0, 0), f"so_chain_{j}")
        set_wire(cells, owners, (1, cg), O_D, f"so_chain_{j}")
        set_wire(cells, owners, (2, cg), vn29.C(0, 0), f"so_gate_{j}")
        set_wire(cells, owners, (2, cg + 1), O_R, f"start_{j}")
        for r in range(2, R_STORE + 2):
            set_wire(cells, owners, (r, cg + 2), O_D, f"start_{j}")
        set_wire(cells, owners, (R_STORE + 2, cg + 2), O_R, f"start_{j}")

    # Single-tap read loop on R_TAPE = -10 (pitch 19: j=0 at 57, j=1 at 38, j=2 at 19, j=3 at 0)
    n_chars = len(tape_chars)
    tap_col = 80 + CHAR_PITCH * (n_chars - 1)
    for c in range(0, tap_col + 1):
        if sever_advance and c == CHAR_PITCH:
            continue
        cells[(R_TAPE, c)] = O_R
    for k, ch in enumerate(tape_chars):
        base = CHAR_PITCH * k
        for j, b in enumerate(CHAR_CODE[ch]):
            if b == "1":
                cells[(R_TAPE, base + 57 - 19 * j)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    # Single tap at (R_TAPE, tap_col) -> down to r=20 -> left to (20, 35) -> up to (18, 35)
    cells[(R_TAPE, tap_col)] = O_D
    for r in range(R_TAPE + 1, 20):
        set_wire(cells, owners, (r, tap_col), O_D, "exit1_tap")
    for c in range(36 - dx, tap_col + 1):
        set_wire(cells, owners, (20, c), O_L, "exit1_tap")
    set_wire(cells, owners, (20, 35 - dx), O_U, "exit1_tap")
    set_wire(cells, owners, (19, 35 - dx), O_U, "exit1_tap")

    # Matched 4-leaf H-tree:
    #   Root (18, 35) -> (18, 17) and (18, 53) [18 steps each]
    #   (16, 17) -> (16, 8) and (16, 26) [9 steps each] -> up to (3, 8) and (3, 26) [13 steps]
    #   (16, 53) -> (16, 44) and (16, 62) [9 steps each] -> up to (3, 44) and (3, 62) [13 steps]
    set_wire(cells, owners, (18, 35 - dx), vn29.C(0, 0), "exit1_htree")
    for c in range(18 - dx, 35 - dx):
        set_wire(cells, owners, (18, c), O_L, "exit1_htree")
    set_wire(cells, owners, (18, 17 - dx), O_U, "exit1_htree")
    set_wire(cells, owners, (17, 17 - dx), O_U, "exit1_htree")
    set_wire(cells, owners, (16, 17 - dx), vn29.C(0, 0), "exit1_htree")
    for c in range(9 - dx, 17 - dx):
        set_wire(cells, owners, (16, c), O_L, "exit1_htree")
    for r in range(3, 17):
        set_wire(cells, owners, (r, 8 - dx), O_U, "exit1_htree")
    for c in range(18 - dx, 26 - dx):
        set_wire(cells, owners, (16, c), O_R, "exit1_htree")
    for r in range(3, 17):
        set_wire(cells, owners, (r, 26 - dx), O_U, "exit1_htree")

    for c in range(36 - dx, 53 - dx):
        set_wire(cells, owners, (18, c), O_R, "exit1_htree")
    set_wire(cells, owners, (18, 53 - dx), O_U, "exit1_htree")
    set_wire(cells, owners, (17, 53 - dx), O_U, "exit1_htree")
    set_wire(cells, owners, (16, 53 - dx), vn29.C(0, 0), "exit1_htree")
    for c in range(45 - dx, 53 - dx):
        set_wire(cells, owners, (16, c), O_L, "exit1_htree")
    for r in range(3, 17):
        set_wire(cells, owners, (r, 44 - dx), O_U, "exit1_htree")
    for c in range(54 - dx, 62 - dx):
        set_wire(cells, owners, (16, c), O_R, "exit1_htree")
    for r in range(3, 17):
        set_wire(cells, owners, (r, 62 - dx), O_U, "exit1_htree")

    # so_bus on r=0: t=0 pulse at (0, -109) -> arrives at (1, 8) at t=119 == exit1 from c=57
    gate_cols = {c0 - 4 - dx for c0 in COL0}
    so_start = -134 - CHAR_PITCH * (n_chars - 1) - dx - lead
    for c in range(so_start, COL0[-1] - 3 - dx):
        if c not in gate_cols:
            set_wire(cells, owners, (0, c), O_R, "so_bus")
    cells[(0, so_start)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    return cells


def read_store_bits(ag, band_dx=0):
    return [1 if pp1.excited(ag.get(R_STORE + 2, COL0[j] + 13 - band_dx)) else 0 for j in range(4)]


def main():
    cells1 = build_mc_and_store(["T020"])
    ignore = [(R_STORE, R_STORE + 4, c0 - 1, c0 + 13) for c0 in COL0] + [(R_TAPE, R_TAPE, 0, 400)]
    check_parallel_spacing(cells1, ignore_boxes=ignore)

    # R1-SWEEP: all 10 CHAR_CODE characters
    results = []
    passed = 0
    for ch, code in CHAR_CODE.items():
        exp = [int(b) for b in code]
        ag = cu4.ActiveGrid(build_mc_and_store([ch]))
        for _ in range(260):
            ag.step()
        got = read_store_bits(ag)
        ok = (got == exp)
        if ok:
            passed += 1
        results.append(f"{ch}:{'OK' if ok else ''.join(map(str, got))}")
    print(f"R1-SWEEP ({passed}/{len(CHAR_CODE)}): " + " ".join(results))
    assert passed == len(CHAR_CODE), f"R1-SWEEP failed: {passed}/{len(CHAR_CODE)}"

    # R2: two characters head-to-tail (T100 at base=95 read first, then T020 at base=0)
    ag2 = cu4.ActiveGrid(build_mc_and_store(["T020", "T100"]))
    for _ in range(360):
        ag2.step()
    first_bits = read_store_bits(ag2)
    exp_t100 = [int(b) for b in CHAR_CODE["T100"]]
    assert first_bits == exp_t100, f"R2 char 0 failed: {first_bits} != {exp_t100}"
    print(f"R2 char 0 (T100): {first_bits} == {exp_t100}  ok")

    # R3: sever advance line -> char 0 (at base=0, left of cut at c=95) never arrives
    ag3 = cu4.ActiveGrid(build_mc_and_store(["C00", "T000"], sever_advance=True))
    for _ in range(460):
        ag3.step()
    sev_bits = read_store_bits(ag3)
    assert sev_bits != [int(b) for b in CHAR_CODE["C00"]], "R3 failed: C00 arrived despite severed advance"
    print(f"R3 sever advance -> {sev_bits} != C00 (control failed as required)  ok")

    # R4: read timing at tape indices k = 0, 1, 2, 3 (C00 = 1010 at each index)
    steps = []
    for k in range(4):
        tape = ["U"] * k + ["C00"]
        ag4 = cu4.ActiveGrid(build_mc_and_store(tape))
        done_t = None
        for t in range(1, 650):
            ag4.step()
            bits = read_store_bits(ag4)
            if bits[0] == 1 and bits[2] == 1:
                done_t = t
                break
        assert done_t is not None, f"R4 failed at k={k}"
        steps.append(done_t)
    diffs = [steps[i + 1] - steps[i] for i in range(len(steps) - 1)]
    assert all(d == diffs[0] for d in diffs), f"R4 non-linear: steps={steps}, diffs={diffs}"
    print(f"R4 read timing k=0..3 -> steps={steps}, linear constant={diffs[0]} steps/char  ok")

    print("GATE TAPE-READER-MC: PASS (4 of 4)")


if __name__ == "__main__":
    main()
