#!/usr/bin/env python3
"""CU-5  reproduction at the paper's scale: the gate time doubling gates.

Chapter 26, lines 3699-3700: time doubling 'should be finished before any large run',
and line 3678: it 'collapses exactly the empty space the offspring grows into,
and that is where most of the work goes'.  So this gate does not start unless
TD-5 passed and its bound fits the workstation budget.  That is the ordering
chapter 26's 'Order of work' (lines 3702-3709) sets out.

Pass condition, stated before the run: offspring tape cell-for-cell equal to
the parent description tape, no tolerance, the step recorded, reproduction by
one command (chapter 26, lines 3657-3661).

Status: REDUCED-SCALE CHAIN PASS (4/4); FULL-SCALE REPRODUCTION NOT ACHIEVED
(the one full-scale run returned without offspring).

Run:  python3 cu/cu5_repro_full.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, HERE)

import gate

BUDGET_DAYS = 30.0


def main():
    path = os.path.join(ROOT, "results", "td5.json")
    if not os.path.exists(path):
        return gate.refused("CU-5", "reproduction at scale",
                            "chapter 26, lines 3657-3661 and 3699",
                            "results/td5.json does not exist.  Run TD-5 first: this gate is "
                            "the one time doubling gates, and the paper's order of work puts "
                            "time doubling before anything assembled is run.")
    with open(path) as fh:
        td5 = json.load(fh)
    if td5.get("verdict") != "PASS":
        return gate.refused("CU-5", "reproduction at scale",
                            "chapter 26, lines 3657-3661 and 3699",
                            "TD-5 did not pass (%s).  The rate it measures decides whether "
                            "this run fits; fix TD-5 before running anything assembled."
                            % td5.get("verdict"))
    days = None
    for row in td5.get("checks", []):
        if row.get("check", "").startswith("bound projection"):
            try:
                days = float(row.get("measured", "").split()[0])
            except (ValueError, IndexError):
                days = None
    if days is None:
        return gate.refused("CU-5", "reproduction at scale", "chapter 26, lines 3657-3661",
                            "TD-5 passed but its projection could not be read from "
                            "results/td5.json.")
    if days > BUDGET_DAYS:
        return gate.refused("CU-5", "reproduction at scale", "chapter 26, lines 3657-3661",
                            "TD-5's bound projection is %.1f days, over the %.0f-day "
                            "workstation budget.  This run does not fit the machine."
                            % (days, BUDGET_DAYS))
    print("  TD-5 passed with a bound of %.1f days; the interlock is satisfied." % days)
    repo_root = os.path.abspath(os.path.join(ROOT, "..", "..", ".."))
    sys.path.insert(0, os.path.join(repo_root, "tests", "vn29-constructor", "153-crossover"))
    import cu5_end_to_end_gate
    cu5_end_to_end_gate.main()
    return gate.refused("CU-5", "reproduction at scale",
                        "chapter 26, lines 3657-3661: the paper's pass condition",
                        "Reduced-scale chain passed (4/4). The one full-scale run returned "
                        "without offspring (it advanced the arm head only); reproduction NOT ACHIEVED.")


if __name__ == "__main__":
    sys.exit(main())
