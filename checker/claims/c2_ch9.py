"""CHK-1 item 2: chapter 9's parity and offset claims.

Two claims live here, because the chapter makes two different kinds of statement and
they earn different badges.

  ch9.chaining-rule    The invariant, the chaining rule that follows from it, and the
                       five-row table's obedience to that rule. The invariant is a
                       consequence of two facts about the rule, and the case split is
                       two colours by four headings, so it is checked completely. The
                       table has five rows and all five are checked. Proved.

  ch9.offset-provenance  That the five rows' offsets are the gates' own geometry. The
                       repository carries one gate body as text (the drawn AND, in
                       open-problems/results/gate_maps.txt), so the branch can derive
                       one row's offset from a body and run the gate at that entry. The
                       other four offsets are taken as printed from packages that are
                       not in the repository. Measured, one row of five, and the gap is
                       the badge.

The AND row is checked the hard way: the body is transcribed from the repository's own
ASCII map, the offset is computed from the body's entry and input pair, the gate is run
at that entry for all four input pairs, and the published counts 124, 124, 132, 224 have
to come out. The control is the same run with the drawing's blank row left open, which
gives 390 on the last pair: the check can fail, and the repository's own gate_sweeps.txt
records that it does.
"""

import os
import random

from claims import mutants
from lib import ant, badge, registry, rule
from lib.badge import BOUNDED, MEASURED, OPEN, PROVED, Control, Result

vn29 = rule.load()["vn29"]
REPO = rule.REPO
GATE_MAPS = os.path.join(REPO, "tests", "langton-ant", "open-problems", "results", "gate_maps.txt")

# The five rows of chapter 9's table: name, printed offset, printed value, printed verdict.
ROWS = [
    ("drawn AND (left to right)",        (-8, 5),   -3,  True),
    ("drawn NOT (left to right)",        (-9, 6),   -3,  True),
    ("mirrored NOT (right to left)",     (10, 6),   16,  False),
    ("mirrored OR (right to left)",      (17, 5),   22,  False),
    ("rotated 180 NOT (right to left)",  (10, -6),  4,   False),
]

# The forbidden state of the two-row corridor, chapter 9.
TARGET = (19, 27, ant.W)


