#!/usr/bin/env python3
"""TAPE-AT-LENGTH: 64-character tape-at-length test (n=64, c=0..6065).

Prediction before run:
  Character n (1-indexed, k = n-1) completes at step 217 + 95*(n - 1).
  For n = 64 (k = 63): predicted step = 217 + 95 * 63 = 6202.
"""
import os
import sys
import time

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
import cu4_repro_small as cu4
import tape_reader_mc as tr


def main():
    n = 64
    k = n - 1
    predicted = 217 + 95 * k  # 6202

    t0 = time.time()
    tape = ["U"] * k + ["C00"]
    cells = tr.build_mc_and_store(tape)
    ignore = [(tr.R_STORE, tr.R_STORE + 4, c0 - 1, c0 + 13) for c0 in tr.COL0] + [
        (tr.R_TAPE, tr.R_TAPE, 0, 80 + 95 * k + 10)
    ]
    tr.check_parallel_spacing(cells, ignore_boxes=ignore)
    t_build = time.time() - t0
    print(f"n={n} build+static_checks: {len(cells)} cells in {t_build:.3f}s  ok")

    t1 = time.time()
    ag = cu4.ActiveGrid(cells)
    done_t = None
    for t in range(1, predicted + 50):
        ag.step()
        b = tr.read_store_bits(ag)
        if b[0] == 1 and b[2] == 1:
            done_t = t
            break
    t_sim = time.time() - t1
    assert done_t == predicted, f"Drift! measured={done_t} != predicted={predicted} (residual={done_t - predicted})"
    print(f"n={n} (k={k}): measured={done_t} == predicted={predicted} (residual=0) in {t_sim:.2f}s  ok")
    print("GATE TAPE-AT-LENGTH: PASS (1 of 1)")


if __name__ == "__main__":
    main()
