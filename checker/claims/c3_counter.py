"""CHK-1 item 3: the counter's period law.

Two laws, one claim, because they are one mechanism seen at two scales.

  The clock.  A closed rectangle of ordinary transmission cells with one confluent in
  it has period 2(w+h) - 3: the perimeter, 2(w+h) - 4, plus one, because the confluent
  costs three steps where the transmission cell it replaces costs one and its three
  include the step that cell would have spent. The excess is 1 at every size.

  The counter.  The pulse goes out to the far gate and comes back, so the period has to
  cover the return, and the read is clean when P >= L_fwd(N) + L_ret(N) + 20, with
  L_ret = 23 + 22(N-1) and L_fwd 11 at N = 1 and 10 + 22(N-1) above it. That is
  P_read(N) = 44N + 9 for N >= 2 and 54 at N = 1. Every block is fully back to C00 at
  P >= L_fwd + L_ret + 24.

The repository ships the three-stage counter only. The branch therefore builds counters
at N = 1, 2, 3, 4 with lib/counterrig.buildN, and does not trust that generalisation on
its own word: buildN(3) must be cell-for-cell identical to the repository's own build3
before it is allowed to speak for any other N. That is CPL-2, and if it fails the branch
reports the N = 3 instance only.

An N-stage counter counts 0..N at the pulse boundary and recycles, so the readout it has
to produce is 0, 1, ..., N, 0, ... A one-stage counter toggles 0, 1, 0, 1; a four-stage
one runs 0, 1, 2, 3, 4, 0, 1. The check asserts the cycle for the N it is running, over
N+2 boundaries, which is more than one full cycle and enough that a short coincidence
cannot pass as a count.

Controls, and each one has to go red first:

  * the naive rule, period = perimeter, must disagree with the measurement at every size
    it is tried at. If it agreed, the +1 would be doing no work.
  * one period below the relation the readout must be wrong. The law is a threshold, so
    the check has to be able to report the failing side, not only the passing one.
  * buildN(2) must not be identical to build3, or the identity test in CPL-2 is blind.
  * a closed form with the wrong per-stage pitch must be rejected by the L_ret
    comparison, or that comparison is comparing a number with itself.
"""

from lib import badge, counterrig, registry, rule
from lib.badge import BOUNDED, MEASURED, OPEN, PROVED, Control, Result

vn29 = rule.load()["vn29"]
M = counterrig.M

LOOP_SIZES = ((3, 3), (5, 4), (8, 4), (11, 6), (13, 7), (15, 4), (9, 9))
STAGES = (1, 2, 3, 4)


def closed_form(N):
    L_fwd = 11 if N == 1 else 10 + 22 * (N - 1)
    L_ret = 23 + 22 * (N - 1)
    return L_fwd, L_ret


def first_odd_at_least(n):
    return n if n % 2 else n + 1


def expected_reads(N):
    """An N-stage counter reads 0..N at the boundary and recycles."""
    return [i % (N + 1) for i in range(N + 2)]


