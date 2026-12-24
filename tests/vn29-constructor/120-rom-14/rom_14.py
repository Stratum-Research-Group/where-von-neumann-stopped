#!/usr/bin/env python3
"""ROM-14: on-grid 29-state delay-line ROM emitting GROW_CODE pulse trains (no Python lookup after t=0)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def build_rom_grid(bits, flip_idx=None):
    """Build the quiescent delay-line ROM grid for `bits`."""
    g = vn29.Grid()
    n = len(bits)
    span = 2 * (n + 1) + 1
    for c in range(span):
        if c == 2 * n:
            g.set(0, c, S["T010"])  # route end-of-train only north to (-1, 2*n)
        elif c % 2 == 0:
            i = c // 2
            b = bits[i] if i < n else "0"
            if flip_idx is not None and i == flip_idx:
                b = "0" if b == "1" else "1"
            g.set(0, c, S["C00"] if b == "1" else S["T000"])
        else:
            g.set(0, c, S["T000"])
        g.set(1, c, S["T020"])
    g.set(-1, 2 * n, S["T010"])  # separate done line
    g.set(1, -1, S["T020"])
    g.set(0, -1, S["T001"])  # single trigger pulse
    return g, n, span


def run_rom_entry(bits, flip_idx=None):
    """Build a quiescent delay-line ROM for `bits` and trigger with 1 root pulse."""
    g, n, span = build_rom_grid(bits, flip_idx=flip_idx)

    out_col = -1
    train = []
    done_step = None
    for step in range(1, 3 * span + 11):
        g.step()
        st = vn29.NAMES[g.get(1, out_col)]
        if st in ("T021", "T020"):
            train.append("1" if st == "T021" else "0")
        if done_step is None and vn29.NAMES[g.get(-1, 2 * n)] == "T011":
            done_step = step
    return "".join(train), done_step


def main():
    seen = {}
    for name, code in cu4.GROW_CODE.items():
        got, done_step = run_rom_entry(code)
        assert done_step is not None, f"ROM14-0 {name}: done line did not fire"
        # Reconstruct bitstring from arrival steps (each spacer=2, each C00 tap adds +1)
        pulses = [idx for idx, ch in enumerate(got) if ch == "1"]
        recon = ["0"] * len(code)
        for k, t in enumerate(pulses):
            # First pulse arrives at t=3 (i=0); each i adds 4 steps (2 east + 2 west), each prior C00 adds +1
            i = (t - 3 - k) // 4
            recon[i] = "1"
        assert "".join(recon) == code, f"ROM14-0 {name}: reconstructed {''.join(recon)} != {code}"
        seen[name] = (got, done_step)
    assert len(set(seen.values())) == len(cu4.GROW_CODE), "ROM14-0 collision between GROW_CODE entries"
    print(f"ROM14-0 {len(cu4.GROW_CODE)}/{len(cu4.GROW_CODE)} distinct (train, done_step) pairs with exact pulse counts  ok")

    # ROM14-1: flip 1 tap in T020's ROM -> wrong train
    t020 = cu4.GROW_CODE["T020"]
    got_flip, _ = run_rom_entry(t020, flip_idx=0)
    assert got_flip != seen["T020"][0], f"ROM14-1 flipped tap still matched {t020}"
    print(f"ROM14-1 1-tap flip on T020: {got_flip} != {seen['T020'][0]}  ok")
    print("GATE ROM-14: PASS (2 of 2)")


if __name__ == "__main__":
    main()
