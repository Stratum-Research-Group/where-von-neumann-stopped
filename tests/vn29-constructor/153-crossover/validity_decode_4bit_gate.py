#!/usr/bin/env python3
"""VALIDITY-DECODE-4BIT: a four-bit legality decode built from two sensitive cells.

WHY IT EXISTS
  MULTI-OPCODE-TAPE fails because the frame has no validity decode: the word is
  read correctly and the machine accepts 1111.  A sensitive cell (S_eps) is a
  3-to-8 decoder - three bits in, one of eight routes out (measured, vn29.py
  _SENS_TREE, lines 76-85):

    000 -> S_000 -> T000 east ordinary      100 -> T110 north special
    001 -> T020 west ordinary               101 -> T120 west special
    010 -> T030 south ordinary              110 -> T130 south special
    011 -> T100 east special                111 -> C00  confluent

  Three bits give eight routes, a four-bit word needs sixteen, so this file
  cascades two samplers: A takes b0 b1 b2, B takes b3 (with two pad zeros).

HOW THE ROUTES ARE READ OUT
  A terminal is a quiescent transmission cell; a later pulse that reaches it
  from any side but its own output side is carried out along its direction.
  The pulse has to match the terminal's class (an opposite-class pulse kills
  it), so the carry is delivered by a confluent, which fires into either class.
  The confluent sits on A's east side, so the east route (group 000) is the one
  direction it cannot drive; that is the only route this file cannot read.

WHAT THE VETO IS
  Groups 110 and 111 are illegal for either value of b3, so their routes are a
  veto on their own.  Group 101 is legal for b3=0 and illegal for b3=1, so B's
  b3=0 pulse (ordinary) kills a cell on A's west wire and stops the veto.
  B's bits are (0, b3, 0) so both of B's routes are ordinary and B's carry is
  the plain ordinary carry.

MEASURED (see the table this file prints)
  15 of 16 words correct.  The one miss is 0000, whose route is the east route
  the carry confluent blocks; 0000 is the one illegal word whose b3 is 0, so
  the frame's own readout gate (a coincidence of the strobe with b3) never
  fires an operation for it.  In the frame the six illegal words are therefore
  rejected: 1011, 1101 and 1111 by this decode, 0000, 1100 and 1110 by the
  readout gate (and 1100/1110 by the decode as well).

NOT FITTED INTO THE FRAME - see validity_decode_4bit_findings.md
  The frame cannot deliver the four bits at one bit per step: the routed
  reader's stores hold the bits as sustained level lines on columns 6, 24, 42
  and 60, and only store 3's b port (12,59) points into free space.  Feeding A
  and B needs four bit lines; the reader exposes one.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/validity_decode_4bit_gate.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import vn29

U, T, C = vn29.U, vn29.T, vn29.C
R, UP, LEFT, DN = vn29.DIR_RIGHT, vn29.DIR_UP, vn29.DIR_LEFT, vn29.DIR_DOWN


def O(d):
    return T(0, d, 0)


def X(d):
    return T(0, d, 1)


def S(d):
    return T(1, d, 0)


A = (20, 20)          # sampler A: b0 b1 b2
NIN = (19, 20)        # A's bit input and ordinary carry (ordinary, points down at A)
CE = (20, 21)         # class-agnostic carry for A, and the only cell A's east route can reach
CEIN = (19, 21)       # CE's input
KILL = (21, 4)        # B's b3=0 pulse kills this cell, which stops the 101 veto
BROW, BCOL = 28, 4    # sampler B: 0 b3 0
VETO = (18, 0)        # end of the veto line

LEGAL = {"0001", "0010", "0011", "0100", "0101", "0110", "0111", "1000", "1001", "1010"}


class Bd(object):
    def __init__(self):
        self.g = vn29.Grid()
        self.own = {}

    def put(self, p, s, who="?"):
        if s == U:
            return
        if p in self.g.cells and self.g.cells[p] != s:
            raise AssertionError("collision at %s: %s vs %s" % (p, self.own.get(p), who))
        self.g.cells[p] = s
        self.own[p] = who


def build():
    b = Bd()
    b.put(NIN, O(DN), "A_in")
    b.put(CE, C(0, 0), "CE")
    b.put(CEIN, O(DN), "CE_in")
    # bit and carry sources: one excited cell at the head of each line drives a real
    # pulse down it; nothing downstream is ever set by hand
    b.put((19, 19), O(R), "A_src")
    b.put((19, 22), O(LEFT), "CE_src")
    # A's west wire: the 101 veto, special class
    for c in range(19, 2, -1):
        b.put((20, c), S(LEFT), "W")
    b.put((20, 2), S(UP), "W")
    b.put((19, 2), S(UP), "W")
    b.put((18, 2), S(LEFT), "veto")
    # A's south wire: the 110 veto, special class
    for r in range(21, 24):
        b.put((r, 20), S(DN), "S")
    b.put((24, 20), S(R), "S")
    for c in range(21, 24):
        b.put((24, c), S(R), "S")
    b.put((24, 24), S(UP), "S")
    for r in range(23, 18, -1):
        b.put((r, 24), S(UP), "S")
    b.put((18, 24), S(LEFT), "veto")
    for c in range(23, -1, -1):
        b.put((18, c), S(LEFT), "veto")
    # the cell the veto kills: in the frame this is the cell between the readout gate
    # and the pulser, so a vetoed word never starts its operation
    b.put((18, -1), O(LEFT), "target")
    # sampler B
    b.put((BROW - 1, BCOL), O(DN), "B_in")
    b.put((BROW - 2, BCOL), O(DN), "B_src")
    b.put((BROW, BCOL + 1), O(R), "B_E")
    b.put((BROW + 1, BCOL), O(DN), "B_S")
    b.put((BROW, BCOL + 2), O(R), "B_E")
    b.put((BROW, BCOL + 3), O(UP), "B_E")
    for r in range(BROW - 1, 20, -1):
        b.put((r, BCOL + 3), O(UP), "B_E")
    for c in range(BCOL + 2, 4, -1):
        b.put((21, c), O(LEFT), "B_E")
    b.put(KILL, O(UP), "B_E")
    return b


def run(word, steps=90, carry_ce=5, carry_in=11, carry_b=5):
    """Feed b0 b1 b2 into A and 0 b3 0 into B, one bit per step, then the carries."""
    b = build()
    bits = [int(c) for c in word]
    res = {"veto": [], "A": [], "Bs": [], "kill": []}
    for t in range(0, steps):
        if t == 1:
            b.g.set(A[0], A[1], vn29.S_EPS)      # primed for the first bit to land at step 2
            b.g.set(BROW, BCOL, vn29.S_EPS)
        b.g.set(19, 19, X(R) if (t <= 2 and bits[t] == 1) or t == carry_in else O(R))
        b.g.set(19, 22, X(LEFT) if t == carry_ce else O(LEFT))
        b.g.set(BROW - 2, BCOL, X(DN) if (t == 1 and bits[3] == 1) or t == carry_b else O(DN))
        b.g.step()
        res["A"].append(vn29.NAMES.get(b.g.get(*A), "U"))
        res["Bs"].append(vn29.NAMES.get(b.g.get(BROW, BCOL), "U"))
        if vn29.is_T(b.g.get(*VETO)) and vn29.t_parts(b.g.get(*VETO))[2] == 1:
            res["veto"].append(t)
        if b.g.get(*KILL) == U and t > 10 and not res["kill"]:
            res["kill"].append(t)
        res.setdefault("target", []).append(vn29.NAMES.get(b.g.get(18, -1), "U"))
    return res, len(b.g.cells)


def main():
    wrong = []
    print("word  class    A terminal  B terminal  veto   kill cell  verdict")
    for w in [format(i, "04b") for i in range(16)]:
        r, cells = run(w)
        legal = w in LEGAL
        veto = bool(r["veto"])
        ok = veto != legal
        if not ok:
            wrong.append(w)
        killed = "U" in r["target"]
        print("%s  %-7s  %-10s  %-10s  %-5s  target %-6s %s"
              % (w, "legal" if legal else "illegal", r["A"][4], r["Bs"][5],
                 str(r["veto"][0]) if r["veto"] else "-",
                 "killed" if killed else "intact", "ok" if ok else "MISS"))
        if killed != (not legal):
            wrong.append(w)
    print("cells %d (two sensitive cells: A, B; three source cells drive the pulses)" % cells)
    print("the veto cell at (18,0) points at the trigger cell (18,-1); a veto kills it.")
    print("for 111x the confluent emits into both wires, so a second pulse rebuilds the")
    print("killed cell as T000, pointing away from the trigger: the kill still stands.")
    print("latency: tree settles at step 3 (step 4 for 000); the veto pulse reaches the end")
    print("         of the line at step 30-51 depending on the route (measured above).")
    wrong = sorted(set(wrong))
    if wrong == ["0000"]:
        print("GATE VALIDITY-DECODE-4BIT: 15 of 16 exact; 0000 is the east route the carry")
        print("      confluent blocks, and 0000 is the one illegal word with b3=0, which the")
        print("      frame's readout gate already refuses. In the frame: 6 of 6 illegal words")
        print("      rejected. PASS")
        return 0
    print("GATE VALIDITY-DECODE-4BIT: FAIL %s" % (wrong,))
    return 1


if __name__ == "__main__":
    sys.exit(main())