@registry.claim(
    id="counter.period-law",
    statement=("A loop with one confluent has period 2(w+h)-3, and the N-stage counter "
               "reads a clean zero when P >= L_fwd(N) + L_ret(N) + 20."),
    claimed=MEASURED,
    obligation="the loop period at named sizes, and the switch measured on both sides at each N",
    source="paper/where-von-neumann-stopped.md ch. 23 (the counter) and ch. 35 (the corrected condition)",
)
def counter_period_law():
    # --- CPL-1: the loop period law, measured.
    measured = []
    naive_wrong_at = []
    for (w, h) in LOOP_SIZES:
        hits, diffs = counterrig.loop_period(w, h)
        steady = len(diffs) >= 3 and len(set(diffs)) == 1
        got = diffs[0] if diffs else None
        law = 2 * (w + h) - 3
        measured.append(dict(w=w, h=h, law=law, got=got, steady=steady, diffs=diffs[:3]))
        if got is not None and got != 2 * (w + h) - 4:
            naive_wrong_at.append((w, h))

    control_naive = Control(
        "the naive rule, period = perimeter, is wrong at every size",
        red=len(naive_wrong_at) == len(LOOP_SIZES),
        detail="disagrees at %d of %d sizes" % (len(naive_wrong_at), len(LOOP_SIZES)),
    )
    ok_loop = all(m["steady"] and m["got"] == m["law"] for m in measured)
    res_loop = Result(
        name="CPL-1",
        label="loop period = 2(w+h)-3",
        support=MEASURED,
        scope="%d loop sizes, each run to six periods" % len(LOOP_SIZES),
        domain=len(LOOP_SIZES),
        visited=len(measured),
        expected="7 of 7",
        observed="%d of 7" % sum(1 for m in measured if m["got"] == m["law"]),
        ok=ok_loop,
        controls=[control_naive],
        note="; ".join("%dx%d -> %s" % (m["w"], m["h"], m["got"]) for m in measured),
    )

    # --- CPL-2: the generalisation is the repository's own build at N = 3.
    b3 = M.build3(73, 4, 0, True)
    n3 = counterrig.buildN(3, 73, 4, 0, True)
    control_identity = Control(
        "buildN(2) is not build3, so the identity test can fail",
        red=(counterrig.buildN(2, 73, 4, 0, True) != b3),
        detail="%d cells against %d" % (len(counterrig.buildN(2, 73, 4, 0, True)), len(b3)),
    )
    res_identity = Result(
        name="CPL-2",
        label="buildN(3) is chain4_measure.build3, cell for cell",
        support=PROVED,
        scope="every cell of the 73x4 three-stage build",
        domain=len(b3),
        visited=len(n3),
        expected="460 identical",
        observed="%d %s" % (len(n3), "identical" if n3 == b3 else "differ"),
        ok=(n3 == b3),
        controls=[control_identity],
        note="the generalisation earns its authority here or it does not speak for other N",
    )

    # --- CPL-3: the sizing relation, at the relation and on the failing side.
    rows = []
    below_wrong = []
    exact = []
    for N in STAGES:
        Lf_cf, Lr_cf = closed_form(N)
        P_rel = first_odd_at_least(Lf_cf + Lr_cf + 20)
        at = counterrig.reads_at(N, P_rel)
        below = counterrig.reads_at(N, P_rel - 2)
        want = expected_reads(N)
        clean = at["reads"][:len(want)] == want
        bad_below = below["reads"][:len(want)] != want
        below_wrong.append(bad_below)
        # Where is the switch really? Walk down from the relation while it stays clean.
        switch = P_rel
        probe = P_rel
        while switch > P_rel - 8:
            probe -= 2
            r = counterrig.reads_at(N, probe)
            if r["reads"][:len(want)] == want:
                switch = probe
            else:
                break
        exact.append(switch == P_rel)
        rows.append(dict(N=N, P_rel=P_rel, switch=switch, clean=clean, bad_below=bad_below,
                         Lf=at["L_fwd"], Lr=at["L_ret"], Lf_cf=Lf_cf, Lr_cf=Lr_cf,
                         reads_at=at["reads"][:len(want)], want=want,
                         reads_below=below["reads"][:len(want)]))

    control_below = Control(
        "one period below the relation the readout is wrong",
        red=all(below_wrong),
        detail="; ".join("N=%d P=%d -> %s" % (r["N"], r["P_rel"] - 2, r["reads_below"])
                         for r in rows),
    )
    # The relation is a sufficient bound. It is exact where the switch sits on it.
    support = MEASURED if all(exact) else BOUNDED
    res_sizing = Result(
        name="CPL-3",
        label="sizing relation: clean at L_fwd+L_ret+20, wrong below",
        support=support,
        scope="N = 1, 2, 3, 4, at the relation, two below it, and down to the real switch",
        domain=len(STAGES),
        visited=len(rows),
        expected="4 of 4 clean at the relation",
        observed="%d of 4" % sum(1 for r in rows if r["clean"]),
        ok=all(r["clean"] and r["bad_below"] for r in rows),
        controls=[control_below],
        note="; ".join("N=%d relation %d, switch %d" % (r["N"], r["P_rel"], r["switch"])
                       for r in rows),
    )
    res_forms = Result(
        name="CPL-4",
        label="L_fwd and L_ret measured against their closed forms",
        support=MEASURED,
        scope="N = 1, 2, 3, 4",
        domain=len(STAGES),
        visited=len(rows),
        expected="4 of 4",
        observed="%d of 4" % sum(1 for r in rows
                                 if r["Lf"] == r["Lf_cf"] and r["Lr"] == r["Lr_cf"]),
        ok=all(r["Lf"] == r["Lf_cf"] and r["Lr"] == r["Lr_cf"] for r in rows),
        controls=[Control(
            "a closed form with the wrong per-stage pitch is rejected",
            red=sum(1 for r in rows if r["Lr"] != 23 + 21 * (r["N"] - 1)) >= 3,
            detail="L_ret = 23 + 21(N-1) is rejected at %d of 4 N"
                   % sum(1 for r in rows if r["Lr"] != 23 + 21 * (r["N"] - 1)))],
        note="; ".join("N=%d L_fwd %s/%s L_ret %s/%s"
                       % (r["N"], r["Lf"], r["Lf_cf"], r["Lr"], r["Lr_cf"]) for r in rows),
    )

    # --- CPL-5: the C00 settle, at the one N the repository measures it at.
    at141 = counterrig.reads_at(3, 141)
    at145 = counterrig.reads_at(3, 145)

    def g3_at_first_zero(r):
        zi = next((i for i, v in enumerate(r["reads"]) if i > 3 and v == 0), None)
        return r["g3"][zi] if zi is not None else None

    g141, g145 = g3_at_first_zero(at141), g3_at_first_zero(at145)
    control_settle = Control(
        "at 141 the blocks are not all C00, so the settle step is doing work",
        red=(g141 != ("C00", "C00", "C00")),
        detail="141 gives %s, 145 gives %s" % (g141, g145),
    )
    res_settle = Result(
        name="CPL-5",
        label="every block back to C00 at 145, not at 141",
        support=MEASURED,
        scope="N = 3, periods 141 and 145",
        domain=2,
        visited=2,
        expected="141 no, 145 yes",
        observed="%s, %s" % ("yes" if g141 == ("C00",) * 3 else "no",
                             "yes" if g145 == ("C00",) * 3 else "no"),
        ok=(g141 != ("C00", "C00", "C00") and g145 == ("C00", "C00", "C00")),
        controls=[control_settle],
        corroborating=True,
        note="L_fwd + L_ret + 24 = 145 at N = 3; at 141 B1's G3 is %s" % (g141,),
    )

    return [res_loop, res_identity, res_sizing, res_forms, res_settle]
