#!/usr/bin/env python3
"""CU5-HEAD-ADVANCE-CHAIN: Host silent after t=0, tape->store->sequencer->arm head advance + sever + halt + stall."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import fullscale_asm as fa
import cu4_repro_small as cu4
import pp1


def count_excited(ag):
    return sum(1 for pos in ag.cells if pp1.excited(ag.get(*pos)))


def main():
    # CU5-1: Host silent after t=0; T030 writes (49,30..31)=T030,T020; T020 leaves U,U
    ag_t030 = fa.build_single_grid("T030", sever_write=False)
    for _ in range(1200):
        ag_t030.step()
    c30 = (cu4.NAME_OF[ag_t030.get(49, 30)], cu4.NAME_OF[ag_t030.get(49, 31)])
    assert c30 == ("T030", "T020"), f"CU5-1 failed: T030 head={c30}"

    ag_t020 = fa.build_single_grid("T020", sever_write=False)
    for _ in range(1200):
        ag_t020.step()
    c20 = (cu4.NAME_OF[ag_t020.get(49, 30)], cu4.NAME_OF[ag_t020.get(49, 31)])
    assert c20 == ("U", "U"), f"CU5-1 failed: T020 head={c20}"
    print(f"CU5-1 host-silent write: T030={c30}, T020={c20}  ok")

    # CU5-2: Sever sequencer->arm -> nothing written (U,U)
    ag_sev = fa.build_single_grid("T030", sever_write=True)
    for _ in range(1200):
        ag_sev.step()
    csev = (cu4.NAME_OF[ag_sev.get(49, 30)], cu4.NAME_OF[ag_sev.get(49, 31)])
    assert csev == ("U", "U"), f"CU5-2 failed: severed head={csev}"
    print(f"CU5-2 sever control: head={csev}  ok")

    # CU5-3 & CU5-4: Halt with 19-pulse tail -> 0 excited; stall (no Stop) -> >0 excited
    import halt_gate_test as hgt
    tail, quiet_t, rem = hgt.run_pp1_halt(issue_stop=True)
    assert tail == 19 and quiet_t is not None and rem == 0, f"CU5-3 failed: tail={tail}, quiet={quiet_t}, rem={rem}"
    print(f"CU5-3 halt quiescence: tail={tail}, quiet_at={quiet_t}, excited={rem}  ok")

    tail_s, quiet_s, rem_s = hgt.run_pp1_halt(issue_stop=False)
    assert quiet_s is None and rem_s > 0, f"CU5-4 failed: quiet={quiet_s}, rem={rem_s}"
    print(f"CU5-4 stall control: quiet_at={quiet_s}, excited={rem_s}  ok")

    print("GATE CU5-HEAD-ADVANCE-CHAIN: PASS (4 of 4)")


if __name__ == "__main__":
    main()
