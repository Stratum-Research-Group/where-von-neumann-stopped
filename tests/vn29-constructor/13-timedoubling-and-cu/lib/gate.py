"""gate.py -- one shape for every gate verdict.

A gate prints, for each check, the expected value and the measured value, then
one verdict line.  Exit codes:
    0  PASS
    1  FAIL   (a check did not match its stated expectation)
    3  NOT BUILT  (the organ this gate tests does not exist yet)
    4  REFUSED (a stated precondition is not met, so the gate did not run)
No gate is allowed to print PASS on a check it did not run.
"""
import json
import os
import sys
import time

RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")


def header(gate, title, paper):
    print("=" * 78)
    print("%s  %s" % (gate, title))
    print("paper: %s" % paper)
    print("=" * 78)


def run(gate, checks, note=""):
    """checks: list of (name, expected, measured, ok)."""
    print()
    print("  %-46s %-22s %-22s %s" % ("check", "expected", "measured", "verdict"))
    ok_all = True
    rows = []
    for name, exp, got, ok in checks:
        ok_all = ok_all and bool(ok)
        print("  %-46s %-22s %-22s %s"
              % (name[:46], str(exp)[:22], str(got)[:22], "ok" if ok else "MISMATCH"))
        rows.append({"check": name, "expected": str(exp), "measured": str(got), "ok": bool(ok)})
    print()
    if note:
        print(note)
        print()
    print("GATE %s: %s" % (gate, "PASS" if ok_all else "FAIL"))
    try:
        os.makedirs(RESULTS, exist_ok=True)
        with open(os.path.join(RESULTS, gate.lower().replace("-", "") + ".json"), "w") as fh:
            json.dump({"gate": gate, "verdict": "PASS" if ok_all else "FAIL",
                       "at": time.strftime("%Y-%m-%dT%H:%M:%S"),
                       "checks": rows, "note": note}, fh, indent=1)
    except OSError:
        pass
    return 0 if ok_all else 1


def not_built(gate, title, paper, need):
    header(gate, title, paper)
    print()
    print("  This gate tests an organ the paper leaves as design, and no implementation")
    print("  of it ships in this package.  What has to exist before the gate can run:")
    for line in need:
        print("    - %s" % line)
    print()
    print("GATE %s: NOT BUILT" % gate)
    return 3


def refused(gate, title, paper, why):
    header(gate, title, paper)
    print()
    print("  REFUSED: %s" % why)
    print()
    print("GATE %s: REFUSED" % gate)
    return 4
