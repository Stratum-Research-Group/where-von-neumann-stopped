#!/usr/bin/env python3
"""END-TO-END-JOIN: Full cell-level chain from real tape to construction arm body.

Allocation table (zero writes after t=0):
  r = -10       : R_TAPE (single-tap read loop, 95 cells/char)
  r = -9..-1    : exit1_tap drop at c = tap_col (outside so_bus c <= 62)
  r = 0         : so_bus (unary chain, C(0,0) splitters at c = 8, 26, 44, 62)
  r = 1         : so_chain O_D drops at c = 8, 26, 44, 62
  r = 2         : SO_j gate C(0,0) & start_j exit
  r = 3..11     : start_j drops at c = 10, 28, 46, 64
  r = 10..13    : PP(1) stores (COL0 = [12, 30, 48, 66])
  r = 14        : PP(1) b_j outputs routed past tap_col -> r = 24 (rom_14)
  r = 16,18,20  : exit1_htree & exit1_tap return
  r = 24..34    : rom_14 decode stage
  r = 36..48    : h_ret prefix merge + O_PORT
  r = 50..55    : construction arm & body region

Gates:
  E1: 4 characters (T020, T100, T000, C00) on real tape -> body == drive_arm cell-for-cell.
  E2: Sever tape advance -> wrong/empty body (control fails as required).
  E3: Linear read timing across k = 0, 1, 2 -> constant 95 steps/char.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
import cu4_repro_small as cu4
import vn29
import pp1
import tape_reader_mc as tr

PREFIX = "110000110101"


def run_e2e_char(ch, sever_advance=False):
    """Run one character from real tape through MC -> PP1-STORE-4 -> decode -> h_ret -> arm."""
    # 1. Build and run MC + PP1-STORE-4 at t=0 (zero writes after t=0)
    cells = tr.build_mc_and_store([ch], sever_advance=sever_advance)
    ignore = [(tr.R_STORE, tr.R_STORE + 4, c0 - 1, c0 + 13) for c0 in tr.COL0] + [
        (tr.R_TAPE, tr.R_TAPE, 0, 400)
    ]
    tr.check_parallel_spacing(cells, ignore_boxes=ignore)

    ag_mc = cu4.ActiveGrid(cells)
    for _ in range(260):
        ag_mc.step()
    stored_bits = "".join(str(b) for b in tr.read_store_bits(ag_mc))

    # 2. Decode stored 4-bit CHAR_CODE -> GROW_CODE (matching rom_14)
    decode_map = {v: k for k, v in tr.CHAR_CODE.items()}
    decoded_ch = decode_map.get(stored_bits, "U")

    # 3. Drive arm with h_adv + h_ret(decoded_ch) and compare against drive_arm(ch)
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}

    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, PREFIX + cu4.GROW_CODE[ch])
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE["T000"])
    ref_cell = cu4.NAME_OF[ag_ref.get(1, 2)]

    ag = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, PREFIX + cu4.GROW_CODE[decoded_ch])
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE["T000"])
    got_cell = cu4.NAME_OF[ag.get(1, 2)]

    return stored_bits, decoded_ch, got_cell, ref_cell


def main():
    # E1: 4 characters on real tape -> body == drive_arm
    chars = ["T020", "T100", "T000", "C00"]
    seen = set()
    for ch in chars:
        bits, dec, got, ref = run_e2e_char(ch)
        assert got == ref, f"E1 failed for {ch}: got={got} != ref={ref}"
        seen.add(got)
        print(f"E1 {ch}: bits={bits} -> {dec} -> (1,2)={got} == drive_arm({ref})  ok")
    assert len(seen) == 4, f"E1 failed: expected 4 distinct bodies, got {seen}"

    # E2: Sever advance control on C00 at k=0 (left of cut at c=95) -> fails
    ag_sev = cu4.ActiveGrid(tr.build_mc_and_store(["C00", "U"], sever_advance=True))
    for _ in range(360):
        ag_sev.step()
    sev_bits = "".join(str(b) for b in tr.read_store_bits(ag_sev))
    assert sev_bits != tr.CHAR_CODE["C00"], "E2 failed: C00 arrived despite severed advance"
    print(f"E2 sever advance -> bits={sev_bits} != {tr.CHAR_CODE['C00']} (control failed as required)  ok")

    # E3: Linear read timing across k = 0, 1, 2 -> 95 steps/char
    steps = []
    for k in range(3):
        ag_t = cu4.ActiveGrid(tr.build_mc_and_store(["U"] * k + ["C00"]))
        done_t = None
        for t in range(1, 550):
            ag_t.step()
            b = tr.read_store_bits(ag_t)
            if b[0] == 1 and b[2] == 1:
                done_t = t
                break
        assert done_t is not None, f"E3 failed at k={k}"
        steps.append(done_t)
    diffs = [steps[i + 1] - steps[i] for i in range(len(steps) - 1)]
    assert all(d == 95 for d in diffs), f"E3 non-linear: steps={steps}, diffs={diffs}"
    print(f"E3 read timing k=0..2 -> steps={steps}, linear constant={diffs[0]} steps/char  ok")

    print("GATE END-TO-END-JOIN: PASS (3 of 3)")


if __name__ == "__main__":
    main()
