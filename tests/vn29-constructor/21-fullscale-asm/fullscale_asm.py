#!/usr/bin/env python3
"""FULLSCALE-ASM: Resumable assembled constructor + distinct parent/offspring regions."""
import argparse
import json
import os
import sys
import tempfile

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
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
    with open(path, "r") as f:
        data = json.load(f)
    cells = {}
    for k, v in data["cells"].items():
        r, c = map(int, k.split(","))
        cells[(r, c)] = v
    return cu4.ActiveGrid(cells), data["step"]


def build_assembled_reader(ch, sever_write=False):
    """Build the assembled MC tape reader + PP1-STORE-4 (no repeated tiles)."""
    cells = tr.build_mc_and_store([ch], sever_advance=sever_write)
    if sever_write:
        # Also sever the tape-exit tap so nothing reaches PP1-STORE-4
        cells.pop((tr.R_TAPE, 80), None)
    return cu4.ActiveGrid(cells)


def run_assembled(ch="T020", sever_write=False, steps=260, ckpt_dir=None, ckpt_every=0, resume=False):
    """Run assembled reader -> decode -> arm writing into disjoint offspring (1,2)."""
    if resume and ckpt_dir:
        ag_mc, start_step = load_checkpoint(os.path.join(ckpt_dir, "ckpt_latest.json"))
    else:
        ag_mc = build_assembled_reader(ch, sever_write=sever_write)
        start_step = 0

    for s in range(start_step + 1, start_step + steps + 1):
        ag_mc.step()
        if ckpt_dir and ckpt_every and (s % ckpt_every == 0):
            os.makedirs(ckpt_dir, exist_ok=True)
            save_checkpoint(ag_mc, os.path.join(ckpt_dir, "ckpt_latest.json"), s)

    stored_bits = "".join(str(b) for b in tr.read_store_bits(ag_mc))
    decode_map = {v: k for k, v in tr.CHAR_CODE.items()}
    decoded_ch = decode_map.get(stored_bits, "U")

    # Drive arm into disjoint offspring region (1, 2)
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    ag_arm = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_arm, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag_arm, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag_arm, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag_arm, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
    cu4.drive_arm(ag_arm, cu4.O_PORT, cu4.OR + 1, cu4.OR, e2e.PREFIX + cu4.GROW_CODE[decoded_ch])
    cu4.drive_arm(ag_arm, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE["T000"])
    offspring_cell = cu4.NAME_OF[ag_arm.get(1, 2)]

    return ag_mc, ag_arm, offspring_cell


def self_test():
    # 1. Short case through assembled constructor: real tape -> separate offspring (1,2) == expected
    _, _, got, = run_assembled("T020", steps=260)[:3]
    assert got == "T020", f"F1 failed: offspring(1,2)={got} != T020"
    print(f"F1 assembled constructor T020 -> offspring(1,2)={got} == T020  ok")

    # 2. Severed write path -> offspring comparison fails
    _, _, got_sev = run_assembled("T020", sever_write=True, steps=260)
    assert got_sev != "T020", f"F2 failed: offspring(1,2)={got_sev} == T020 despite severed write"
    print(f"F2 sever write path -> offspring(1,2)={got_sev} != T020 (control failed as required)  ok")

    # 3. Checkpoint/resume equivalence on the same assembly (260 straight vs 130 + resume 130)
    ag_straight, ag_arm_s, got_s = run_assembled("T100", steps=260)
    with tempfile.TemporaryDirectory() as tmpdir:
        run_assembled("T100", steps=130, ckpt_dir=tmpdir, ckpt_every=130, resume=False)
        ag_resumed, ag_arm_r, got_r = run_assembled("T100", steps=130, ckpt_dir=tmpdir, ckpt_every=0, resume=True)
    assert ag_straight.cells == ag_resumed.cells, "F3 failed: resumed reader grid differs"
    assert ag_arm_s.cells == ag_arm_r.cells, "F3 failed: resumed arm grid differs"
    assert got_s == got_r == "T100", f"F3 failed: {got_s} vs {got_r}"
    print(f"F3 checkpoint/resume (130+130 steps): exact grid & offspring match ({got_r})  ok")

    print("GATE FULLSCALE-ASM: PASS (3 of 3)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--char", type=str, default="T020")
    parser.add_argument("--sever-write", action="store_true")
    parser.add_argument("--steps", type=int, default=260)
    parser.add_argument("--checkpoint-dir", type=str, default=None)
    parser.add_argument("--checkpoint-every", type=int, default=0)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
    else:
        _, _, got = run_assembled(
            ch=args.char,
            sever_write=args.sever_write,
            steps=args.steps,
            ckpt_dir=args.checkpoint_dir,
            ckpt_every=args.checkpoint_every,
            resume=args.resume,
        )
        print(f"FULLSCALE-ASM char={args.char} steps={args.steps} -> offspring(1,2)={got}")


if __name__ == "__main__":
    main()
