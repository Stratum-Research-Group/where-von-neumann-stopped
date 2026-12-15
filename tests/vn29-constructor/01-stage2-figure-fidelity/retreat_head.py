"""Figure 47 frame (a) at 900 dpi: the transcription is confirmed, and the pair is inconsistent.

Re-read at 900 dpi and enlarged, frame (a) is unambiguous:

    row 1:  A1 special-right   B1 special-right   C1 special-right
    row 2:  A2 ordinary-right  B2 ordinary-up
    ports:  s left of A1, s'/o left of A2, o' below B2

So the earlier reading was right and the hypothesis that the transcription was wrong is
refuted.  What follows from it is not comfortable.

C1 goes from special-right in (a) to special-down in (b).  A transmission state's direction
is fixed by its state, so the only way for C1 to change direction is to be destroyed and
rebuilt: killed to U by an excited ordinary transmission state directed at it, then grown
with 1110.  The only cell adjacent to C1 that points at it is B1, which is special.  A
special stimulus cannot kill a special cell.

Run: python3 retreat_head.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3

def main():
    west_candidates = [U, T(1, R, 0), T(1, R, 1), T(0, R, 0), T(0, R, 1)]
    print("C1 special-right, B1 to its west, nothing else adjacent:")
    can = False
    for w in west_candidates:
        for self_state in (T(1, R, 0), T(1, R, 1)):
            nb = (U, U, w, U)          # (east, north, west, south)
            nxt = transition(self_state, nb)
            if nxt == T(1, DN, 0):
                can = True
            print("   west=%-6s self=%-6s -> %s" % (NAMES[w], NAMES[self_state], NAMES[nxt]))
    print()
    print("can C1 become special-down in one step: %s" % can)
    print()
    print("and it cannot be killed in more steps either: the only cell pointing at it")
    print("is B1, which is special, and special does not kill special.")
    print()
    print("So 47(a) -> 47(b) is not reachable under the rule printed in Figure 9.")

if __name__ == "__main__":
    main()
