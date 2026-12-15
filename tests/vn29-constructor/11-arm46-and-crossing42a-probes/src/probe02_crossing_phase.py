#!/usr/bin/env python3
"""Probe 02: Figure 42(a) crossing organ -- run as an organ, with the background cancelled.

Runs against the stage-two package's own simulator (vn29.py) and its own cell-for-cell
transcription of Figure 42(a) (crossing.py, organ(): 8x8, 56 live cells; ports a1 at the left
of A4, b2 at the top of column D, b1 at the right of row 5, a2 at the bottom of column D).

What the package records about this figure:

  * the drawing is not an initially quiescent state. At t=0 it already holds four excited
    ordinary-up cells (A2, A8, G2, G8) and two excited confluent cells (D4 = C10, E5 = C01),
    and the block runs a periodic background from the first step;
  * injecting a1 alone put a pulse at the b1 port (H5) at step 15; injecting b2 alone put
    nothing at the a2 port (D8) within 34 steps;
  * with a live background, neither observation can be attributed to the injection. That is
    the open question, not the presence of the pulse.

The method. The automaton is deterministic, so the difference between a driven run and the
same run with the port connected but never pulsed is exactly the effect of the injection,
with the background cancelled. The port cell is part of the machine: a quiescent transmission
cell pointing into the block loads the confluent it faces, so the reference has to include it.
That is why the control below is the wire with no pulse, not the bare block.

  1. baseline: the printed state with no port cells at all; period of the block state
  2. wire: each port connected and held quiescent; the wire's own effect on the block
  3. control: the pulse shape with no excitation; the difference field must be empty
  4. phase scan: for every phase of the background period, one pulse at a1 and one at b2;
     report whether the difference field reaches the output port, at which step, and how far
     it travels if it does not
  5. both: a1 and b2 in the same run at the phases that worked singly

Usage
  python3 probe02_crossing_phase.py --pkg DIR [--steps 160] [--out DIR]

  --pkg  the folder that holds vn29.py AND crossing.py from the stage-two package. If
         omitted the script tries its own folder, then the current folder, then
         /downloads/vn/code.

Output: a table on stdout, and two files next to the script (or into --out):
  probe02_results.txt   the table and the controls
  probe02_trace.txt     the full block state at every step for the a1 crossing and for the
                        b2 pulse, in the package's own ascii encoding, each step preceded by
                        the cells that differ from the wire reference, so the run can be
                        compared to the printed figure cell for cell
"""

import argparse
import os
import sys


def find_pkg(explicit):
    here = os.path.dirname(os.path.abspath(__file__))
    for c in [explicit, here, os.getcwd(), "/downloads/vn/code"]:
        if c and os.path.isfile(os.path.join(c, "vn29.py")) and os.path.isfile(
                os.path.join(c, "crossing.py")):
            return c
    sys.stderr.write(
        "cannot find vn29.py and crossing.py. Pass --pkg DIR, where DIR is the folder from\n"
        "the stage-two package that holds both.\n")
    raise SystemExit(2)


ARGS = argparse.ArgumentParser(add_help=True)
ARGS.add_argument("--pkg", default=None)
ARGS.add_argument("--steps", type=int, default=160)
ARGS.add_argument("--out", default=None)
OPTS = ARGS.parse_args()
PKG = find_pkg(OPTS.pkg)
sys.path.insert(0, PKG)
from vn29 import *                    # noqa: E402,F401,F403
from crossing import organ, excited    # noqa: E402  (the package's own transcription)

R, UP, L, DN = 0, 1, 2, 3

A1_IN = (3, -1)      # a1 port: left of A4, points right into the block
B2_IN = (-1, 3)      # b2 port: above D1, points down into the block
B1_OUT = (4, 7)      # b1 port: right of row 5, H5
A2_OUT = (7, 3)      # a2 port: below D8

PORT_SHAPE = {A1_IN: T(0, R, 0), B2_IN: T(0, DN, 0)}
PORT_EXCITED = {p: s + 1 for p, s in PORT_SHAPE.items()}

STEPS = OPTS.steps
OUTDIR = OPTS.out or os.path.dirname(os.path.abspath(__file__))
LINES = []


def say(s=""):
    print(s)
    LINES.append(s)


# ------------------------------------------------------------------ running
def run_series(wires=(), pulse=None, steps=None):
    """Run the printed organ with the given port wires connected.

    wires: ports whose cell is present, held in the quiescent form.
    pulse: (port, step) -- that port is excited for one step at that step.
    """
    steps = steps or STEPS
    g = Grid(organ())
    for p in wires:
        g.set(p[0], p[1], PORT_SHAPE[p])
    series = []
    for t in range(steps):
        if pulse and t == pulse[1]:
            g.set(pulse[0][0], pulse[0][1], PORT_EXCITED[pulse[0]])
        elif pulse and t == pulse[1] + 1:
            g.set(pulse[0][0], pulse[0][1], PORT_SHAPE[pulse[0]])
        series.append(dict(g.cells))
        g.step()
    return series


