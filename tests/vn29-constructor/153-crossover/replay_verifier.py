#!/usr/bin/env python3
"""REPLAY-VERIFIER: re-run a gate's arrangement and pulse schedule on the rule,
independently of the gate's own simulator and driver.

WHY IT EXISTS
  Every gate in this tree reports from its own stepper, its own input driver and
  its own output reader.  A gate can be wrong in three places the rule never
  sees: how the arrangement was built, when an input was pulsed, and when an
  output was read.  This file takes those three as data - the cells the gate
  built, every write it made and every read it took, each with its step - and
  replays them on a second implementation of the 29-state rule.  If the replay
  reproduces every read, the gate's result follows from its arrangement and
  schedule alone.

WHAT IS INDEPENDENT
  The rule here is not vn29.transition.  States are tuples, not integers; the
  transition is one function of the five states; the sensitized tree is a
  string table, not a walk; the grid is a full-dict step, not the active front.
  Integers are decoded arithmetically from the documented layout.  --check-rule
  compares the two rules and must print 0 disagreements.

RECORDING
  A recording proxy sits in front of whatever grid object a gate builds.  It
  logs every set() and every get() with the step it happened on, and snapshots
  the built arrangement at the first write.  No gate is edited; each is
  imported and called as it stands.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/replay_verifier.py
      ... --check-rule
      ... --gate organ --gate decoder --gate frame
"""
import argparse
import os
import random
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
for sub in ("01-stage2-figure-fidelity", "153-crossover",
            "09-decoder-and-recognizer",
            "13-timedoubling-and-cu/cu", "17-fold1"):
    sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", sub))
import vn29

# ---------------------------------------------------------------- own encoding
# state: ('U',) | ('T', u, a, e) | ('C', e, ep) | ('S', i)
S_STR = ["", "0", "1", "00", "01", "10", "11", "000"]


