"""Figure-fidelity test: transcribe Figure 12 (p. 315) cell for cell and run it.

Figure 12, "Illustration of the direct process", prints the state of a 2x4 block
of cells at times 0 to 7.  Every cell in every frame is labelled, so the figure
is a complete eight-frame specification.  This script writes the Time 0 frame in
by hand, runs the simulator, and compares all eight frames cell for cell with
what the figure prints.

If all eight match, the printed figures are transcribable cell for cell and a
transcription can be trusted.  If any differ, the first differing cell is the
place where the figure is not reproducing, and that is the answer instead.

Run: python3 fig12.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

# Figure 12, p. 315.  Rows are labelled 1 and 2, columns A B C D.
# T_ua e: u = class, a = direction (0 right, 1 up, 2 left, 3 down), e = excitation
FRAMES = [
    {  # Time 0
        "A1": T(0, 0, 0), "B1": C(1, 0), "C1": T(0, 0, 0), "D1": U,
        "A2": T(0, 1, 0), "B2": T(0, 2, 0),
    },
    {  # Time 1
        "A1": T(0, 0, 0), "B1": C(0, 0), "C1": T(0, 0, 1), "D1": U,
        "A2": T(0, 1, 0), "B2": T(0, 2, 1),
    },
    {  # Time 2
        "A1": T(0, 0, 0), "B1": C(0, 0), "C1": T(0, 0, 0), "D1": S_EPS,
        "A2": T(0, 1, 1), "B2": T(0, 2, 0),
    },
    {  # Time 3
        "A1": T(0, 0, 1), "B1": C(0, 0), "C1": T(0, 0, 0), "D1": S_0,
        "A2": T(0, 1, 0), "B2": T(0, 2, 0),
    },
    {  # Time 4
        "A1": T(0, 0, 0), "B1": C(0, 1), "C1": T(0, 0, 0), "D1": S_00,
        "A2": T(0, 1, 0), "B2": T(0, 2, 0),
    },
    {  # Time 5
        "A1": T(0, 0, 0), "B1": C(1, 0), "C1": T(0, 0, 0), "D1": S_000,
        "A2": T(0, 1, 0), "B2": T(0, 2, 0),
    },
    {  # Time 6
        "A1": T(0, 0, 0), "B1": C(0, 0), "C1": T(0, 0, 1), "D1": T(0, 0, 0),
        "A2": T(0, 1, 0), "B2": T(0, 2, 1),
    },
    {  # Time 7
        "A1": T(0, 0, 0), "B1": C(0, 0), "C1": T(0, 0, 0), "D1": T(0, 0, 1),
        "A2": T(0, 1, 1), "B2": T(0, 2, 0),
    },
]

COLS = {"A": 0, "B": 1, "C": 2, "D": 3}
ROWS = {"1": 0, "2": 1}

def cell(rc):
    return (ROWS[rc[1]], COLS[rc[0]])

def main():
    g = Grid({cell(k): v for k, v in FRAMES[0].items() if v != U})
    ok_all, first_bad = True, None
    for t, frame in enumerate(FRAMES):
        diffs = []
        for name, want in frame.items():
            got = g.get(*cell(name))
            if got != want:
                diffs.append("%s: figure says %s, simulator says %s"
                             % (name, NAMES[want], NAMES[got]))
        print("Time %d  %s" % (t, "MATCH" if not diffs else "DIFFERS"))
        if diffs:
            ok_all = False
            for d in diffs:
                print("   " + d)
            if first_bad is None:
                first_bad = (t, diffs)
        g.step()
    print()
    print("all eight frames match cell for cell: %s" % ok_all)
    if not ok_all:
        print("first divergence at Time %d" % first_bad[0])
    g2 = Grid({cell(k): v for k, v in FRAMES[0].items() if v != U})
    print()
    print("running on, the book says the process grows an ever lengthening channel to the right:")
    for t in range(41):
        if t % 5 == 0:
            print("  t=%2d  live cells %3d  row 1 from C: %s" % (
                t, len(g2.cells),
                " ".join(NAMES[g2.get(0, c)] for c in range(2, 2 + 2 + t // 5))))
        g2.step()

if __name__ == "__main__":
    main()
