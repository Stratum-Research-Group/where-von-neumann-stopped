#!/usr/bin/env python3
"""ITEM 2 - Chapter 23, the counter's loop period: must five divide it?

THE QUESTION (paper ch. 23, the paragraph marked [open], and ch. 34 "The constructor").
The sufficiency argument for the Figs. 23-24 counter built from ordinary loops is that
five divides the loop period P: an ordinary train of P ones at a+ saturates the loop,
and the same train driven through the a- class converter runs P/5 five-step kill-rebuild
laps and restores every cell. The book's 15 by 4 rectangle has P = 35 = 7 x 5. Whether
that divisibility is why the rectangle was chosen, or a coincidence it never needed, is
untested. The test the paper names: a loop whose period is not a multiple of five; if it
fails where the argument says it should, the divisibility explains a design choice the
book does not state.

WHY THIS SCRIPT AND NOT THE ONE ALREADY IN THE TREE.
tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/src/counter_periods.py varies the
period of the THREE-STAGE COUNTER OF THE PAPER'S OWN CONSTRUCTION (chain4_measure, the
machine's own PP(1) blocks) from P = 141 to 157 and finds the readout independent of P mod 5.
That is a different organ: the paper says so itself ("built on the machine's own blocks, so
it answers a different question"). The organ the divisibility claim is about is the Figs.
23-24 counter built from ORDINARY loops, and its builder asserts P % 5 == 0 at line 94 of
counter_fig23_ordinary.py, so the claim cannot be tested with it unmodified.

WHAT THIS DOES.
item02_counter_fig23_noassert.py is that builder with the single assert removed and nothing
else changed. This driver runs the same closed in-grid handshake at every loop size the
build supports, on both sides of the divisibility, and reports for each: the number of
responses at d, returns at c, pulses at b, and whether every cell is back to its initial
state at the end. A counter that works gives d = 3, c = 3, b = 1, clean = True.

P = 2(w+h) - 3, so:
    2x2  P = 5   (multiple of 5)
    3x3  P = 9   (not)
    3x4  P = 11  (not)
    4x4  P = 13  (not)
    5x4  P = 15  (multiple of 5)
   15x4  P = 35  (multiple of 5, the book's rectangle, p. 180)

The responder delay is swept at each size, because the return has to arrive after the
stage has armed and that timing is a property of the geometry: a failure at one delay is
not evidence, and a size that works at no delay is.

PASS CONDITION (the paper's own):
  divisibility is load-bearing  -> every multiple-of-five size counts (3, 3, 1, clean) at
                                   some delay, and no non-multiple size does at any delay;
  divisibility is a coincidence  -> a non-multiple size counts (3, 3, 1, clean).
Anything else is neither and is reported as such.

WHAT WOULD BREAK IT: a non-multiple size that counts at some delay kills the claim that
the divisibility is needed. A multiple-of-five size that fails at every delay would mean
this driver is not measuring what the paper measured, and the paper's own 15x4 run (which
passes) is the control for that.

USAGE
  python3 item02_counter_period_test.py --pkg DIR [--steps N]
  DIR holds vn29.py, decoder.py and counter_fig23_ordinary.py's dependencies
  (tests/vn29-constructor/10-parametric-organs-channel-disc-fig23/).
  About 2 to 6 minutes depending on the box. Writes a table to stdout and JSON to --json.
"""
import argparse, json, os, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", required=True, help="dir holding vn29.py and decoder.py")
    ap.add_argument("--steps", type=int, default=4000)
    ap.add_argument("--delays", default="10,20,30,40,60,80,120")
    ap.add_argument("--json", default="")
    ap.add_argument("--cycles", type=int, default=1, choices=(1, 2))
    a = ap.parse_args()

    sys.path.insert(0, a.pkg)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import vn29
    from vn29 import T, BlockSim
    from decoder import excited
    import item02_counter_fig23_noassert as C

    delays = [int(x) for x in a.delays.split(",")]
    sizes = [(2, 2), (3, 3), (3, 4), (4, 4), (5, 4), (15, 4)]
    rows = []
    print(f"cycles = {a.cycles}; a counter that works gives d = {3*a.cycles}, "
          f"c = {3*a.cycles}, b = {a.cycles}, clean")
    print("size    P   P mod 5  delay  cells  d  c  b  dirty  clean   verdict")
    for (w, h) in sizes:
        P = 2 * (w + h) - 3
        for extra in delays:
            cells, ap_, bp_, cp_, dp_ = C.build_return_counter(
                3, w, h, use_stop_converter=True, attach_responder=True,
                responder_extra=extra)
            init = dict(cells)
            g = BlockSim(cells, B=8)
            d_f, c_f, b_f = [], [], []
            a_times = {0} if a.cycles == 1 else {0, a.steps}
            for t in range(a.steps * a.cycles):
                g.set(ap_[0], ap_[1], T(0, vn29.DIR_RIGHT, 1 if t in a_times else 0))
                if excited(g.get(*dp_)):
                    d_f.append(t)
                if excited(g.get(*cp_)):
                    c_f.append(t)
                if excited(g.get(*bp_)):
                    b_f.append(t)
                g.step()
            end = g.cells()
            dirty = [k for k in init if end.get(k) != init[k]]
            clean = (not dirty)
            works = (len(d_f) == 3 * a.cycles and len(c_f) == 3 * a.cycles
                     and len(b_f) == a.cycles and clean)
            rows.append(dict(size=f"{w}x{h}", P=P, P_mod5=P % 5, delay=extra,
                             cells=len(cells), d=len(d_f), c=len(c_f), b=len(b_f),
                             clean=clean, works=works,
                             d_steps=d_f[:9], b_steps=b_f[:6], dirty=len(dirty),
                             dirty_sample=[list(k) for k in dirty[:6]]))
            print(f"{w}x{h:<4} {P:3d}  {P % 5:2d}     {extra:4d}  {len(cells):5d}  "
                  f"{len(d_f):2d} {len(c_f):2d} {len(b_f):2d}  {len(dirty):5d}  {str(clean):5s}   "
                  f"{'counts' if works else '-'}")

    print()
    by = {}
    for r in rows:
        by.setdefault((r["size"], r["P"], r["P_mod5"]), []).append(r["works"])
    mult = [k for k in by if k[2] == 0]
    non = [k for k in by if k[2] != 0]
    print("multiple-of-five sizes that count at some delay:",
          [(k[0], k[1]) for k in mult if any(by[k])], "of", [(k[0], k[1]) for k in mult])
    print("non-multiple sizes that count at some delay:",
          [(k[0], k[1]) for k in non if any(by[k])], "of", [(k[0], k[1]) for k in non])
    mult_ok = all(any(by[k]) for k in mult)
    non_ok = [k for k in non if any(by[k])]
    if mult_ok and not non_ok:
        verdict = "DIVISIBILITY IS LOAD-BEARING: every multiple of five counts, no non-multiple does."
    elif non_ok:
        verdict = ("DIVISIBILITY IS NOT NEEDED: a non-multiple size counts, so the P/5 lap "
                   "argument is not the operative mechanism.")
    else:
        verdict = ("NEITHER: a multiple-of-five size failed at every delay, so this driver is "
                   "not measuring the paper's organ. Report, do not conclude.")
    print("VERDICT:", verdict)

    if a.json:
        json.dump(dict(sizes=sizes, steps=a.steps, delays=delays, rows=rows, verdict=verdict),
                  open(a.json, "w"), indent=1)
        print("json:", a.json)
    return 0

if __name__ == "__main__":
    sys.exit(main())