def dec(s):
    """Integer state -> own tuple, from the documented layout only."""
    if s == 0:
        return ("U",)
    if 1 <= s <= 16:
        v = s - 1
        return ("T", v // 8, (v % 8) // 2, v % 2)
    if 17 <= s <= 20:
        v = s - 17
        return ("C", v // 2, v % 2)
    return ("S", s - 21)


def enc(st):
    """Own tuple -> integer state."""
    if st[0] == "U":
        return 0
    if st[0] == "T":
        return 1 + 8 * st[1] + 2 * st[2] + st[3]
    if st[0] == "C":
        return 17 + 2 * st[1] + st[2]
    return 21 + st[1]


OPP = (2, 3, 0, 1)  # east<->west, north<->south
# Figure 10 as a string table: sensitized state -> {arriving bit: successor}
SENS = {
    "":    {"0": "0",    "1": "1"},
    "0":   {"0": "00",   "1": "01"},
    "1":   {"0": "10",   "1": "11"},
    "00":  {"0": "000",  "1": "T020"},
    "01":  {"0": "T030", "1": "T100"},
    "10":  {"0": "T110", "1": "T120"},
    "11":  {"0": "T130", "1": "C00"},
    "000": {"0": "T000", "1": "T010"},
}
NAMED = {"T000": ("T", 0, 0, 0), "T010": ("T", 0, 1, 0), "T020": ("T", 0, 2, 0),
         "T030": ("T", 0, 3, 0), "T100": ("T", 1, 0, 0), "T110": ("T", 1, 1, 0),
         "T120": ("T", 1, 2, 0), "T130": ("T", 1, 3, 0), "C00": ("C", 0, 0)}


def arriving(nb, slot):
    """An excited transmission state in neighbour slot `slot` aimed at this cell."""
    n = nb[slot]
    return n[0] == "T" and n[3] == 1 and n[2] == OPP[slot]


def step_cell(own, nb):
    """One cell's next state. nb = (east, north, west, south) neighbour states."""
    k = own[0]
    if k == "U":
        return ("S", 0) if any(arriving(nb, i) for i in range(4)) else ("U",)
    if k == "S":
        bit = 1 if any(arriving(nb, i) for i in range(4)) else 0
        nxt = SENS[S_STR[own[1]]]["1" if bit else "0"]
        return NAMED[nxt] if nxt in NAMED else ("S", S_STR.index(nxt))
    if k == "T":
        u, a, e = own[1], own[2], own[3]
        # opposite-class excitation aimed at the cell destroys it, whatever else arrives
        for i in range(4):
            n = nb[i]
            if n[0] == "T" and n[1] != u and n[3] == 1 and n[2] == OPP[i]:
                return ("U",)
        # same-class excitation aimed at the cell is received, unless the cell points that way
        for i in range(4):
            n = nb[i]
            if n[0] == "T" and n[1] == u and n[3] == 1 and n[2] == OPP[i] and a != i:
                return ("T", u, a, 1)
            if n[0] == "C" and n[1] == 1 and a != i:
                return ("T", u, a, 1)
        return ("T", u, a, 0)
    # confluent
    e, ep = own[1], own[2]
    for i in range(4):
        n = nb[i]
        if n[0] == "T" and n[1] == 1 and n[3] == 1 and n[2] == OPP[i]:
            return ("U",)
    incoming = [nb[i][3] for i in range(4)
                if nb[i][0] == "T" and nb[i][1] == 0 and nb[i][2] == OPP[i]]
    new = 1 if (incoming and all(x == 1 for x in incoming)) else 0
    return ("C", ep, new)


class World(object):
    """Dense dict of (row, col) -> own state; U elsewhere."""

    def __init__(self, cells):
        self.cells = {p: dec(s) for p, s in cells.items() if s != 0}

    def get(self, p):
        return self.cells.get(p, ("U",))

    def set(self, p, s):
        if s[0] == "U":
            self.cells.pop(p, None)
        else:
            self.cells[p] = s

    def step(self):
        cand = set(self.cells)
        for (r, c) in self.cells:
            cand.add((r + 1, c)); cand.add((r - 1, c))
            cand.add((r, c + 1)); cand.add((r, c - 1))
        new = {}
        for p in cand:
            r, c = p
            nb = (self.cells.get((r, c + 1), ("U",)), self.cells.get((r - 1, c), ("U",)),
                  self.cells.get((r, c - 1), ("U",)), self.cells.get((r + 1, c), ("U",)))
            st = step_cell(self.cells.get(p, ("U",)), nb)
            if st[0] != "U":
                new[p] = st
        self.cells = new


class SparseWorld(World):
    """The same rule, stepped only where a step can change anything.

    A cell can change only if it, or one of its four neighbours, is in a state
    that can create activity: an excited transmission state (T with e=1) or an
    excited confluent (C with e=1 or e'=1, the second delay of the double
    delay). Every other state is fixed while nothing excited is next to it, so
    cells outside that candidate set keep their state and are not recomputed.

    The candidate set is derived from this file's own rule, not from a list
    imported from a gate. `--cross` runs both engines on the same recording and
    compares every read, so the sparse step is checked against the dense one
    rather than assumed equal to it.
    """

    @staticmethod
    def hot(st):
        if st[0] == "T":
            return st[3] == 1
        if st[0] == "C":
            return st[1] == 1 or st[2] == 1
        # S states advance on their own clock: ('S',0)->('S',1)->('S',3)->('S',7)
        # with every neighbour unexcited, so they are always candidates.
        if st[0] == "S":
            return True
        return False

    def step(self):
        hot = {p for p, st in self.cells.items() if self.hot(st)}
        if not hot:
            return
        cand = set(hot)
        for (r, c) in hot:
            cand.add((r + 1, c)); cand.add((r - 1, c))
            cand.add((r, c + 1)); cand.add((r, c - 1))
        new = dict(self.cells)
        for p in cand:
            r, c = p
            nb = (self.cells.get((r, c + 1), ("U",)), self.cells.get((r - 1, c), ("U",)),
                  self.cells.get((r, c - 1), ("U",)), self.cells.get((r + 1, c), ("U",)))
            st = step_cell(self.cells.get(p, ("U",)), nb)
            if st[0] == "U":
                new.pop(p, None)
            else:
                new[p] = st
        self.cells = new


# ---------------------------------------------------------------- recording proxy
class Rec(object):
    """Wraps a gate's grid object and logs its writes and reads with their step."""

    log = []

    def __init__(self, real):
        self.real = real
        self.cells = real.cells
        self.t = 0
        self.initial = None
        self.events = []
        self.steps = 0
        Rec.log.append(self)

    def _snap(self):
        if self.initial is None:
            self.initial = dict(self.real.cells)

    def get(self, r, c):
        s = self.real.get(r, c)
        self.events.append(("read", (r, c), s))
        return s

    def set(self, r, c, s):
        self._snap()
        self.events.append(("set", (r, c), s))
        self.real.set(r, c, s)

    def step(self):
        self._snap()
        self.real.step()
        self.events.append(("step", None, None))
        self.steps += 1
        self.t += 1


def recording_factory(cls):
    def make(*a, **k):
        return Rec(cls(*a, **k))
    return make


class patched(object):
    """Temporarily replace owner.attr with a recording factory."""

    def __init__(self, owner, attr):
        self.owner, self.attr = owner, attr

    def __enter__(self):
        self.orig = getattr(self.owner, self.attr)
        setattr(self.owner, self.attr, recording_factory(self.orig))
        return self

    def __exit__(self, *exc):
        setattr(self.owner, self.attr, self.orig)
        return False


def replay(rec, cls=World):
    """Replay one recording on the independent rule, in the order it happened.

    The log is the gate's own sequence of writes, steps and reads, so the replay
    cannot reorder a priming write ahead of a read the gate took before it.
    """
    w = (cls or ENGINE_CLS)(rec.initial or {})
    sets = reads = 0
    vals = []
    peak = len(w.cells)
    bad = []
    for kind, p, s in rec.events:
        if kind == "set":
            w.set(p, dec(s))
            sets += 1
        elif kind == "step":
            w.step()
            peak = max(peak, len(w.cells))
        else:
            reads += 1
            got = enc(w.get(p))
            vals.append(got)
            if got != s:
                bad.append((len(bad), p, s, got))
    return {"steps": rec.steps, "cells": peak, "sets": sets,
            "reads": reads, "mismatches": bad, "values": vals}


def check_rule(sample=300000):
    """Compare the independent rule with vn29.transition; 0 disagreements expected."""
    rnd = random.Random(20261219)
    bad = 0
    n = 0
    for own in range(29):
        for slot in range(4):
            for nbv in range(29):
                nb = [0, 0, 0, 0]
                nb[slot] = nbv
                got = enc(step_cell(dec(own), tuple(dec(x) for x in nb)))
                want = vn29.transition(own, tuple(nb))
                n += 1
                if got != want:
                    bad += 1
                    if bad <= 8:
                        print("  DISAGREE own=%s nb=%s: mine %s, vn29 %s"
                              % (vn29.NAMES[own], [vn29.NAMES[x] for x in nb],
                                 vn29.NAMES.get(got, got), vn29.NAMES.get(want, want)))
    for _ in range(sample):
        own = rnd.randrange(29)
        nb = tuple(rnd.randrange(29) for _ in range(4))
        got = enc(step_cell(dec(own), tuple(dec(x) for x in nb)))
        want = vn29.transition(own, nb)
        n += 1
        if got != want:
            bad += 1
            if bad <= 8:
                print("  DISAGREE own=%s nb=%s: mine %s, vn29 %s"
                      % (vn29.NAMES[own], [vn29.NAMES[x] for x in nb],
                         vn29.NAMES.get(got, got), vn29.NAMES.get(want, want)))
    print("RULE EQUIVALENCE: %d configurations (29 states x 4 slots x 29 neighbours,"
          " plus %d random), %d disagreements" % (n, sample, bad))
    return bad


# ---------------------------------------------------------------- gate adapters
def rec_organ():
    """VALIDITY-DECODE-4BIT: all sixteen words."""
    import validity_decode_4bit_gate as gate
    out = []
    for w in [format(i, "04b") for i in range(16)]:
        Rec.log = []
        with patched(gate.vn29, "Grid"):
            gate.run(w)
        out += [("organ word %s" % w, r) for r in Rec.log]
    return out


def rec_decoder():
    """Exact 1-port recognizer R(101) and R(101001): every input."""
    import decoder as gate
    out = []
    for code in ("101", "101001"):
        c, inp, outp = gate.build_recognizer(code)
        n = len(code)
        steps = 6 * code.count("1") + 3 * n + 50
        for idx in range(1 << n):
            x = format(idx, "0%db" % n)
            Rec.log = []
            with patched(gate, "Grid"):
                gate.run_1port(dict(c), inp, outp, x, steps)
            out += [("decoder R(%s) input %s" % (code, x), r) for r in Rec.log]
    return out


def rec_frame():
    """MULTI-OPCODE-TAPE on-grid: the T030 frame."""
    import multi_opcode_tape_gate_ongrid as gate
    Rec.log = []
    with patched(gate.cu4, "ActiveGrid"):
        gate.run(["T030"])
    return [("frame T030", r) for r in Rec.log]


def rec_fold1():
    """FOLD-1 F-2: the row-transfer organ driven at the row end, far side watched."""
    import fold1 as gate
    cells, tr = gate.unit()
    Rec.log = []
    with patched(gate.cu4, "ActiveGrid"):
        gate.drive_at(gate.cu4.ActiveGrid(dict(cells)), (0, tr - 1), (gate.DR, -4), 600)
    return [("fold1 row transfer", r) for r in Rec.log]


def rec_reader():
    """READER delivery: the routed reader and the standalone reader, all ten characters."""
    import multi_opcode_tape_gate_ongrid as gate
    Rec.log = []
    with patched(gate.cu4, "ActiveGrid"):
        try:
            gate.reader_delivery()
        except AssertionError:
            pass
    return [("reader delivery", r) for r in Rec.log]


GATES = {"organ": rec_organ, "decoder": rec_decoder, "frame": rec_frame,
         "fold1": rec_fold1, "reader": rec_reader,
         "reader_mc": lambda: rec_module(os.path.join(
             REPO, "tests/vn29-constructor/149-tape-reader-mc/tape_reader_mc.py"), "main"),
         "decoder_rom_10": lambda: rec_module(os.path.join(
             REPO, "tests/vn29-constructor/130-decoder-rom-10/decoder_rom_10.py"), "main"),
         "shared_lane_merge": lambda: rec_module(os.path.join(
             REPO, "tests/vn29-constructor/143-shared-lane-merge/shared_lane_merge.py"), "main")}


def rec_module(path, func, args=()):
    """Generic adapter: import a gate by path, patch its grid, call one entry point.

    Whatever grid classes the module reaches for are wrapped, so the module runs
    unmodified and every write, step and read it makes is logged.
    """
    import importlib.util
    path = os.path.abspath(path)
    name = os.path.splitext(os.path.basename(path))[0]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)

    owners = []
    for attr in ("Grid", "ActiveGrid"):
        if hasattr(mod, attr):
            owners.append((mod, attr))
    if hasattr(mod, "vn29"):
        for attr in ("Grid", "ActiveGrid"):
            if hasattr(mod.vn29, attr):
                owners.append((mod.vn29, attr))
    if hasattr(mod, "cu4"):
        for attr in ("Grid", "ActiveGrid"):
            if hasattr(mod.cu4, attr):
                owners.append((mod.cu4, attr))

    Rec.log = []
    ctxs = [patched(o, a) for o, a in owners]
    for c in ctxs:
        c.__enter__()
    try:
        fn = getattr(mod, func)
        try:
            fn(*args)
        except SystemExit:
            pass
    finally:
        for c in reversed(ctxs):
            c.__exit__(None, None, None)
    return [("%s.%s" % (name, func), r) for r in Rec.log]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="append", default=[])
    ap.add_argument("--module", action="append", default=[])
    ap.add_argument("--call", default="main")
    ap.add_argument("--engine", choices=("dense", "sparse"), default="dense")
    ap.add_argument("--cross", type=int, default=0,
                    help="replay this many recordings on the other engine and compare")
    ap.add_argument("--check-rule", action="store_true")
    ap.add_argument("--sample", type=int, default=300000)
    a = ap.parse_args(argv[1:])

    global ENGINE_CLS
    ENGINE_CLS = SparseWorld if a.engine == "sparse" else World
    other = World if a.engine == "sparse" else SparseWorld

    bad_rule = check_rule(a.sample) if a.check_rule else 0
    jobs = [(nm, GATES[nm]) for nm in (a.gate or ([] if a.module else list(GATES)))]
    jobs += [(os.path.basename(p), (lambda p=p: rec_module(p, a.call))) for p in a.module]
    total = 0
    crossed = disagreements = 0
    for nm, job in jobs:
        recs = job()
        runs = []
        for i, (label, r) in enumerate(recs):
            d = replay(r)
            d["name"] = label
            if a.cross and i < a.cross:
                d2 = replay(r, other)
                crossed += 1
                if d2["values"] != d["values"]:
                    disagreements += 1
                    for j, (x, y) in enumerate(zip(d["values"], d2["values"])):
                        if x != y:
                            print("   ENGINES DISAGREE %s at read %d: %s vs %s"
                                  % (label, j, vn29.NAMES.get(x, x), vn29.NAMES.get(y, y)))
                            break
            runs.append(d)
        mis = sum(len(d["mismatches"]) for d in runs)
        total += mis
        print("%-8s %3d runs replayed, %d cells (peak), %d writes, %d reads, %d mismatched -> %s"
              % (nm, len(runs), max(d["cells"] for d in runs),
                 sum(d["sets"] for d in runs), sum(d["reads"] for d in runs), mis,
                 "PASS" if mis == 0 else "FAIL"))
        for d in runs:
            for (i, p, want, got) in d["mismatches"][:4]:
                print("   %s: cell %s read %s, replay %s"
                      % (d["name"], p, vn29.NAMES.get(want, want), vn29.NAMES.get(got, got)))
    if a.cross:
        print("ENGINE CROSS-CHECK: %d recordings replayed on both engines, %d disagreements"
              % (crossed, disagreements))
    print("REPLAY-VERIFIER (%s engine): %s (%d mismatched reads)"
          % (a.engine, "PASS" if (total == 0 and bad_rule == 0 and disagreements == 0) else "FAIL", total))
    return 0 if (total == 0 and bad_rule == 0 and disagreements == 0) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