# ----------------------------------------------------------------- ch9.chaining-rule
@registry.claim(
    id="ch9.chaining-rule",
    statement=("(x+y) - heading is invariant along any run, so a gate chains under a "
               "register exactly when (xe - x1) + (ye - r) is odd, and the five drawn "
               "and derived gates sort by that parity as chapter 9's table prints."),
    claimed=PROVED,
    obligation="the invariant from the rule over all 2 colours x 4 headings, and all five table rows",
    source="paper/where-von-neumann-stopped.md ch. 9 (the invariant, the chaining rule, the table)",
)
def ch9_chaining_rule():
    # --- PAR-1: the invariant, from the rule, over the complete case split.
    cases = []
    for colour in (0, 1):                 # 0 white, 1 black
        for d in range(4):
            d2 = (d + 1) % 4 if colour == 0 else (d + 3) % 4     # white right, black left
            cases.append(dict(colour=colour, d=d, d2=d2,
                              heading_flips=(d2 - d) % 2 == 1,
                              step_flips=(ant.DX[d2] + ant.DY[d2]) % 2 != 0))
    bad = [c for c in cases if not (c["heading_flips"] and c["step_flips"])]

    # Control: a walker that steps without turning. Its heading parity does not flip,
    # so the invariant must break, and it does within a few dozen steps.
    broke_at = None
    for t, x, y, d in ant.run(set(), (0, 0), ant.N, 200, rule="no_turn"):
        if t > 1 and ant.parity_class(x, y, d) != 0:
            broke_at = t
            break
    control_derivation = Control(
        "a walker that steps without turning breaks the invariant",
        red=broke_at is not None,
        detail="broke at step %s" % broke_at if broke_at else "did not break: the check is blind",
    )

    res_par1 = Result(
        name="PAR-1",
        label="invariant from the rule, all 2 colours x 4 headings",
        support=PROVED,
        scope="the rule's whole case split: two cell colours by four headings",
        domain=8,
        visited=len(cases),
        expected="8 of 8",
        observed="%d of 8" % (len(cases) - len(bad)),
        ok=not bad,
        controls=[control_derivation],
        note="a turn is +-1 mod 4 and a step changes x+y by +-1, so both parities flip together",
    )

    # --- PAR-2: the run. Corroboration for the derivation, at the paper's own scale.
    rng = random.Random(20261215)
    lattices = []
    for _ in range(300):
        dens = 0.05 + 0.55 * rng.random()
        cells = {(x, y) for x in range(24) for y in range(24) if rng.random() < dens}
        lattices.append(cells)
    states = 0
    violations = 0
    wrong_violations = 0
    for cells in lattices:
        for (sx, sy, hd) in ant.legal_starts():
            cls = ant.parity_class(sx, sy, hd)
            for t, x, y, d in ant.run(cells, (sx, sy), hd, 400):
                states += 1
                if ant.parity_class(x, y, d) != cls:
                    violations += 1
                if ant.parity_class(x, y, d) != (cls + 1) % 2:
                    wrong_violations += 1
    control_wrong_invariant = Control(
        "the wrong invariant (x+y)-heading = 1 fails on the real rule",
        red=wrong_violations > 0,
        detail="%s violations of the wrong invariant in %s states"
               % (format(wrong_violations, ","), format(states, ",")),
    )
    res_par2 = Result(
        name="PAR-2",
        label="path states checked, 300 lattices x 4 starts",
        support=MEASURED,
        scope="1,200 runs of 400 steps on random lattices, seed 20261215",
        domain=states,
        visited=states,
        expected="0 violations",
        observed="%d" % violations,
        ok=(violations == 0),
        controls=[control_wrong_invariant],
        corroborating=True,
    )

    # --- PAR-3: the state the corridor was trying to reach is not an ant state.
    cls_target = ant.parity_class(*TARGET)
    cls_legal = ant.parity_class(19, 27, ant.N)
    control_target = Control(
        "the same test calls a legal state legal",
        red=(cls_legal == 0 and cls_target != 0),
        detail="(19,27) north is class %d, (19,27) west is class %d" % (cls_legal, cls_target),
    )
    res_par3 = Result(
        name="PAR-3",
        label="(19,27) west is outside the class every run stays in",
        support=PROVED,
        scope="the conserved class of one named state",
        domain=1,
        visited=1,
        expected="class 1",
        observed="class %d" % cls_target,
        ok=(cls_target != 0),
        controls=[control_target],
        note="19+27 = 46 is even and west is 3, so the state violates (x+y) = heading mod 2",
    )

    # --- PAR-4: and no run reaches it. Corroboration, not the proof.
    hits = 0
    found_start = 0
    for cells in lattices[:300]:
        for (sx, sy, hd) in ant.legal_starts():
            for t, x, y, d in ant.run(cells, (sx, sy), hd, 400):
                if (x, y, d) == TARGET:
                    hits += 1
                if (x, y, d) == (sx, sy, hd):
                    found_start += 1
    control_reach = Control(
        "the same search does find a state the ant occupies",
        red=found_start > 0,
        detail="%s hits on the start state, so a miss on the target is not a broken search"
               % format(found_start, ","),
    )
    res_par4 = Result(
        name="PAR-4",
        label="runs that arrive at (19,27) west",
        support=MEASURED,
        scope="1,200 runs of 400 steps, seed 20261215",
        domain=1200,
        visited=1200,
        expected="0 arrivals",
        observed="%d" % hits,
        ok=(hits == 0),
        controls=[control_reach],
        corroborating=True,
    )

    # --- OFF-1, OFF-2: the five rows obey the rule.
    values = [((ox + oy), printed) for (_n, (ox, oy), printed, _c) in ROWS]
    arithmetic_ok = all(v == printed for v, printed in values)

    def rule_says(value):
        return value % 2 == 1

    obey = [(name, printed, chains, rule_says(printed)) for (name, _o, printed, chains) in ROWS]
    disobey = [r for r in obey if r[2] != r[3]]

    # Control A: the even rule contradicts the table.
    even_disagreements = [r for r in obey if r[2] != (r[1] % 2 == 0)]
    control_even = Control(
        "the opposite rule (even chains) contradicts the table",
        red=len(even_disagreements) > 0,
        detail="%d of %d rows flip" % (len(even_disagreements), len(obey)),
    )
    # Control B: perturbing one printed value by one flips that row's verdict.
    perturbed = (ROWS[2][2] + 1)
    control_perturb = Control(
        "one value moved by 1 flips its row's verdict",
        red=rule_says(perturbed) != rule_says(ROWS[2][2]),
        detail="%d -> %d changes the rule's answer for the mirrored NOT"
               % (ROWS[2][2], perturbed),
    )

    res_off1 = Result(
        name="OFF-1",
        label="five rows: printed value = (xe-x1)+(ye-r)",
        support=PROVED,
        scope="all five rows of chapter 9's table",
        domain=5,
        visited=5,
        expected="5 of 5",
        observed="%d of 5" % sum(1 for v, p in values if v == p),
        ok=arithmetic_ok,
        controls=[control_perturb],
        note="offsets as printed: " + "; ".join("%s %+d%+d" % (n, o[0], o[1]) for n, o, _p, _c in ROWS),
    )
    res_off2 = Result(
        name="OFF-2",
        label="five rows: chains exactly when the value is odd",
        support=PROVED,
        scope="all five rows of chapter 9's table",
        domain=5,
        visited=5,
        expected="5 of 5 obey",
        observed="%d of 5" % (5 - len(disobey)),
        ok=not disobey,
        controls=[control_even],
        note="; ".join("%s %+d %s" % (n, p, "chains" if c else "no") for n, p, c, _r in obey),
    )

    return [res_par1, res_par2, res_par3, res_par4, res_off1, res_off2]


