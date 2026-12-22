#!/usr/bin/env python3
"""Profile rbr.build_routed (50 chars, 200 steps) to measure per-candidate step overhead."""
import cProfile
import os
import pstats
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
import cu4_repro_small as cu4
import reader_b3_routed as rbr


def main():
    prog = (["T030", "T020", "T100", "T000"] * 13)[:50]
    ag = cu4.ActiveGrid(rbr.build_routed(prog, attach_readout=False))
    pr = cProfile.Profile()
    pr.enable()
    for _ in range(200):
        ag.step()
    pr.disable()
    pstats.Stats(pr).sort_stats("tottime").print_stats(10)


if __name__ == "__main__":
    main()
