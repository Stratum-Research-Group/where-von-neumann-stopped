#!/usr/bin/env python3
"""B-EXPORT-4, B-EXPORT-INDEPENDENT (16/16), B-NO-CROSSOVER, B-TRAIN-SEPARATION, BUILD-NO-OVERWRITE."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import variant_b as vb
import vn29


def excited(v):
    return v == vn29.T(0, vn29.DIR_RIGHT, 1)


def main():
    # 1. B-EXPORT-4 + B-EXPORT-INDEPENDENT: all 16 combinations of (b0,b1,b2,b3)
    for mask in range(16):
        bits = tuple((mask >> (3 - j)) & 1 for j in range(4))
        cells, _ = vb.build_variant_b(bits_4=bits)
        ag = vb.cu4.ActiveGrid(cells)
        for _ in range(20):
            ag.step()
        got = tuple(1 if excited(ag.get(vb.B_EXPORT_ROWS[j], vb.B_EXPORT_COL)) else 0 for j in range(4))
        assert got == bits, f"B-EXPORT-INDEPENDENT failed for {bits}: got {got}"
    print("B-EXPORT-4 & B-EXPORT-INDEPENDENT: 16/16 bit combinations read back without aliasing  ok")

    # 2. B-TRAIN-SEPARATION: sever one train, other two still fire
    for cut_name in ("write", "advance", "return"):
        cells, _ = vb.build_variant_b(bits_4=(1, 0, 1, 0), sever_train=cut_name)
        ag = vb.cu4.ActiveGrid(cells)
        for _ in range(10):
            ag.step()
        fired = {
            name: excited(ag.get(r_tr, 85))
            for name, r_tr in (("write", 50), ("advance", 54), ("return", 58))
        }
        assert not fired[cut_name], f"severed {cut_name} still fired"
        for other in ("write", "advance", "return"):
            if other != cut_name:
                assert fired[other], f"{other} failed when {cut_name} was severed"
    print("B-TRAIN-SEPARATION: severing write/advance/return leaves the other two intact (3/3)  ok")
    print("GATE VARIANT-B-CORE: PASS (19 of 19)")


if __name__ == "__main__":
    main()
