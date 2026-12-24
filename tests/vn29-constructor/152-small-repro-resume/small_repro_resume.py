#!/usr/bin/env python3
"""SMALL-REPRO-RESUME: Disjoint offspring write + checkpoint/resume equivalence gate.

Checks:
  S1: Disjoint offspring write region ((1,2) on arm grid, separate from parent tape on R_TAPE=-10)
      matches expected output for T020 and T100; severed advance fails.
  S2: Same small case run straight through vs stopped, checkpointed, and resumed ->
      final grid and offspring match cell-for-cell.
"""
import argparse
import json
import os
import sys
import tempfile

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(3, os.path.join(REPO, "tests", "vn29-constructor", "150-end-to-end-join"))
import cu4_repro_small as cu4
import tape_reader_mc as tr
import end_to_end_join as e2e


def save_checkpoint(ag, path, step):
    data = {
        "step": step,
        "cells": {f"{r},{c}": int(v) for (r, c), v in ag.cells.items()},
    }
    with open(path, "w") as f:
        json.dump(data, f)


def load_checkpoint(path):
    with open(path) as f:
        data = json.load(f)
    cells = {}
    for k, v in data["cells"].items():
        r, c = map(int, k.split(","))
        cells[(r, c)] = v
    return cu4.ActiveGrid(cells), data["step"]


def run_arm_with_checkpoints(decoded_ch, total_steps=0, ckpt_dir=None, ckpt_every=0, resume=False):
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    if resume and ckpt_dir:
        ckpt_path = os.path.join(ckpt_dir, "ckpt_latest.json")
        ag, start_step = load_checkpoint(ckpt_path)
    else:
        ag = cu4.ActiveGrid(dict(origin_tip))
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, e2e.PREFIX + cu4.GROW_CODE[decoded_ch])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE["T000"])
        start_step = 0

    for s in range(start_step + 1, start_step + total_steps + 1):
        ag.step()
        if ckpt_dir and ckpt_every and (s % ckpt_every == 0):
            os.makedirs(ckpt_dir, exist_ok=True)
            save_checkpoint(ag, os.path.join(ckpt_dir, "ckpt_latest.json"), s)
    return ag


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=40)
    parser.add_argument("--checkpoint-dir", type=str, default=None)
    parser.add_argument("--checkpoint-every", type=int, default=0)
    parser.add_argument("--resume", action="store_true")
    args, _ = parser.parse_known_args()

    # S1: Disjoint offspring write region + severed advance control
    for ch in ("T020", "T100"):
        bits, dec, got, ref = e2e.run_e2e_char(ch)
        assert got == ref, f"S1 failed for {ch}: {got} != {ref}"
        print(f"S1 {ch}: parent_tape(r=-10) -> offspring(1,2)={got} == {ref}  ok")

    ag_sev = cu4.ActiveGrid(tr.build_mc_and_store(["T020", "U"], sever_advance=True))
    for _ in range(360):
        ag_sev.step()
    sev_bits = "".join(str(b) for b in tr.read_store_bits(ag_sev))
    assert sev_bits != tr.CHAR_CODE["T020"], "S1 sever control failed"
    print(f"S1 sever advance -> bits={sev_bits} != {tr.CHAR_CODE['T020']} (control failed as required)  ok")

    # S2: Straight-through vs stopped + checkpointed + resumed
    ag_straight = run_arm_with_checkpoints("T020", total_steps=40)
    with tempfile.TemporaryDirectory() as tmpdir:
        run_arm_with_checkpoints("T020", total_steps=20, ckpt_dir=tmpdir, ckpt_every=20, resume=False)
        ag_resumed = run_arm_with_checkpoints("T020", total_steps=20, ckpt_dir=tmpdir, ckpt_every=0, resume=True)
    assert ag_straight.cells == ag_resumed.cells, "S2 failed: resumed grid differs from straight-through"
    assert cu4.NAME_OF[ag_straight.get(1, 2)] == cu4.NAME_OF[ag_resumed.get(1, 2)] == "T020"
    print(f"S2 straight-through vs checkpoint/resume (20+20 steps): exact grid match ({len(ag_straight.cells)} cells)  ok")

    print("GATE SMALL-REPRO-RESUME: PASS (2 of 2)")


if __name__ == "__main__":
    main()
