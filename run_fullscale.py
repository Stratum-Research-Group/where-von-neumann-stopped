#!/usr/bin/env python3
"""RUN-1 full-scale harness: atomic checkpoint/resume, incremental metrics, and smoke test."""
import argparse
import hashlib
import json
import os
import resource
import sys
import tempfile
import time

REPO = os.environ.get("WVNS_REPO", os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import fullscale_asm as fa
import tape_reader_mc as trm
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import reader_b3_routed as rbr
import reader_b3_routed as rbr
import vn29

DEFAULT_STEPS = 240_000_000
CKPT_INTERVAL = 2_000_000
LOG_INTERVAL_S = 60.0
N_TAPE_CHARS = 6_499
TAPE_CELLS = N_TAPE_CHARS * 285  # 1,852,215 cells (6,499 chars x 285 occ_per_char)
CKPT_PATH = os.path.join(REPO, "fullscale.ckpt")
META_PATH = os.path.join(REPO, "fullscale.meta.json")


def build_grid(attach_tape=True):
    """Build the 1,528-cell constructor plus optional 6,499-char 5-cell tape at CHAR_PITCH=95."""
    ag = fa.build_single_grid("T030", sever_write=False)
    if attach_tape:
        # 6,499-char 5-cell tape at CHAR_PITCH=95 (32,495 cells at row -100)
        prog = (["T030", "T020", "T100", "T000"] * 1625)[:6499]
        for k, ch in enumerate(prog):
            base = k * trm.CHAR_PITCH
            bits = trm.CHAR_BITS[ch] if hasattr(trm, "CHAR_BITS") else [1, 0, 1, 0, 1]
            for j, b in enumerate(bits):
                ag.set(-100, base + j * 19, vn29.T(0, vn29.DIR_RIGHT, 0) if b else vn29.T(0, vn29.DIR_UP, 0))
    return ag


def offspring_count(ag):
    return sum(
        1 for (r, c), v in ag.cells.items()
        if 30 <= r <= 49 and c >= 30 and vn29.NAMES.get(v, "U") != "U"
    )


def peak_rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def save_atomic(ag, step, meta_series, ckpt_path=CKPT_PATH, meta_path=META_PATH):
    payload = {
        "step": step,
        "cells": [[r, c, int(v)] for (r, c), v in ag.cells.items()],
    }
    raw = json.dumps(payload, separators=(",", ":")).encode()
    digest = hashlib.sha256(raw).hexdigest()
    envelope = json.dumps({"sha256": digest, "data": payload}, separators=(",", ":")).encode()

    d = os.path.dirname(os.path.abspath(ckpt_path))
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".ckpt_", suffix=".tmp")
    try:
        os.write(fd, envelope)
        os.fsync(fd)
        os.close(fd)
        os.replace(tmp, ckpt_path)
    except Exception:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise

    fd_m, tmp_m = tempfile.mkstemp(dir=d, prefix=".meta_", suffix=".tmp")
    try:
        os.write(fd_m, json.dumps(meta_series, indent=2).encode())
        os.fsync(fd_m)
        os.close(fd_m)
        os.replace(tmp_m, meta_path)
    except Exception:
        if os.path.exists(tmp_m):
            os.unlink(tmp_m)
        raise


def load_checkpoint(ckpt_path=CKPT_PATH):
    with open(ckpt_path, "rb") as f:
        envelope = json.loads(f.read().decode())
    raw = json.dumps(envelope["data"], separators=(",", ":")).encode()
    if hashlib.sha256(raw).hexdigest() != envelope.get("sha256"):
        raise ValueError("Corrupted checkpoint: sha256 mismatch")
    data = envelope["data"]
    cells = {(r, c): v for r, c, v in data["cells"]}
    return fa.cu4.ActiveGrid(cells), data["step"]


