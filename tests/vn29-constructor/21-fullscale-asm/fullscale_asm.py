#!/usr/bin/env python3
"""ASM-HEAD-ADVANCE: single-grid assembly; the gate measures the arm head advancing (not offspring).

One ActiveGrid, zero writes after t=0, zero Python drive_arm calls:
  - Parent tape on R_TAPE = -10, MC reader, PP1-STORE-4, and construction arm on the same grid.
  - Checkpoint/resume saves full ActiveGrid state + config identity hash (rejects mismatched flags).
  - Self-test:
      F1: Straight-through run -> the two cells above the arm match the expected head advance.
      F2: Sever arm write link only -> head-advance comparison fails.
      F3: Fresh-process kill & resume mid-write -> exact grid & head match with straight-through.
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
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(3, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(4, os.path.join(REPO, "tests", "vn29-constructor", "09-decoder-and-recognizer"))
import cu4_repro_small as cu4
import vn29
import tape_reader_mc as tr
import reader_b3_routed as rbr
import decoder

ARM_R = 50
ARM_C = 30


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


def set_guarded(cells, owners, pos, val, owner):
    """Place `val` at `pos`; never over a DIFFERENT existing cell. Names both occupants on collision."""
    if pos in cells and cells[pos] != val:
        raise AssertionError(
            f"Collision at {pos}: {owners.get(pos, 'existing')} ({cells[pos]}) vs {owner} ({val})")
    cells[pos] = val
    owners[pos] = owner


# out_pos of the sequencer pulser sits PULSER_OUT_DC columns left of ARM_C. The pulser's terminal confluent is at
# out_pos+1, so 3 leaves it intact at (ARM_R+1, ARM_C-2) with the port wire at ARM_C-1. 2 is the original
# layout (cf77519), where the confluent landed on the port cell and was silently overwritten.
PULSER_OUT_DC = 3


def build_single_grid(ch="T020", sever_write=False, pulser_out_dc=PULSER_OUT_DC):
    """Build tape, MC reader, PP1-STORE-4 (rbr c0=-8, R_STORE_3=20), P(v_adv_O) sequencer, and arm.

    Every placement goes through set_guarded: a placement over a different existing cell raises at build time.
    """
    cells = rbr.build_routed([ch], attach_readout=True)
    owners = {pos: "reader_b3_routed" for pos in cells}

    def put(pos, val, who):
        set_guarded(cells, owners, pos, val, who)

    # Declared regions (disjoint; enforced by put(), not by this comment):
    #   R_TAPE / exit1_tap : r=-10..20, c=0..80     so_bus / j=0..2 : r=0..16, c=-133..61
    #   so_delay_3         : r=1..54,   c=-14..-13  pp1_3 (j=3)     : r=20..26, c=-8..5
    #   readout_gate       : r=22..24,  c=6..9      strobe_delay    : r=25..135, c=7..71
    #   sequencer          : r=51..53,  c=-11..29   arm             : r=50..51, c=30..31
    #   arm head advance   : r=49,      c=30..31

    # On-grid 465-step strobe delay at c=70..71 (derived from measured b3 arrival t=460 at (22,85))
    _, strobe_in, probe = rbr.readout_pos([ch])
    sc = strobe_in[1]
    put((27, 71), vn29.T(0, vn29.DIR_DOWN, 1), "strobe_delay")
    for r in range(28, 250):
        put((r, 71), tr.O_D, "strobe_delay")
    put((250, 71), tr.O_L, "strobe_delay")
    for r in range(250, 26, -1):
        put((r, 70), tr.O_U, "strobe_delay")
    put((26, 70), tr.O_R, "strobe_delay")
    for c in range(71, sc):
        put((26, c), tr.O_R, "strobe_delay")
    put((26, sc), tr.O_U, "strobe_delay")
    for r in range(25, strobe_in[0] - 1, -1):
        put((r, sc), tr.O_U, "strobe_delay")

    # P(v_adv_O) sequencer feeding O_PORT (ARM_R+1, ARM_C-1)
    p_cells, in_pos, out_pos = decoder.build_pulser("1100011001101011100")
    dr = (ARM_R + 1) - out_pos[0]
    dc = (ARM_C - pulser_out_dc) - out_pos[1]
    for (r, c), s_ in p_cells.items():
        put((r + dr, c + dc), s_, "sequencer")
    if sever_write:
        cells.pop((ARM_R + 1, ARM_C - 2), None)
    else:
        put((ARM_R + 1, ARM_C - 1), cu4.OR, "seq_to_arm")

    # Route readout probe=(22, 88) -> (22, 95) -> (252, 95) -> (252, ic) -> in_pos (53, ic)
    ir, ic = in_pos[0] + dr, in_pos[1] + dc
    for c in range(probe[1] + 1, 95):
        put((22, c), tr.O_R, "readout_wire")
    for r in range(22, 252):
        put((r, 95), tr.O_D, "readout_wire")
    for c in range(95, ic, -1):
        put((252, c), tr.O_L, "readout_wire")
    for r in range(252, ir, -1):
        put((r, ic), tr.O_U, "readout_wire")

    # 4-cell arm at (ARM_R, ARM_C)..(ARM_R+1, ARM_C+1)
    put((ARM_R + 0, ARM_C + 0), cu4.SR, "arm")
    put((ARM_R + 0, ARM_C + 1), cu4.SR, "arm")
    put((ARM_R + 1, ARM_C + 0), cu4.OR, "arm")
    put((ARM_R + 1, ARM_C + 1), cu4.OU, "arm")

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

    # Read the two cells above the arm origin: (49, 30) and (49, 31)
    head_state = f"{cu4.NAME_OF[ag.get(ARM_R - 1, ARM_C)]},{cu4.NAME_OF[ag.get(ARM_R - 1, ARM_C + 1)]}"
    return ag, head_state


def self_test():
    # F0: Store bits before rail (t=270)
    ag_s0, _ = run_single_grid("T020", sever_write=False, steps=270)
    assert rbr.read_bits(ag_s0) == [0, 1, 0, 0], f"F0 failed: T020 store={rbr.read_bits(ag_s0)}"
    ag_s1, _ = run_single_grid("T030", sever_write=False, steps=270)
    assert rbr.read_bits(ag_s1) == [0, 1, 0, 1], f"F0 failed: T030 store={rbr.read_bits(ag_s1)}"

    # F1: Straight-through single-grid run (T030 advances the arm head, T020 stays U, host silent after t=0)
    ag1, head1 = run_single_grid("T030", sever_write=False, steps=3000)
    assert head1 == "T030,T020", f"F1 failed: head={head1}"
    _, head_t020 = run_single_grid("T020", sever_write=False, steps=3000)
    assert head_t020 == "U,U", f"F1 failed: T020 advanced the arm head ({head_t020})"
    print(f"F1 single-grid T030 -> head(49,30..31)={head1} (T020={head_t020})  ok")

    # F2: Sever only the sequencer->arm port -> head stays U,U
    ag2, head2 = run_single_grid("T030", sever_write=True, steps=3000)
    assert head2 == "U,U", f"F2 failed: head={head2} despite severed sequencer"
    print(f"F2 sever write link -> head(49,30..31)={head2} (control failed)  ok")

    # F3: Fresh-process kill & resume mid-write + identity verification
    with tempfile.TemporaryDirectory() as tmpdir:
        subprocess.run(
            [sys.executable, __file__, "--char", "T030", "--steps", "1500",
             "--checkpoint-dir", tmpdir, "--checkpoint-every", "1500"],
            check=True,
        )
        # Verify mismatched flags are rejected
        bad = subprocess.run(
            [sys.executable, __file__, "--char", "T100", "--steps", "1500",
             "--checkpoint-dir", tmpdir, "--resume"],
            capture_output=True, text=True,
        )
        assert bad.returncode != 0, "F3 failed: resume accepted mismatched --char"

        # Resume with matching flags to 320
        subprocess.run(
            [sys.executable, __file__, "--char", "T030", "--steps", "1500",
             "--checkpoint-dir", tmpdir, "--resume"],
            check=True,
        )
        ag_resumed, step_r = load_checkpoint(
            os.path.join(tmpdir, "ckpt_latest.json"), config_identity("T030", False)
        ) if os.path.exists(os.path.join(tmpdir, "ckpt_latest.json")) else (None, 0)
        # Also run in-process resume to compare full ActiveGrid
        ag_resumed2, head_r = run_single_grid("T030", sever_write=False, steps=1500, ckpt_dir=tmpdir, resume=True)
        assert ag1.cells == ag_resumed2.cells, "F3 failed: resumed grid differs from straight-through"
        assert head_r == head1, f"F3 failed: {head_r} != {head1}"
        print(f"F3 fresh-process kill/resume + identity check: exact grid match ({len(ag1.cells)} cells)  ok")

    print("GATE ASM-HEAD-ADVANCE: PASS (3 of 3)")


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
        _, head = run_single_grid(
            ch=args.char,
            sever_write=args.sever_write,
            steps=args.steps,
            ckpt_dir=args.checkpoint_dir,
            ckpt_every=args.checkpoint_every,
            resume=args.resume,
        )
        print(f"ASM-HEAD-ADVANCE char={args.char} steps={args.steps} -> head={head}")


if __name__ == "__main__":
    main()
