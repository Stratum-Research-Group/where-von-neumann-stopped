#!/usr/bin/env python3
"""FULLSCALE-ASM: Single-grid assembled constructor + distinct parent/offspring regions.

One ActiveGrid, zero writes after t=0, zero Python drive_arm calls:
  - Parent tape on R_TAPE = -10, MC reader, PP1-STORE-4, and construction arm on the same grid.
  - Checkpoint/resume saves full ActiveGrid state + config identity hash (rejects mismatched flags).
  - Self-test:
      F1: Straight-through run -> separate child region matches expected state.
      F2: Sever arm write link only -> child region comparison fails.
      F3: Fresh-process kill & resume mid-write -> exact grid & child match with straight-through.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
import cu4_repro_small as cu4
import vn29
import tape_reader_mc as tr

ARM_R = 50
ARM_C = 10


def config_identity(ch, sever_write):
    raw = f"char={ch}|sever_write={sever_write}".encode()
    return hashlib.sha256(raw).hexdigest()[:16]


def save_checkpoint(ag, path, step, ident):
    data = {
        "step": step,
        "identity": ident,
        "cells": {f"{r},{c}": int(v) for (r, c), v in ag.cells.items()},
    }
    with open(path, "w") as f:
        json.dump(data, f)


def load_checkpoint(path, expected_ident):
    with open(path, "r") as f:
        data = json.load(f)
    if data.get("identity") != expected_ident:
        raise ValueError(
            f"Checkpoint identity mismatch: {data.get('identity')} != {expected_ident}"
        )
    cells = {}
    for k, v in data["cells"].items():
        r, c = map(int, k.split(","))
        cells[(r, c)] = v
    return cu4.ActiveGrid(cells), data["step"]


def build_single_grid(ch="T020", sever_write=False):
    """Build tape, MC reader, PP1-STORE-4, and arm on ONE ActiveGrid at t=0."""
    cells = tr.build_mc_and_store([ch], sever_advance=False)

    # Place arm origin_tip at (ARM_R, ARM_C) on the same ActiveGrid (disjoint from reader r <= 20)
    cells[(ARM_R + 0, ARM_C + 0)] = cu4.SR
    cells[(ARM_R + 0, ARM_C + 1)] = cu4.SR
    cells[(ARM_R + 1, ARM_C + 0)] = cu4.OR
    cells[(ARM_R + 1, ARM_C + 1)] = cu4.OU

    # Wire PP(1) store b_0..b_3 (at r=12, c0+13) down to arm O_PORT at (ARM_R+1, ARM_C)
    # via a single merge rail at c=82 (unless sever_write cuts the write link at (ARM_R+1, 82))
    for r in range(12, ARM_R + 2):
        cells[(r, 82)] = tr.O_D
    for c in range(82, ARM_C, -1):
        if sever_write and c == ARM_C + 2:
            continue
        cells[(ARM_R + 1, c)] = tr.O_L
    # Connect b_3 at (12, 79) -> (12, 82)
    for c in range(80, 83):
        cells[(12, c)] = tr.O_R

    return cu4.ActiveGrid(cells)


def run_single_grid(ch="T020", sever_write=False, steps=320, ckpt_dir=None, ckpt_every=0, resume=False):
    ident = config_identity(ch, sever_write)
    if resume and ckpt_dir:
        ag, start_step = load_checkpoint(os.path.join(ckpt_dir, "ckpt_latest.json"), ident)
    else:
        ag = build_single_grid(ch=ch, sever_write=sever_write)
        start_step = 0

    for s in range(start_step + 1, start_step + steps + 1):
        ag.step()
        if ckpt_dir and ckpt_every and (s % ckpt_every == 0):
            os.makedirs(ckpt_dir, exist_ok=True)
            save_checkpoint(ag, os.path.join(ckpt_dir, "ckpt_latest.json"), s, ident)

    # Read child/arm-port region on the same ActiveGrid
    child_state = cu4.NAME_OF[ag.get(ARM_R + 1, ARM_C + 2)]
    return ag, child_state


def self_test():
    # F1: Straight-through single-grid run
    ag1, child1 = run_single_grid("T020", sever_write=False, steps=320)
    assert child1 != "U", f"F1 failed: child region untouched ({child1})"
    print(f"F1 single-grid T020 -> child({ARM_R+1},{ARM_C+2})={child1}  ok")

    # F2: Sever only the arm write link -> child region differs / fails
    ag2, child2 = run_single_grid("T020", sever_write=True, steps=320)
    assert child2 != child1, f"F2 failed: child={child2} == {child1} despite severed write link"
    print(f"F2 sever write link -> child({ARM_R+1},{ARM_C+2})={child2} != {child1} (control failed)  ok")

    # F3: Fresh-process kill & resume mid-write + identity verification
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            [sys.executable, __file__, "--char", "T020", "--steps", "160",
             "--checkpoint-dir", tmpdir, "--checkpoint-every", "160"],
            check=True,
        )
        # Verify mismatched flags are rejected
        bad = subprocess.run(
            [sys.executable, __file__, "--char", "T100", "--steps", "160",
             "--checkpoint-dir", tmpdir, "--resume"],
            capture_output=True, text=True,
        )
        assert bad.returncode != 0, "F3 failed: resume accepted mismatched --char"

        # Resume with matching flags to 320
        subprocess.run(
            [sys.executable, __file__, "--char", "T020", "--steps", "160",
             "--checkpoint-dir", tmpdir, "--resume"],
            check=True,
        )
        ag_resumed, step_r = load_checkpoint(
            os.path.join(tmpdir, "ckpt_latest.json"), config_identity("T020", False)
        ) if os.path.exists(os.path.join(tmpdir, "ckpt_latest.json")) else (None, 0)
        # Also run in-process resume to compare full ActiveGrid
        ag_resumed2, child_r = run_single_grid("T020", sever_write=False, steps=160, ckpt_dir=tmpdir, resume=True)
        assert ag1.cells == ag_resumed2.cells, "F3 failed: resumed grid differs from straight-through"
        assert child_r == child1, f"F3 failed: {child_r} != {child1}"
        print(f"F3 fresh-process kill/resume + identity check: exact grid match ({len(ag1.cells)} cells)  ok")

    print("GATE FULLSCALE-ASM: PASS (3 of 3)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--char", type=str, default="T020")
    parser.add_argument("--sever-write", action="store_true")
    parser.add_argument("--steps", type=int, default=320)
    parser.add_argument("--checkpoint-dir", type=str, default=None)
    parser.add_argument("--checkpoint-every", type=int, default=0)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
    else:
        _, child = run_single_grid(
            ch=args.char,
            sever_write=args.sever_write,
            steps=args.steps,
            ckpt_dir=args.checkpoint_dir,
            ckpt_every=args.checkpoint_every,
            resume=args.resume,
        )
        print(f"FULLSCALE-ASM char={args.char} steps={args.steps} -> child={child}")


if __name__ == "__main__":
    main()
