#!/usr/bin/env python3
"""RESUMABLE-HARNESS: checkpoint/resume equivalence, incremental log, and corrupted-ckpt control."""
import os
import sys
import tempfile

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def make_grid():
    g = vn29.Grid()
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(r, c, S[st])
    g.set(0, -1, S["T001"])
    return g


def save_ckpt(path, step, g):
    data = bytearray(step.to_bytes(8, "little"))
    items = sorted(g.cells.items())
    data.extend(len(items).to_bytes(8, "little"))
    for (r, c), st in items:
        data.extend(r.to_bytes(4, "little", signed=True))
        data.extend(c.to_bytes(4, "little", signed=True))
        data.append(st)
    with open(path, "wb") as f:
        f.write(data)


def load_ckpt(path):
    with open(path, "rb") as f:
        raw = f.read()
    if len(raw) < 16:
        raise ValueError("Truncated checkpoint header")
    step = int.from_bytes(raw[:8], "little")
    n = int.from_bytes(raw[8:16], "little")
    if len(raw) != 16 + 9 * n:
        raise ValueError(f"Corrupted checkpoint: expected {16 + 9 * n} bytes, got {len(raw)}")
    g = vn29.Grid()
    for i in range(n):
        off = 16 + 9 * i
        r = int.from_bytes(raw[off:off + 4], "little", signed=True)
        c = int.from_bytes(raw[off + 4:off + 8], "little", signed=True)
        g.set(r, c, raw[off + 8])
    return step, g


def main():
    with tempfile.TemporaryDirectory() as tmp:
        # RH-0: uninterrupted 20 steps vs 10 + resume 10 -> identical grids at every step
        g_full = make_grid()
        full_snaps = []
        for _ in range(20):
            g_full.step()
            full_snaps.append(dict(g_full.cells))

        g_part = make_grid()
        log_path = os.path.join(tmp, "metrics.jsonl")
        part_snaps = []
        with open(log_path, "w") as lf:
            for t in range(1, 11):
                g_part.step()
                part_snaps.append(dict(g_part.cells))
                lf.write(f'{{"step":{t},"cells":{len(g_part.cells)}}}\n')
                lf.flush()
        ckpt_path = os.path.join(tmp, "ckpt_10.bin")
        save_ckpt(ckpt_path, 10, g_part)

        s_res, g_res = load_ckpt(ckpt_path)
        assert s_res == 10
        with open(log_path, "a") as lf:
            for t in range(11, 21):
                g_res.step()
                part_snaps.append(dict(g_res.cells))
                lf.write(f'{{"step":{t},"cells":{len(g_res.cells)}}}\n')
                lf.flush()

        assert full_snaps == part_snaps, "RH-0 resume mismatch"
        print("RH-0 checkpoint/resume: 20/20 steps identical  ok")

        # RH-1: incremental instrumentation has all 20 lines
        with open(log_path) as lf:
            lines = lf.readlines()
        assert len(lines) == 20, f"RH-1 log lines={len(lines)}"
        print("RH-1 incremental instrumentation: 20/20 lines flushed  ok")

        # RH-2: corrupted checkpoint must fail
        bad_path = os.path.join(tmp, "bad.bin")
        with open(ckpt_path, "rb") as f:
            raw = f.read()
        with open(bad_path, "wb") as f:
            f.write(raw[:-3])
        try:
            load_ckpt(bad_path)
            raise AssertionError("RH-2 corrupted checkpoint did not fail")
        except ValueError:
            pass
        print("RH-2 corrupted checkpoint control: rejected with ValueError  ok")
    print("GATE RESUMABLE-HARNESS: PASS (3 of 3)")


if __name__ == "__main__":
    main()
