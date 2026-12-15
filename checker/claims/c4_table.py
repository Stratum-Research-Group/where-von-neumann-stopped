"""CHK-1 item 4: the 29-state transition table, completeness and the book's own table.

Two things are being checked, and they are different.

  Completeness.  The rule is a function of five states, so its domain is 29^5 =
  20,511,149 tuples. The table is complete when every tuple has a successor inside the
  alphabet: no state, and no neighbourhood, falls off the table. That is a finite
  statement and it is settled by visiting the whole domain.

  Consistency with the book's printed table.  Page 275 of Burks prints the complete
  table of pulse sequences into a cell in state U and the state each produces, nine
  rows. Chapter 3 says all nine were run nine for nine. The branch runs them again, from
  the rule, and the claim is exactly as wide as the book's table: nine rows, nine
  checked. It is not a claim about the parts of Figure 9 that the book states in prose
  rather than in a table (kill dominance, the confluent's conjunction); those are
  chapter 22's batteries' business and this check does not touch them.

Controls, and the second one is the reason this check exists:

  * a table with a hole in it, where the unexcitable state's growth returns S(8) = 29,
    must be caught by the completeness sweep.
  * a growth tree in which 1111 produces special-down instead of the confluent must
    fail the book's table. That is the class of reading that still grows, still passes
    pulses, and is caught only by the table the book prints.
"""

from claims import mutants, sweep
from lib import badge, registry, rule
from lib.badge import BOUNDED, MEASURED, OPEN, PROVED, Control, Result

vn29 = rule.load()["vn29"]
U = vn29.U
T = vn29.T

# Burks p. 275: the nine pulse sequences into a cell in state U, and the state each
# produces. Chapter 3's table, transcribed.
BOOK = (
    ("10000", vn29.T(0, 0, 0), "ordinary-right"),
    ("10001", vn29.T(0, 1, 0), "ordinary-up"),
    ("1001",  vn29.T(0, 2, 0), "ordinary-left"),
    ("1010",  vn29.T(0, 3, 0), "ordinary-down"),
    ("1011",  vn29.T(1, 0, 0), "special-right"),
    ("1100",  vn29.T(1, 1, 0), "special-up"),
    ("1101",  vn29.T(1, 2, 0), "special-left"),
    ("1110",  vn29.T(1, 3, 0), "special-down"),
    ("1111",  vn29.C(0, 0),    "confluent"),
)

WIRE_W = T(0, 0, 0)     # the wire cell west of the target, pointing east at it
WIRE_E = T(0, 0, 1)     # the same cell, excited: one pulse arrives


def drive(word, transition, settle=6):
    """Drive a pulse sequence into a cell in state U and return the state it ends in.

    The target sits at the origin with one wire cell to its west. The wire is set to
    excited for a 1 and quiescent for a 0, and the target's next state is the rule's
    answer for (target, east, north, west, south). No grid is needed: every neighbour
    of the target other than the wire is U for the whole run.
    """
    target = U
    for ch in word:
        wire = WIRE_E if ch == "1" else WIRE_W
        target = transition(target, (U, U, wire, U))
    for _ in range(settle):
        target = transition(target, (U, U, WIRE_W, U))
    return target


@registry.claim(
    id="vn29.table",
    statement=("The 29-state transition rule is total on all 29^5 (self, E, N, W, S) "
               "tuples, and reproduces the book's printed growth table nine rows for nine."),
    claimed=MEASURED,
    obligation="every tuple in the domain visited, and every row of the book's table run",
    source="paper/where-von-neumann-stopped.md ch. 3 (the nine cases) and ch. 22 (the rule)",
)
def vn29_table():
    # --- TBL-1: the book's table, nine rows.
    got = [(w, drive(w, vn29.transition)) for w, _s, _n in BOOK]
    mismatches = [(w, s, g) for (w, s, _n), (_w, g) in zip(BOOK, got) if s != g]

    # Control A: the reading the paper's own correction records as wrong, that a single
    # special pulse ends as T110. On this rule it ends at T000, so the expectation
    # matters and the comparison is not blind.
    single = drive("1", vn29.transition)
    control_wrong_reading = Control(
        "the wrong reading, one special pulse ends T110, is refused",
        red=(single != vn29.T(1, 1, 0)),
        detail="one pulse ends %s, not T110" % sweep.state_name(single),
    )
    # Control B: a growth tree with 1111 wrong must fail the table.
    mutant_mismatches = [(w, s, drive(w, mutants.growth_tree_wrong_last_case))
                         for w, s, _n in BOOK
                         if drive(w, mutants.growth_tree_wrong_last_case) != s]
    control_tree = Control(
        "a tree where 1111 grows special-down fails the book's table",
        red=len(mutant_mismatches) > 0,
        detail="mismatches on %s" % ", ".join(w for w, _s, _g in mutant_mismatches),
    )
    res_book = Result(
        name="TBL-1",
        label="book p.275: nine pulse sequences, nine states",
        support=PROVED,
        scope="every row the book prints",
        domain=len(BOOK),
        visited=len(got),
        expected="9 of 9",
        observed="%d of %d" % (len(got) - len(mismatches), len(got)),
        ok=not mismatches,
        controls=[control_wrong_reading, control_tree],
        note="; ".join("%s->%s" % (w, sweep.state_name(g)) for w, g in got),
    )

    # --- TBL-2: completeness, over the whole domain.
    s = sweep.full_sweep()
    hole = sweep.totality_hole(mutants.sensitized_index_off_by_one)
    control_hole = Control(
        "a table with a hole (U growth returns 29) is caught",
        red=hole["found"],
        detail=("successor %r at tuple %s: %s"
                % (hole["successor"], format(hole["at"], ","),
                   "(%s)" % ", ".join(sweep.state_name(x) for x in hole["tuple"])))
               if hole["found"] else "no hole found in %s tuples" % format(hole["at"], ","),
    )
    unreached = sorted(set(range(29)) - s["successors"])
    res_total = Result(
        name="TBL-2",
        label="every (self, E, N, W, S) tuple has a successor in 0..28",
        support=PROVED,
        scope="all 29^5 tuples",
        domain=sweep.DOMAIN,
        visited=s["total"],
        expected="%s visited, 0 outside the alphabet" % format(sweep.DOMAIN, ","),
        observed="%s visited, %s outside" % (format(s["total"], ","), s["out_of_range"]),
        ok=(s["total"] == sweep.DOMAIN and s["out_of_range"] == 0),
        controls=[control_hole],
        note=("all 29 states are produced by some tuple" if not unreached else
              "never produced as a successor: %s" % ", ".join(sweep.state_name(x) for x in unreached)),
    )

    return [res_book, res_total]