def period_of(seq):
    n = len(seq)
    for p in range(1, n // 3):
        if all(seq[t] == seq[t + p] for t in range(10, n - p)):
            return p
    return None


def diff(a, b):
    keys = set(a) | set(b)
    return {k for k in keys if a.get(k, U) != b.get(k, U)}


def first_excited(series, port, ref, start=0):
    for t in range(start, len(series)):
        if excited(series[t].get(port, U)) and not excited(ref[t].get(port, U)):
            return t
    return None


def main():
    say("probe 02: Figure 42(a) crossing organ, run as an organ with the background cancelled")
    say("package: %s" % PKG)
    say("block: 8x8, %d live cells; a1%s b2%s b1%s a2%s"
        % (len(organ()), A1_IN, B2_IN, B1_OUT, A2_OUT))
    say()

    bare = run_series()
    p = period_of(bare)
    say("1. baseline, no port cells")
    say("   block state period: %s" % (p if p else "no repeat within %d steps" % STEPS))
    say("   excited cells at t=0: %s" % sorted(k for k, s in bare[0].items() if excited(s)))
    say("   b1 port excited at any step: %s"
        % [t for t in range(STEPS) if excited(bare[t].get(B1_OUT, U))])
    say("   a2 port excited at any step: %s"
        % [t for t in range(STEPS) if excited(bare[t].get(A2_OUT, U))])
    say()

    say("2. wire only: each port connected and held quiescent")
    wire_a1 = run_series(wires=[A1_IN])
    wire_b2 = run_series(wires=[B2_IN])
    wire_both = run_series(wires=[A1_IN, B2_IN])
    for name, series, port in (("a1", wire_a1, A1_IN), ("b2", wire_b2, B2_IN),
                               ("both", wire_both, A1_IN)):
        sizes = [len(diff(bare[t], series[t])) for t in range(STEPS)]
        say("   wire %-4s: max %d cells differ from the bare block, at step %d"
            % (name, max(sizes), sizes.index(max(sizes))))
    say("   the wire is part of the machine: a quiescent cell pointing at a confluent")
    say("   changes its conjunction, so the reference below includes the wire.")
    say()

    say("3. controls. Two null tests, because a difference at an output port is only")
    say("   evidence if the method cannot manufacture one.")
    # 3a: the method's null test -- the same run compared with itself
    for name, port, ref in (("a1", A1_IN, wire_a1), ("b2", B2_IN, wire_b2)):
        again = run_series(wires=[port])
        sizes = [len(diff(ref[t], again[t])) for t in range(STEPS)]
        say("   3a %s wire run twice: difference field max %d cells (must be 0)"
            % (name, max(sizes)))
    # 3b: a pulse somewhere else entirely must not reach an output port
    FAR = (3, -8)
    far_cells = Grid(organ())
    far_cells.set(FAR[0], FAR[1], T(0, R, 1))
    far = []
    g = Grid(organ())
    g.set(FAR[0], FAR[1], T(0, R, 0))
    for t in range(STEPS):
        if t == 0:
            g.set(FAR[0], FAR[1], T(0, R, 1))
        elif t == 1:
            g.set(FAR[0], FAR[1], T(0, R, 0))
        far.append(dict(g.cells))
        g.step()
    ref_far = []
    g = Grid(organ())
    g.set(FAR[0], FAR[1], T(0, R, 0))
    for t in range(STEPS):
        ref_far.append(dict(g.cells))
        g.step()
    for out, oname in ((B1_OUT, "b1"), (A2_OUT, "a2")):
        touched = [t for t in range(STEPS) if out in diff(ref_far[t], far[t])]
        say("   3b pulse at %s, far from the block: output port %s (%s) touched at %s"
            % (FAR, oname, out, touched or "no step"))
    say()

    if p is None:
        p = 24
        say("4. no period found; scanning the first %d phases" % p)
    else:
        say("4. phase scan: one pulse, one port, every phase of the background period")
    say("   %-6s %-12s %-12s %-12s %-12s" % ("phase", "a1->b1", "a1 reach", "b2->a2", "b2 reach"))
    rows = []
    for phase in range(p):
        d_a1 = run_series(wires=[A1_IN], pulse=(A1_IN, phase))
        d_b2 = run_series(wires=[B2_IN], pulse=(B2_IN, phase))
        t_a1 = first_excited(d_a1, B1_OUT, wire_a1)
        t_b2 = first_excited(d_b2, A2_OUT, wire_b2)
        reach_a1 = max((max((k[0] for k in diff(wire_a1[t], d_a1[t])), default=-9)
                        for t in range(STEPS)))
        reach_b2 = max((max((k[0] for k in diff(wire_b2[t], d_b2[t])), default=-9)
                        for t in range(STEPS)))
        rows.append((phase, t_a1, t_b2))
        say("   %-6d %-12s %-12s %-12s %-12s"
            % (phase, t_a1 if t_a1 is not None else "-", "row %d" % reach_a1,
               t_b2 if t_b2 is not None else "-", "row %d" % reach_b2))
    say()

    hits_a1 = [r for r in rows if r[1] is not None]
    hits_b2 = [r for r in rows if r[2] is not None]
    say("   phases where a1 reaches b1: %s" % ([r[0] for r in hits_a1] or "none"))
    say("   phases where b2 reaches a2: %s" % ([r[0] for r in hits_b2] or "none"))
    say()

    # where does the b2 pulse go?
    phase_b2 = 0
    d_b2 = run_series(wires=[B2_IN], pulse=(B2_IN, phase_b2))
    sizes = [len(diff(wire_b2[t], d_b2[t])) for t in range(STEPS)]
    last = max((t for t, s in enumerate(sizes) if s), default=None)
    say("   b2 pulse at phase %d: difference field non-empty from step %s to step %s"
        % (phase_b2, next((t for t, s in enumerate(sizes) if s), None), last))
    if last is not None:
        for t in range(STEPS):
            if sizes[t]:
                cells = sorted(diff(wire_b2[t], d_b2[t]))
                if t % 4 == 0 or t == last:
                    say("     t=%-3d %d cells at %s"
                        % (t, len(cells), cells if len(cells) <= 8 else "%d cells" % len(cells)))
        cells = sorted(diff(wire_b2[last], d_b2[last]))
        for c in cells:
            say("     at the last step the difference sits at %s: driven %s, reference %s"
                % (c, NAMES[d_b2[last].get(c, U)], NAMES[wire_b2[last].get(c, U)]))
    say()

    if hits_a1:
        say("5. both ports, one run")
        pb = hits_b2[0][0] if hits_b2 else 0
        for pa in (hits_a1[0][0], hits_a1[-1][0]):
            # one pass, two pulses: a1 at pa, b2 at pb
            g = Grid(organ())
            g.set(A1_IN[0], A1_IN[1], PORT_SHAPE[A1_IN])
            g.set(B2_IN[0], B2_IN[1], PORT_SHAPE[B2_IN])
            series = []
            for t in range(STEPS):
                if t == pa:
                    g.set(A1_IN[0], A1_IN[1], PORT_EXCITED[A1_IN])
                elif t == pa + 1:
                    g.set(A1_IN[0], A1_IN[1], PORT_SHAPE[A1_IN])
                if t == pb:
                    g.set(B2_IN[0], B2_IN[1], PORT_EXCITED[B2_IN])
                elif t == pb + 1:
                    g.set(B2_IN[0], B2_IN[1], PORT_SHAPE[B2_IN])
                series.append(dict(g.cells))
                g.step()
            ta = first_excited(series, B1_OUT, wire_both)
            tb = first_excited(series, A2_OUT, wire_both)
            say("   a1 at %d, b2 at %d: b1 at %s, a2 at %s"
                % (pa, pb, ta if ta is not None else "-", tb if tb is not None else "-"))
        say()
    else:
        say("5. both ports: no phase drives a1 into b1, so there is nothing to combine")
        say()

    # trace files
    tf = os.path.join(OUTDIR, "probe02_trace.txt")
    with open(tf, "w") as f:
        f.write("Figure 42(a) crossing organ, full state per step\n")
        f.write("legend (the package's CHAR table): . U, > ^ < v quiescent ordinary,\n")
        f.write("R U L D excited ordinary, ) A ( V quiescent special, r u l d excited\n")
        f.write("special, c b a C confluent, e01234567 sensitized\n\n")
        if hits_a1:
            pa = hits_a1[0][0]
            f.write("== a1 pulse at phase %d (reaches b1) ==\n" % pa)
            d = run_series(wires=[A1_IN], pulse=(A1_IN, pa))
            for t in range(STEPS):
                dd = sorted(diff(wire_a1[t], d[t]))
                f.write("t=%-3d diff=%s\n" % (t, dd if dd else "none"))
                f.write(to_ascii(Grid(d[t])) + "\n\n")
        f.write("== b2 pulse at phase 0 (does not reach a2) ==\n")
        for t in range(STEPS):
            dd = sorted(diff(wire_b2[t], d_b2[t]))
            f.write("t=%-3d diff=%s\n" % (t, dd if dd else "none"))
            f.write(to_ascii(Grid(d_b2[t])) + "\n\n")
    say("trace written to %s" % tf)

    rf = os.path.join(OUTDIR, "probe02_results.txt")
    with open(rf, "w") as f:
        f.write("\n".join(LINES) + "\n")
    print()
    print("results written to %s" % rf)


if __name__ == "__main__":
    main()
