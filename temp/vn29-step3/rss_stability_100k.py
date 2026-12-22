#!/usr/bin/env python3
"""100,000-step RSS stability check on run_fullscale.build_grid(attach_tape=True)."""
import os
import resource
import sys
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, REPO)
import run_fullscale as rf


def main():
    ag = rf.build_grid(attach_tape=True)
    t0 = time.perf_counter()
    for s in range(1, 100001):
        ag.step()
        if s % 25000 == 0:
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
            dt = time.perf_counter() - t0
            print(
                f"step={s} dt={dt:.2f}s rate={dt * 1e6 / s:.2f}us/step "
                f"rss={rss:.1f}MB active={len(ag.active)}",
                flush=True,
            )


if __name__ == "__main__":
    main()
