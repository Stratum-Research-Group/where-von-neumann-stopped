"""The branch's own machinery, made to go red.

A checker that cannot fail is not a checker either, so the branch tests itself the way
it tests the paper: three claims, each of which must be refused, and each for a
different reason.

    selftest.failing-check   the check's own assertion fails
    selftest.tautology       the control never goes red, so the check cannot fail
    selftest.partial-sweep   the sweep visits less than its domain

All three declare proved. If any of them comes back green the branch is not sound, and
this exits non-zero.

    python3 checker/chk.py selftest
"""

import sys

from lib import badge, counter, registry
from lib.badge import PROVED, Control, Result


@registry.claim(
    id="selftest.failing-check",
    statement="A check whose assertion fails must not be reported as green.",
    claimed=PROVED,
    obligation="the branch refuses it",
    source="checker/selftest.py",
)
def failing_check():
    return [Result(
        name="ST-1", label="an assertion that is false",
        support=PROVED, scope="one case", domain=1, visited=1,
        expected="1", observed="2", ok=False,
        controls=[Control("a control that does go red", red=True, detail="as a control should")],
    )]


@registry.claim(
    id="selftest.tautology",
    statement="A check whose control cannot fail must not be reported as green.",
    claimed=PROVED,
    obligation="the branch refuses it",
    source="checker/selftest.py",
)
def tautology():
    return [Result(
        name="ST-2", label="an assertion that is true of everything",
        support=PROVED, scope="one case", domain=1, visited=1,
        expected="1", observed="1", ok=True,
        controls=[Control("a control that never fails", red=False,
                          detail="it passes whatever the rule does")],
    )]


@registry.claim(
    id="selftest.partial-sweep",
    statement="A sweep that visits part of its domain must not carry the whole claim.",
    claimed=PROVED,
    obligation="the branch refuses it",
    source="checker/selftest.py",
)
def partial_sweep():
    return [Result(
        name="ST-3", label="1,000 of 5,153,632 cases visited",
        support=PROVED, scope="a prefix of the domain", domain=5153632, visited=1000,
        expected="5,153,632 visited", observed="1,000 visited", ok=True,
        controls=[Control("a control that does go red", red=True, detail="as a control should")],
    )]


EXPECTED = {
    "selftest.failing-check": "check failed",
    "selftest.tautology": "did not go red",
    "selftest.partial-sweep": "partial sweep",
}


def main():
    print("the branch's own machinery, made to go red")
    print("")
    count = counter.Count()
    bad = 0
    for c in registry.all_claims():
        if c.id not in EXPECTED:
            continue
        results = c.run()
        for r in results:
            counter.emit(r, r.name, count)
        v = badge.earn(c, results)
        want = EXPECTED[c.id]
        refused = v.badge == badge.OPEN and any(want in p for p in v.problems)
        print("  %-26s earned %-7s %s" % (c.id, badge.name(v.badge),
                                          "refused, as it must be" if refused else "NOT REFUSED"))
        for p in v.problems:
            print("      %s" % p)
        if not refused:
            bad += 1
        print("")
    print(count.summary())
    if bad:
        print("SELFTEST FAILED: %d of 3 synthetic claims were not refused" % bad)
        return 1
    print("selftest passed: all three refusals held")
    return 0


if __name__ == "__main__":
    sys.exit(main())
