#!/usr/bin/env python3
"""The claim checker. One entry point, a claim in, a badge and its evidence out.

    python3 checker/chk.py list                 the claims this branch knows
    python3 checker/chk.py claim e0.closure     one claim, its controls, its badge
    python3 checker/chk.py gate                 every claim, counted, with an exit code
    python3 checker/chk.py selftest             the branch's own machinery, made to go red

A claim is not a program. The four below are five definitions in checker/claims/, each a
statement, the badge the paper prints for it, and the checks that have to go green for
the badge to be earned. The next claim costs a definition; nothing in lib/ changes.

The counter in lib/counter.py runs the checks and counts the lines. It knows nothing
about badges and cannot promote or withhold one. The badge comes from lib/badge.py,
which refuses to count a check whose control did not go red, and refuses to let a
partial sweep carry a claim over the whole space.

Exit codes for `gate` and `claim`:

    0   the branch is sound: every check ran, every control went red, no sweep was
        partial. Whether a claim earned the badge the paper prints for it is reported
        as a finding, and an over-claim does not change the exit code: that is a fact
        about the paper, not a fault in the checker.
    1   the branch is not sound: a check failed, a control did not go red, or a sweep
        came up short. Nothing it says about a badge can be relied on until that is
        fixed.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from lib import badge, counter, registry, rule          # noqa: E402
import claims                                            # noqa: E402  (registers them)


def show(claim, out=sys.stdout):
    print("claim     %s" % claim.id)
    print("statement %s" % claim.statement)
    print("source    %s" % claim.source)
    print("obligation %s" % claim.obligation)
    print("declared  %s" % badge.name(claim.claimed))
    print("")
    results = claim.run()
    count = counter.Count()
    for r in results:
        counter.emit(r, r.name, count)
        if r.scope:
            print("           scope: %s (%d of %d cases)" % (r.scope, r.visited, r.domain))
    verdict = badge.earn(claim, results)
    print("")
    print("  %s" % count.summary())
    print("  earned    %s   (%s)" % (badge.name(verdict.badge), verdict.comparison))
    for reason in verdict.reasons:
        print("            %s" % reason)
    for p in verdict.problems:
        print("  PROBLEM   %s" % p)
    return verdict, count, results


def cmd_list():
    for c in registry.all_claims():
        print("%-24s %-9s %s" % (c.id, badge.name(c.claimed), c.statement))


def cmd_claim(claim_id, as_json=False):
    c = registry.get(claim_id)
    if as_json:
        results = c.run()
        v = badge.earn(c, results)
        print(json.dumps({
            "claim": c.id, "statement": c.statement, "declared": badge.name(c.claimed),
            "earned": badge.name(v.badge), "comparison": v.comparison,
            "problems": v.problems, "reasons": v.reasons,
            "checks": [{
                "gate": r.name, "label": r.label, "support": badge.name(r.support),
                "scope": r.scope, "domain": r.domain, "visited": r.visited,
                "expected": str(r.expected), "observed": str(r.observed), "ok": r.ok,
                "partial": r.partial, "corroborating": r.corroborating,
                "controls": [{"name": k.name, "red": k.red, "detail": k.detail}
                             for k in r.controls],
            } for r in results],
        }, indent=2))
        return 0 if not v.problems else 1
    v, _count, _r = show(c)
    return 0 if not v.problems else 1


def cmd_gate():
    print("checker: %s" % rule.verify_rule_is_one_rule()[1][:16])
    print("")
    summary = []
    worst = 0
    for c in registry.all_claims():
        v, count, _r = show(c)
        summary.append((c, v, count))
        if v.problems:
            worst = 1
        print("")
        print("-" * 100)
        print("")
    print("=" * 100)
    print("%-26s %-10s %-10s %-12s %s" % ("claim", "declared", "earned", "verdict", "gates"))
    for c, v, count in summary:
        print("%-26s %-10s %-10s %-12s %d ok / %d red"
              % (c.id, badge.name(c.claimed), badge.name(v.badge), v.comparison,
                 count.ok, count.red))
    over = [c.id for c, v, _ in summary if v.comparison == "over-claim"]
    under = [c.id for c, v, _ in summary if v.comparison == "under-claim"]
    problems = [(c.id, p) for c, v, _ in summary for p in v.problems]
    print("")
    if over:
        print("over-claim against the paper: %s" % ", ".join(over))
    if under:
        print("under-claim, the evidence is stronger than the paper says: %s" % ", ".join(under))
    if problems:
        print("branch problems:")
        for cid, p in problems:
            print("  %s: %s" % (cid, p))
    else:
        print("branch sound: every check ran, every control went red, no sweep came up short")
    return worst


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "list":
        cmd_list()
        return 0
    if cmd == "claim":
        if len(argv) < 3:
            print("usage: chk.py claim <claim-id> [--json]")
            return 2
        return cmd_claim(argv[2], as_json="--json" in argv)
    if cmd == "gate":
        return cmd_gate()
    if cmd == "selftest":
        import selftest
        return selftest.main()
    print("unknown command %r" % cmd)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