# ------------------------------------------------------------- ch9.offset-provenance
@registry.claim(
    id="ch9.offset-provenance",
    statement=("The five offsets in chapter 9's table are the gates' own geometry, not "
               "values chosen to fit the rule."),
    claimed=MEASURED,
    obligation="a body in the repository, its offset derived from that body, and the gate run at that entry",
    source="paper/where-von-neumann-stopped.md ch. 9; tests/langton-ant/open-problems/results/gate_maps.txt",
)
def ch9_offset_provenance():
    body, nx, ny = _read_and_gate()
    entry, x1, r = (0, 5), 8, 0
    value = (entry[0] - x1) + (entry[1] - r)

    closed = _close_rows(body, [20])
    cases = ((0, 0), (0, 1), (1, 0), (1, 1))
    counts = [_run_and(body=closed, bits=b, nx=nx, ny=ny) for b in cases]
    open_counts = [_run_and(body=body, bits=b, nx=nx, ny=ny) for b in cases]

    published = [124, 124, 132, 224]
    control_open_row = Control(
        "the drawing's blank row left open breaks the published counts",
        red=open_counts[3] != published[3],
        detail="last pair gives %s open against %s closed" % (open_counts[3], published[3]),
    )
    res = Result(
        name="OFF-3",
        label="drawn AND: offset derived from the body, gate run at that entry",
        support=MEASURED,
        scope="one gate body present in the repository (the drawn AND)",
        domain=1,
        visited=1,
        expected="offset -3 odd",
        observed="%+d, %s" % (value, counts),
        ok=(value == -3 and value % 2 == 1 and counts == published),
        controls=[control_open_row],
        note=("entry %s, input pair left cell x1=%d at row r=%d; the other four rows' "
              "offsets are printed from packages not in this repository" % (entry, x1, r)),
    )
    return [res]


def _read_and_gate():
    """Transcribe the drawn AND from the repository's ASCII gate map."""
    section = None
    rows = {}
    with open(GATE_MAPS) as fh:
        for line in fh:
            if line.startswith("== "):
                section = line[3:].split()[0]
                continue
            if section == "AND" and line.strip() and line.strip()[0].isdigit():
                idx, grid = line.split()[0], line.split()[1]
                rows[int(idx)] = grid
    if not rows:
        raise RuntimeError("no AND map in %s" % GATE_MAPS)
    body = {(x, y) for y, g in rows.items() for x, ch in enumerate(g) if ch == "#"}
    return body, 29, 24          # the map is a 28x23 lattice: 29 and 24 lattice lines


def _close_rows(body, rows):
    """Drop blank lattice rows: the drawing's dashed breaks."""
    out = set()
    for (x, y) in body:
        out.add((x, y - sum(1 for r in rows if y > r)))
    return out


def _run_and(body, bits, nx, ny, cap=200000):
    """One ant through the gate; drawn cells turn right, empty turns left (chapter 8).

    The drawn AND has two 2-cell input registers, (8,0),(9,0) and (16,0),(17,0), and a
    bit is written to both cells of its register. The four input pairs are the four
    combinations of the two bits.
    """
    grid = {c: 1 for c in body}
    in1, in2 = bits
    for c, b in zip(((8, 0), (9, 0), (16, 0), (17, 0)), (in1, in1, in2, in2)):
        grid[c] = b
    x, y, d = 0, 5, ant.E
    for t in range(1, cap + 1):
        c = grid.get((x, y), 0)
        d = (d + 3) % 4 if c == 0 else (d + 1) % 4
        grid[(x, y)] = 1 - c
        x += ant.DX[d]
        y += ant.DY[d]
        if x > nx - 2 or x < 0 or y < 0 or y > ny - 2:
            return t
    return None
