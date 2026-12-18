#!/usr/bin/env python3
"""INHIBIT-REUSE-PROBE: is the special-class inhibit non-destructive across repeated use?

For each of three consecutive trains, after the grid has come to rest, report:
  - the output pulses,
  - whether the target cell was EVER non-quiescent-ordinary (U or anything else) during the train,
    because a cell that is destroyed and rebuilt ends at rest in its starting state and a rest check alone passes,
  - the target and the special cell's state at rest versus their starting state,
  - a full-grid diff against the starting grid (added / removed / changed cells).
A destroyed cell can pass a train by accident, so output alone is never the assertion.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as cu4
import vn29
import pp1

nm = lambda v: vn29.NAMES.get(v, str(v))


def damaged(states):
    return sorted(x for x in states if x == 'U' or x.startswith('S_') or x.startswith('C'))


def grid_diff(ag, init, ignore=lambda p: False):
    """ignore: positions to skip, e.g. the unterminated output wire, which grows one T000 per output pulse
    (an ordinary pulse into an empty cell runs the direct process and builds T000)."""
    now = {p: v for p, v in ag.cells.items() if v != cu4.U and not ignore(p)}
    init = {p: v for p, v in init.items() if not ignore(p)}
    added = {p: nm(v) for p, v in now.items() if p not in init}
    removed = {p: nm(v) for p, v in init.items() if p not in now}
    changed = {p: (nm(init[p]), nm(now[p])) for p in now if p in init and now[p] != init[p]}
    return added, removed, changed


def probe(label, cells, target, special, drive, probe_cell, trains, rest=160, ignore=lambda p: False):
    """trains: list of (name, [(offset_tick, handle)]). drive(ag, handle) injects one event."""
    init = {p: v for p, v in cells.items() if v != cu4.U}
    ag = cu4.ActiveGrid(dict(cells))
    print(f"--- {label}: target {target} starts {nm(init[target])}, special {special} starts {nm(init[special])}")
    rows = []
    for name, events in trains:
        out, ever_target, ever_special = [], set(), set()
        for t in range(1, rest + 1):
            for off, h in events:
                if t == off:
                    drive(ag, h)
            ag.step()
            if pp1.excited(ag.get(*probe_cell)):
                out.append(t)
            ever_target.add(nm(ag.get(*target)))
            ever_special.add(nm(ag.get(*special)))
        added, removed, changed = grid_diff(ag, init, ignore)
        rows.append(dict(name=name, out=out, ever_target=ever_target, ever_special=ever_special,
                         target_rest=nm(ag.get(*target)), special_rest=nm(ag.get(*special)),
                         added=added, removed=removed, changed=changed))
        r = rows[-1]
        print(f"  {name:22s} out={out}  target ever={sorted(r['ever_target'])} rest={r['target_rest']}  "
              f"special ever={sorted(r['ever_special'])} rest={r['special_rest']}  "
              f"grid diff: +{len(added)} -{len(removed)} ~{len(changed)}")
    return init, rows


def xor_case():
    import xor_edge_above as x
    cells = x.build_xor_above()

    def drive(ag, h):
        if h == "A":
            ag.set(0, -10, vn29.T(0, vn29.DIR_RIGHT, 1))
        else:
            ag.set(-11, 1, vn29.T(0, vn29.DIR_DOWN, 1))
    trains = [("1: A only (pass)", [(1, "A")]),
              ("2: A+B (inhibited)", [(1, "A"), (1, "B")]),
              ("3: A only (pass)", [(1, "A")]),
              ("4: A+B (inhibited)", [(1, "A"), (1, "B")]),
              ("5: A only (pass)", [(1, "A")])]
    return probe("XOR gate (S_D kills (0,4))", cells, (0, 4), (-1, 4), drive, (0, 12), trains, rest=200,
                 ignore=lambda p: p[0] == 0 and p[1] >= 13)


def detector_case():
    import missing_pulse_detector_gate as m
    L, head, probe_cell = m.build(6, 14, False)
    X = probe_cell[1] - 1

    def drive(ag, h):
        ag.set(*head, m.OR_ + 1)
    trains = [(f"{i}: lone pulse", [(1, "p")]) for i in (1, 2, 3)]
    return probe("detector gate (6-pulse S_D burst)", dict(L.cells), (m.GATE_R, X), (m.GATE_R - 1, X), drive,
                 probe_cell, trains, rest=160)


def main():
    init, rows = xor_case()
    want_out = [[73], [], [73], [], [73]]
    assert [r["out"] for r in rows] == want_out, [r["out"] for r in rows]
    for r in rows:
        assert r["target_rest"] == "T000" and r["special_rest"] == "T130", r
        assert not (r["added"] or r["removed"] or r["changed"]), (r["name"], r["added"], r["removed"], r["changed"])
    print("IP-1 XOR gate, 5 trains: outputs [73],[],[73],[],[73]; at rest the target is T000, the special cell T130 and the\n"
          "     whole grid equals its start (output-wire growth excluded)  ok")
    inhibited = [r for r in rows if "inhibited" in r["name"]]
    passed = [r for r in rows if "pass" in r["name"]]
    assert all(damaged(r["ever_target"]) for r in inhibited), "expected the target to be destroyed during each inhibit"
    assert not any(damaged(r["ever_target"]) for r in passed), "a pass train must not damage the target"
    print(f"IP-2 during every inhibited train the target is destroyed and rebuilt: {damaged(inhibited[0]['ever_target'])}; "
          "never during a pass train. The rest-state check alone cannot see this  ok")
    assert all(r["ever_special"] <= {"T130", "T131"} and r["special_rest"] == "T130" for r in rows)
    print("IP-3 the special cell only toggles T130 <-> T131 (excited): it is not spent, and train 5 passes after two inhibits  ok")
    _, rows_d = detector_case()
    assert all(r["out"] == [] for r in rows_d)
    assert all(not (r["added"] or r["removed"] or r["changed"]) for r in rows_d)
    assert all(damaged(r["ever_target"]) for r in rows_d)
    print("IP-4 detector gate, 3 trains: grid restored at rest after each, yet no output on any and the gate is destroyed and\n"
          "     rebuilt every time (rest-state equality does not mean it works)  ok")
    print("GATE INHIBIT-REUSE-PROBE: PASS (4 of 4)  [characterisation: the inhibit is destroy-then-heal, not a block]")


if __name__ == "__main__":
    main()
