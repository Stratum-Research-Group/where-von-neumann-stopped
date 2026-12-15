"""CHK-1 item 1: the E0 closure, by exhaustion over 5,153,632 neighbourhoods.

The claim. Let E0 be the seven states that hold an ordinary-capable excitation,
E0 = {T_{0,a,1} : a in 0..3} union {C_01, C_10, C_11}. If every cell in a neighbourhood
is outside E0, the successor of that neighbourhood is outside E0. The paper's badge is
proven, and the proof is exhaustion over the 22^5 = 5,153,632 tuples whose five states
are all E0-free.

What makes this a proof rather than a sample is that the domain is finite, complete and
visited in full. The check therefore asserts the count as well as the result: a sweep
that visits 5,000,000 of 5,153,632 tuples reports a partial sweep, its support is
capped at bounded, and the claim comes out open. That is the whole reason the count is
printed next to the answer.

Three controls, all of which must go red first:

  * the same detector over the full 29^5 domain, where E0 states are allowed in the
    neighbourhood, must find tuples that map into E0. If it finds none, the detector
    cannot see a violation and the zero it reports for E0-free tuples means nothing.
  * a rule in which the confluent's first delay register is dropped must produce E0
    members from E0-free neighbourhoods.
  * a rule in which a quiescent confluent excites its neighbours must do the same.
"""

from claims import mutants, sweep
from lib import badge, registry, rule
from lib.badge import BOUNDED, MEASURED, OPEN, PROVED, Control, Result

vn29 = rule.load()["vn29"]

DOMAIN = sweep.DOMAIN            # 29^5
FREE_DOMAIN = sweep.FREE_DOMAIN  # 22^5


@registry.claim(
    id="e0.closure",
    statement=("If a cell and its four neighbours are all outside E0, the cell's "
               "successor is outside E0, for every such neighbourhood."),
    claimed=PROVED,
    obligation="exhaustion over all 22^5 E0-free (self, E, N, W, S) tuples, count printed",
    source="paper/where-von-neumann-stopped.md ch. 2 (E0) and ch. 23 (the closure)",
)
def e0_closure():
    s = sweep.full_sweep(verbose=True)

    # The controls are computed first, deliberately, and reported before the result.
    control_detector = Control(
        "detector sees a violation outside the E0-free sub-domain",
        red=s["into_e0"] > 0,
        detail="%s of %s tuples map into E0 when E0 states are allowed in the "
               "neighbourhood; first is %s"
               % (format(s["into_e0"], ","), format(s["total"], ","),
                  _show(s["witness"])),
    )

    m1 = sweep.first_violation(mutants.confluent_forces_excitation,
                               self_states=(vn29.C(0, 0),))
    control_m1 = Control(
        "mutant: confluent forces its present excitation",
        red=m1["found"],
        detail=("first E0 successor at tuple %s: %s"
                % (format(m1["at"], ","), _show(m1["tuple"] + (m1["successor"],))))
               if m1["found"] else "no E0 successor found in %s tuples" % format(m1["at"], ","),
    )

    m2 = sweep.first_violation(mutants.quiescent_confluent_excites,
                               self_states=(vn29.T(0, 0, 0),))
    control_m2 = Control(
        "mutant: quiescent confluent excites its neighbours",
        red=m2["found"],
        detail=("first E0 successor at tuple %s: %s"
                % (format(m2["at"], ","), _show(m2["tuple"] + (m2["successor"],))))
               if m2["found"] else "no E0 successor found in %s tuples" % format(m2["at"], ","),
    )

    res = Result(
        name="E0-1",
        label="E0-free neighbourhoods, all visited",
        support=PROVED,
        scope="all 22^5 tuples with self and four neighbours drawn from the 22 E0-free states",
        domain=FREE_DOMAIN,
        visited=FREE_DOMAIN if s["total"] == DOMAIN else 0,
        expected="%s visited, 0 successors in E0" % format(FREE_DOMAIN, ","),
        observed="%s visited, %s successors in E0"
                 % (format(FREE_DOMAIN if s["total"] == DOMAIN else 0, ","),
                    format(s["e0_violations"], ",")),
        ok=(s["e0_violations"] == 0 and s["total"] == DOMAIN),
        controls=[control_detector, control_m1, control_m2],
        note="E0 = %s; 22 E0-free states of 29"
             % ", ".join(sweep.state_name(x) for x in s["e0_states"]),
    )
    return [res]


def _show(t):
    if not t:
        return "-"
    return "%s -> %s" % ("(%s)" % ", ".join(sweep.state_name(x) for x in t[:5]),
                         sweep.state_name(t[5]))