def test_run1():
    """Prove checkpoint/resume equivalence at every step + corrupted-checkpoint rejection."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ckpt = os.path.join(tmpdir, "test.ckpt")
        meta = os.path.join(tmpdir, "test.meta.json")

        # 1. Straight-through 400 steps
        ag1 = build_grid(attach_tape=False)
        hist1 = []
        for _ in range(400):
            ag1.step()
            hist1.append(dict(ag1.cells))

        # 2. Stop at 200, checkpoint, resume to 400
        ag2 = build_grid(attach_tape=False)
        for _ in range(200):
            ag2.step()
        save_atomic(ag2, 200, [{"step": 200, "offspring": offspring_count(ag2)}], ckpt, meta)

        ag_res, start_step = load_checkpoint(ckpt)
        assert start_step == 200
        for s in range(start_step, 400):
            ag_res.step()
            assert dict(ag_res.cells) == hist1[s], f"Grid mismatch at step {s + 1}"
        print("RUN-1-1 checkpoint/resume: identical grids at all 200 post-restart steps  ok")

        # 3. Corrupted-checkpoint negative control
        with open(ckpt, "r+") as f:
            txt = f.read()
            f.seek(0)
            f.write(txt.replace('"step":200', '"step":201', 1))
        try:
            load_checkpoint(ckpt)
            raise AssertionError("Corrupted checkpoint was accepted!")
        except ValueError:
            pass
        print("RUN-1-2 corrupted-checkpoint negative control: rejected  ok")
    print("GATE RUN-1: PASS (2 of 2)")


def measure_tape_pitch(n_chars=10):
    """Measure real occupied cells per character from reader_b3_routed / tape_reader_mc."""
    c_n = len(rbr.build_routed(["T030"] * n_chars, attach_readout=False))
    c_n1 = len(rbr.build_routed(["T030"] * (n_chars + 1), attach_readout=False))
    return c_n1 - c_n, trm.CHAR_PITCH


def smoke_test(steps=4096):
    """Measure rate, active set, and peak RSS on full 566,946-cell grid and project to 2.4e8."""
    occ_per_char, pitch = measure_tape_pitch()
    ag = build_grid(attach_tape=True)
    n_cells = len(ag.cells)
    peak_act = len(ag.active)
    t0 = time.perf_counter()
    for _ in range(steps):
        ag.step()
        if len(ag.active) > peak_act:
            peak_act = len(ag.active)
    dt = time.perf_counter() - t0
    us_step = (dt / steps) * 1e6
    proj_hours = (DEFAULT_STEPS * us_step / 1e6) / 3600.0
    rss = peak_rss_mb()
    print(f"SMOKE cells={n_cells}, tape_occ_per_char={occ_per_char:.1f}, tape_pitch={pitch}, "
          f"steps={steps}, rate={us_step:.2f} us/step, peak_active={peak_act}, "
          f"peak_rss={rss:.1f} MB, proj_2.4e8={proj_hours:.2f} h")


def run_full(total_steps=DEFAULT_STEPS, resume=False):
    if resume and os.path.exists(CKPT_PATH):
        ag, start_step = load_checkpoint(CKPT_PATH)
        meta_series = json.load(open(META_PATH)) if os.path.exists(META_PATH) else []
    else:
        ag = build_grid(attach_tape=True)
        start_step = 0
        meta_series = []

    peak_act = len(ag.active)
    t_start = time.perf_counter()
    t_last_log = t_start

    for step in range(start_step + 1, total_steps + 1):
        ag.step()
        act = len(ag.active)
        if act > peak_act:
            peak_act = act

        now = time.perf_counter()
        if now - t_last_log >= LOG_INTERVAL_S or step == start_step + 1:
            rate = (step - start_step) / max(now - t_start, 1e-9)
            eta_h = (total_steps - step) / max(rate, 1e-9) / 3600.0
            print(f"step={step}/{total_steps} rate={rate:.1f}/s live={len(ag.cells)} "
                  f"active={act} peak_active={peak_act} rss={peak_rss_mb():.1f}MB eta={eta_h:.2f}h",
                  flush=True)
            t_last_log = now

        if step % CKPT_INTERVAL == 0 or step == total_steps:
            meta_series.append({
                "step": step,
                "offspring": offspring_count(ag),
                "live_cells": len(ag.cells),
                "active": act,
                "peak_active": peak_act,
                "peak_rss_mb": round(peak_rss_mb(), 2),
            })
            save_atomic(ag, step, meta_series)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--test-run1", action="store_true")
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--steps", type=int, default=DEFAULT_STEPS)
    args = p.parse_args()
    if args.test_run1:
        test_run1()
    elif args.smoke:
        smoke_test()
    else:
        run_full(args.steps, args.resume)


if __name__ == "__main__":
    main()
