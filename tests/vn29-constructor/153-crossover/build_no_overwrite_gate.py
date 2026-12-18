#!/usr/bin/env python3
"""BUILD-NO-OVERWRITE-GATE: build_single_grid must never place a cell over a DIFFERENT existing cell.

Build-only (no simulation), so it runs in seconds on every commit.

  BN-1  every variant (T020/T030 x intact/severed) builds with the guard on
  BN-2  independent re-check: with the guard replaced by a recorder, zero overwrites are observed
        (so BN-1 cannot pass merely because the guard and the layout share a bug)
  BN-3  negative control: the original cf77519 pulser offset (2) is rejected, naming both occupants
  BN-4  negative control: the guard blocks an arbitrary overwrite and permits an identical rewrite
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
import fullscale_asm as fa

VARIANTS = [(ch, sev) for ch in ("T020", "T030") for sev in (False, True)]


def main():
    for ch, sev in VARIANTS:
        fa.build_single_grid(ch, sever_write=sev)
    print(f"BN-1 {len(VARIANTS)} variants build with the guard on  ok")

    seen = []
    real = fa.set_guarded

    def recorder(cells, owners, pos, val, owner):
        if pos in cells and cells[pos] != val:
            seen.append((pos, owners.get(pos, "existing"), owner))
        cells[pos] = val
        owners[pos] = owner

    fa.set_guarded = recorder
    try:
        for ch, sev in VARIANTS:
            fa.build_single_grid(ch, sever_write=sev)
    finally:
        fa.set_guarded = real
    assert not seen, f"independent recorder saw overwrites: {seen[:5]}"
    print("BN-2 independent recorder: 0 overwrites across all variants  ok")

    try:
        fa.build_single_grid("T030", pulser_out_dc=2)
    except AssertionError as e:
        msg = str(e)
        assert "(51, 29)" in msg and "sequencer" in msg and "seq_to_arm" in msg, msg
        print(f"BN-3 legacy offset rejected: {msg}  ok")
    else:
        raise SystemExit("BN-3 failed: the cf77519 layout was accepted")

    cells, owners = {(0, 0): 1}, {(0, 0): "a"}
    fa.set_guarded(cells, owners, (0, 0), 1, "b")          # identical rewrite is allowed
    try:
        fa.set_guarded(cells, owners, (0, 0), 2, "c")
    except AssertionError as e:
        assert "a" in str(e) and "c" in str(e)
    else:
        raise SystemExit("BN-4 failed: an overwrite with a different value was accepted")
    print("BN-4 guard blocks a different overwrite, permits an identical rewrite  ok")
    print("GATE BUILD-NO-OVERWRITE: PASS (4 of 4)")


if __name__ == "__main__":
    main()
