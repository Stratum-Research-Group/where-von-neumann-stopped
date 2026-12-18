#!/usr/bin/env python3
"""Measure one layout of fullscale_asm.build_single_grid and print a single JSON record.

Used to keep BOTH layouts on the record (see LAYOUT-RECORD.md): run it before and after a layout change.
usage: python3 measure_layout.py [LABEL]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fullscale_asm as fa
import cu4_repro_small as cu4

STEPS = 900


def measure(ch):
    ag = fa.build_single_grid(ch, sever_write=False)
    cells_t0 = len(ag.cells)
    first = {}
    peak, peak_t = 0, 0
    for t in range(1, STEPS + 1):
        ag.step()
        n = len(ag.active)
        if n > peak:
            peak, peak_t = n, t
        for pos in ((fa.ARM_R - 1, fa.ARM_C), (fa.ARM_R - 1, fa.ARM_C + 1)):
            if pos not in first and cu4.NAME_OF.get(ag.get(*pos), "U") != "U":
                first[pos] = t
    head = (cu4.NAME_OF[ag.get(fa.ARM_R - 1, fa.ARM_C)], cu4.NAME_OF[ag.get(fa.ARM_R - 1, fa.ARM_C + 1)])
    return {
        "char": ch,
        "cells_t0": cells_t0,
        "cells_after": len(ag.cells),
        "head_cells": list(head),
        "first_head_tick": [first.get((fa.ARM_R - 1, fa.ARM_C)), first.get((fa.ARM_R - 1, fa.ARM_C + 1))],
        "peak_active": peak,
        "peak_active_tick": peak_t,
        "active_at_end": len(ag.active),
    }


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "unlabelled"
    rec = {"layout": label, "steps": STEPS, "T030": measure("T030"), "T020": measure("T020")}
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
