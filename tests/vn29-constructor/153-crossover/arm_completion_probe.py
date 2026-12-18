#!/usr/bin/env python3
"""ARM-COMPLETION-PROBE: can arm STATE (not the pulse train) tell the controller that a train is complete?

For every train of a real 2x2 child build (cu4_repro_small.run_arm_construction, 27 trains, all six opcode types),
record the arm's STRUCTURE at every tick. Structure = every non-U cell with its excitation bit stripped, i.e. what
persists, as opposed to the pulses moving through it.

Q1  is the post-train structure different from the pre-train structure?
Q2  does the final structure appear only after the last pulse of the train (not transiently during it)?
Q3  how many ticks does it then stay put, out of the 32-tick settle?
Q2b is the final structure ALSO a structure the arm passes through earlier in the same train? (ambiguity)
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as c4
import vn29


def strip(v):
    if vn29.is_T(v):
        u, a, e = vn29.t_parts(v)
        return vn29.T(u, a, 0)
    if vn29.is_C(v):
        return vn29.C(0, 0)
    return v


def structure(ag):
    return frozenset((p, strip(v)) for p, v in ag.cells.items() if v != c4.U)


def run_probe():
    trains = []
    orig = c4.drive_arm

    def recording(ag, port, on_s, off_s, seq, settle=32):
        pre = structure(ag)
        ticks = []
        had = port in ag.cells
        orig_state = ag.get(*port)
        for bit in seq:
            ag.set(port[0], port[1], on_s if bit == "1" else off_s)
            ag.step()
            ticks.append(structure(ag))
        for _ in range(settle):
            ag.set(port[0], port[1], off_s)
            ag.step()
            ticks.append(structure(ag))
        ag.set(port[0], port[1], orig_state if had else c4.U)
        trains.append(dict(port="S" if port == c4.S_PORT else "O", seq=seq, pre=pre, ticks=ticks, settle=settle))

    c4.drive_arm = recording
    try:
        xs = ["T030", "T020", "T000", "T010"]
        built_ok, origin_ok, debris, _ = c4.run_arm_construction(0, 0, 2, 2, xs)
    finally:
        c4.drive_arm = orig
    assert built_ok and origin_ok and debris == 0, "the reference construction itself failed"
    return trains


def analyse(t):
    seq, ticks, pre = t["seq"], t["ticks"], t["pre"]
    final = ticks[-1]
    last_pulse = max(i for i, b in enumerate(seq) if b == "1") + 1          # 1-based tick of the last pulse
    # settled_from: first tick after which the structure never changes again
    settled = len(ticks)
    while settled > 1 and ticks[settled - 2] == final:
        settled -= 1
    changed = final != pre
    transient = [i + 1 for i, s in enumerate(ticks[:-1]) if s == final and i + 1 < settled]
    earlier_equal = any(s == final for s in ticks[: settled - 1])
    return dict(port=t["port"], n=len(seq), pulses=seq.count("1"), last_pulse=last_pulse, changed=changed,
                settled=settled if changed else None, after_last=(settled > last_pulse) if changed else None,
                stable_for=(len(ticks) - settled + 1) if changed else None, ambiguous=earlier_equal if changed else None)


def main():
    trains = run_probe()
    rows = [analyse(t) for t in trains]
    print(f"{len(rows)} trains in a real 2x2 build ({sum(r['n'] for r in rows)} bits driven)")
    print(" #  port  bits pulses last_pulse  changes_structure  settled_at  after_last  stable_for/32  ambiguous")
    for i, r in enumerate(rows, 1):
        print(f"{i:2d}   {r['port']}    {r['n']:3d}  {r['pulses']:3d}   {r['last_pulse']:3d}        {str(r['changed']):5s}"
              f"            {str(r['settled']):>4s}       {str(r['after_last']):5s}     {str(r['stable_for']):>4s}        {r['ambiguous']}")
    ch = [r for r in rows if r["changed"]]
    unch = [r for r in rows if not r["changed"]]
    print("\nQ1 trains whose post-train structure differs from pre-train:", f"{len(ch)} of {len(rows)}")
    print("   trains that leave the structure unchanged:", [i for i, r in enumerate(rows, 1) if not r["changed"]])
    print("Q2 of the changing trains, final structure reached only after the last pulse:",
          f"{sum(1 for r in ch if r['after_last'])} of {len(ch)}")
    print("Q2b of the changing trains, final structure also seen earlier in the same train:",
          f"{sum(1 for r in ch if r['ambiguous'])} of {len(ch)}")
    if ch:
        print("Q3 stable ticks before the next train, min/max:", min(r["stable_for"] for r in ch), "/", max(r["stable_for"] for r in ch))


if __name__ == "__main__":
    main()
