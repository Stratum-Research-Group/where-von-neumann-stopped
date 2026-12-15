"""corpus.py -- the frozen patterns every gate runs on.

Provenance of each pattern is stated where it is defined.  Nothing here is a
guess about von Neumann's machine: three of the five are transcriptions the
paper itself names, and the two generated ones are seeded so they are the same
on every machine.
"""
import random

from vn29 import C, T, U, DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN

# --- 1. the crossing organ, Figure 42(a), 8 x 8, 56 live cells ------------
# Chapter 23 counts this organ as one of the three that transcribe as printed;
# the pattern is the one the paper's own time-doubling attempt runs on
# (tests/vn29-constructor/02-standalone-crossing-arm-timedoubling/timedoubling.py
# at 6d113f8), and chapter 26 benchmarks both engines on this channel.
_CROSSING_ROWS = [
    "C10  dn  rt  rt  C   lf  C10 dn",
    "eu   C01 up  .   .   up  eu  C01",
    "rt   rt  C   rt  rt  C   rt  dn",
    "C    .   up  C10 dn  up  .   dn",
    "dn   .   up  eu  C01 up  .   C",
    "rt   rt  C   rt  rt  C   rt  up",
    "C10  dn  up  .   .   up  C10 dn",
    "eu   C01 up  C   rt  up  eu  C01",
]
_TOK = {"C10": C(1, 0), "C01": C(0, 1), "C": C(0, 0),
        "rt": T(0, DIR_RIGHT, 0), "up": T(0, DIR_UP, 0),
        "lf": T(0, DIR_LEFT, 0), "dn": T(0, DIR_DOWN, 0),
        "eu": T(0, DIR_UP, 1), ".": U}


def crossing():
    cells = {}
    for r, row in enumerate(_CROSSING_ROWS):
        for c, tok in enumerate(row.split()):
            if _TOK[tok] != U:
                cells[(r, c)] = _TOK[tok]
    return cells


# --- 2. the direct-process configuration, Figure 12, time 0 ---------------
# Chapter 23: "5 live cells at t=0 and 12 at t=40", growing a channel to the
# right at one new cell every five steps.  Frame transcribed in
# tests/vn29-constructor/01-stage2-figure-fidelity/fig12.py at 6d113f8.
def fig12():
    return {(0, 0): T(0, 0, 0), (0, 1): C(1, 0), (0, 2): T(0, 0, 0),
            (1, 0): T(0, 1, 0), (1, 1): T(0, 2, 0)}


# --- 3. the constructing arm's horizontal advance, Figure 45(a) -----------
# Chapter 24: A1 B1 C1 / A2 B2 C2 with the s port on the left.  The initial
# block is Figure 45(a) as the paper's own transcription records it
# (tests/vn29-constructor/01-stage2-figure-fidelity/arm3.py at 6d113f8).
def arm45():
    return {(0, 0): T(1, DIR_RIGHT, 0), (0, 1): T(1, DIR_RIGHT, 0),
            (1, 0): T(0, DIR_RIGHT, 0), (1, 1): T(0, DIR_UP, 0),
            (0, -1): T(1, DIR_RIGHT, 0)}


# --- 4. a seeded 16 x 16 quiescent pattern -------------------------------
# Not from the paper.  It is here so that the exactness gates do not rest on
# three hand-transcribed organs alone.  Quiescent states only, so it is a legal
# initially quiescent automaton in Burks' sense (chapter 24).
def random16(seed=20261215, side=16):
    rnd = random.Random(seed)
    cells = {}
    for r in range(side):
        for c in range(side):
            if rnd.random() < 0.85:
                u = rnd.randint(0, 1)
                a = rnd.randint(0, 3)
                cells[(r, c)] = C(0, 0) if rnd.random() < 0.1 else T(u, a, 0)
    return cells


# --- 5. the 6,329-cell stand-in for the scale projection ------------------
# Chapter 26 puts the nearest working constructor at 6,329 cells and 6.34e10
# steps.  This is a block of exactly 6,329 live cells in quiescent states, in
# an 80 x 80 field, generated from a fixed seed.  It is a stand-in for the
# scale of that machine, not a transcription of it, and the package says so
# wherever the projection is quoted.
def standin6329(seed=20261215, side=80, live=6329):
    rnd = random.Random(seed)
    cells = {}
    n = 0
    for r in range(side):
        for c in range(side):
            if n >= live:
                break
            u = rnd.randint(0, 1)
            a = rnd.randint(0, 3)
            cells[(r, c)] = C(rnd.randint(0, 1), 0) if rnd.random() < 0.1 else T(u, a, 0)
            n += 1
        if n >= live:
            break
    return cells


PATTERNS = {"crossing": crossing, "fig12": fig12, "arm45": arm45,
            "random16": random16, "standin6329": standin6329}


def translate(cells, dr, dc):
    return {(r + dr, c + dc): s for (r, c), s in cells.items()}


def digest(cells):
    import hashlib
    items = sorted((r, c, s) for (r, c), s in cells.items())
    h = hashlib.sha256()
    for r, c, s in items:
        h.update(b"%d,%d,%d;" % (r, c, s))
    return h.hexdigest()[:16]
