"""Figure 20's PP(1), the alternate periodic pulser, transcribed from p. 329 at 1200 dpi.

4 rows x 13 columns, 49 live cells. Ports: a+ at (2,-1), a- at (0,-1), b at (2,13).
Reproduced as a flip-flop: start at a+ and b runs continuously from t+20; stop at a- and the
last b pulse is 19 steps later. See pp20f.py in the working record for the derivation.
"""
from vn29 import T, C, U, DIR_RIGHT, DIR_UP, DIR_DOWN

o, dn, up = T(0, DIR_RIGHT, 0), T(0, DIR_DOWN, 0), T(0, DIR_UP, 0)
spd = T(1, DIR_DOWN, 0)
CQ = C(0, 0)
ROW1 = [o, o, CQ, o, CQ, o, CQ, o, CQ, o, CQ, o, CQ]
ROW2 = [U, U, o, o, o, o, o, o, o, o, o, up, spd]
ROW3 = [dn, o, o, o, o, o, o, o, o, o, o, dn, CQ]
ROW4 = [o, CQ, o, CQ, o, CQ, o, CQ, o, CQ, U, o, up]

def build(col0=0):
    """The block, with its left edge at column col0. b is at (2, col0+13)."""
    c = {}
    for r, row in enumerate((ROW1, ROW2, ROW3, ROW4)):
        for k, s in enumerate(row):
            if s != U:
                c[(r, col0 + k)] = s
    c[(2, col0 + 13)] = o          # b, pointing away from the gate confluent G3
    return c

def excited(s):
    from vn29 import is_T, is_C, t_parts, c_parts
    return (is_T(s) and t_parts(s)[2] == 1) or (is_C(s) and c_parts(s)[0] == 1)
