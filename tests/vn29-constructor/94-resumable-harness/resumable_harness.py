#!/usr/bin/env python3
"""RESUMABLE-HARNESS: checkpoint/resume equivalence, incremental log, and corrupted-ckpt control."""
import os
import resource
import sys
import tempfile
import time

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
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

        # RH-3: reduced-scale smoke test + wall-clock & memory projection
        g_smoke = vn29.Grid()
        for k in range(10):
            base_c = k * 6
            for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
                g_smoke.set(r, base_c + c, S[st])
            g_smoke.set(0, base_c - 1, S["T001"])
        smoke_steps = 200
        t0 = time.perf_counter()
        cell_steps = 0
        for _ in range(smoke_steps):
            g_smoke.step()
            cell_steps += len(g_smoke.cells)
        elapsed = time.perf_counter() - t0
        cps = cell_steps / elapsed
        live_cells = len(g_smoke.cells)
        rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        bytes_per_cell = (rss_kb * 1024) / max(live_cells, 1)

        target_cells = 6300
        target_steps = 30000
        proj_wall_s = (target_cells * target_steps) / cps
        proj_mem_mb = (target_cells * bytes_per_cell) / (1024 * 1024)
        full_cell_steps = 4.0e14
        full_wall_years = (full_cell_steps / cps) / (3600 * 24 * 365.25)
        assert cps > 0 and proj_wall_s > 0 and proj_mem_mb > 0 and full_wall_years > 0
        print(
            f"RH-3 smoke projection: {cell_steps} cell-steps in {elapsed:.3f}s "
            f"({cps:,.0f} cell-steps/s, {live_cells} live cells, {rss_kb/1024:.1f} MB RSS) -> "
            f"projected {target_cells}x{target_steps}: {proj_wall_s/3600:.2f}h wall, {proj_mem_mb:.1f} MB RSS; "
            f"4.0e14 cell-steps: {full_wall_years:.1f} years  ok"
        )
    print("START_CMD: python3 tests/vn29-constructor/94-resumable-harness/resumable_harness.py")
    print("GATE RESUMABLE-HARNESS: PASS (4 of 4)")


if __name__ == "__main__":
    main()
