#!/usr/bin/env python3
"""G-ADVANCE: two-step arm advance writes two offspring cells with 0 Python writes after t=0."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_two_advances(second_advance=True):
    """Write (-20, -5) and (-20, -4) via two arm advances; 0 Python writes after t=0."""
    g = vn29.Grid()
    # Arm row -19: (-19, -5)=T010 (writes (-20, -5)), (-19, -4)=T010 (writes (-20, -4))
    g.set(-19, -5, S["T010"])
    g.set(-19, -4, S["T010"])

    # Delivery pulses at t=0: (-18, -5)=T011 (1st write)
    g.set(-18, -5, S["T011"])
    # Second advance pulse at (-18, -4) via a 10-cell T010 delay chain from (-8, -4)
    if second_advance:
        for r in range(-8, -19, -1):
            g.set(r, -4, S["T010"])
        g.set(-8, -4, S["T011"])

    for _ in range(25):
        g.step()

    return vn29.NAMES[g.get(-20, -5)], vn29.NAMES[g.get(-20, -4)]


def main():
    c1, c2 = run_two_advances(second_advance=True)
    assert c1 == "T000" and c2 == "T000", f"G-ADVANCE failed: c1={c1}, c2={c2}"
    print(f"GA-0 two advances: (-20,-5)={c1}, (-20,-4)={c2} (0 Python writes after t=0)  ok")

    b1, b2 = run_two_advances(second_advance=False)
    assert b1 == "T000" and b2 == "U", f"GA-1 break failed: b1={b1}, b2={b2}"
    print(f"GA-1 no second advance break: (-20,-5)={b1}, (-20,-4)={b2}  ok")

    # GA-2 / GA-3: N=5 advances -> 5 offspring cells (-20, -5..-1), 0 Python writes after t=0
    def run_n_advances(n=5, drop_last=False):
        gn = vn29.Grid()
        for k in range(n):
            col = -5 + k
            gn.set(-19, col, S["T010"])
            if drop_last and k == n - 1:
                continue
            delay = 1 + k * 2
            for r in range(-18, -18 + delay):
                gn.set(r, col, S["T010"])
            gn.set(-18 + delay - 1, col, S["T011"])
        for _ in range(30):
            gn.step()
        return [vn29.NAMES[gn.get(-20, -5 + k)] for k in range(n)]

    res5 = run_n_advances(5, drop_last=False)
    res4 = run_n_advances(5, drop_last=True)
    assert res5 == ["T000"] * 5, f"GA-2 failed: {res5}"
    assert res4 == ["T000"] * 4 + ["U"], f"GA-3 break failed: {res4}"
    print(f"GA-2 N=5 advances: {res5} (0 Python writes after t=0)  ok")
    print(f"GA-3 drop 5th advance break: {res4}  ok")

    # GA-4: five different characters produce their exact mapped offspring states position by position
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "read_to_grow",
        os.path.join(REPO, "tests", "vn29-constructor", "70-read-to-grow", "read-to-grow.py"),
    )
    r2g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2g)

    five_chars = ["0", ",", ".", "T000", "T010"]
    expected_five = ["T010", "T020", "T030", "U", "T000"]
    got_five = [vn29.NAMES[r2g.run(ch, steps=120)[1][-1]] for ch in five_chars]
    assert got_five == expected_five, f"GA-4 failed: {got_five} != {expected_five}"
    print(f"GA-4 5 distinct chars {five_chars} -> {got_five}  ok")
    print("GATE G-ADVANCE: PASS (5 of 5)")


if __name__ == "__main__":
    main()
