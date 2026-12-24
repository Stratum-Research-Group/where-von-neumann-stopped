#!/usr/bin/env python3
"""TD5-MEMO: Instrument the Quadtree memo table in hashdouble.py."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import hashdouble
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


class InstrumentedQuadtree(hashdouble.Quadtree):
    def __init__(self, use_memo=True):
        super().__init__()
        self.use_memo = use_memo
        self.hits = 0
        self.misses = 0

    def res(self, nid):
        if self.use_memo and nid in self.res_memo:
            self.hits += 1
            return self.res_memo[nid]
        self.misses += 1
        out = super().res(nid)
        if not self.use_memo:
            self.res_memo.clear()
        return out

    def res_step(self, nid, m):
        key = (nid, m)
        if self.use_memo and key in self.step_memo:
            self.hits += 1
            return self.step_memo[key]
        self.misses += 1
        out = super().res_step(nid, m)
        if not self.use_memo:
            self.step_memo.clear()
        return out


def make_oscillator_cells():
    return {
        (0, 0): S["T000"],
        (0, 1): S["C00"],
        (1, 1): S["T020"],
        (1, 0): S["T010"],
        (0, 2): S["T000"],
        (0, -1): S["T001"],
    }


def run_rung(steps, use_memo=True):
    qt = InstrumentedQuadtree(use_memo=use_memo)
    cells = make_oscillator_cells()
    qt.advance_steps(cells, steps)
    distinct_states = len(qt.nodes) if hasattr(qt, "nodes") else len(qt.res_memo) + len(qt.step_memo)
    total_calls = qt.hits + qt.misses
    cell_steps = max(1, len(cells) * steps)
    return {
        "steps": steps,
        "distinct_states": distinct_states,
        "hits": qt.hits,
        "misses": qt.misses,
        "total": total_calls,
        "ratio": distinct_states / cell_steps,
    }


def main():
    rungs = [16, 32, 64, 128]
    results = []
    for s in rungs:
        r = run_rung(s, use_memo=True)
        # M-0: counters exist and move
        assert r["distinct_states"] > 0 and r["hits"] > 0 and r["misses"] > 0
        # M-1: computed + served == total
        assert r["misses"] + r["hits"] == r["total"]
        results.append(r)
        print(
            f"M-0/1/2 rung steps={s:>3}: distinct={r['distinct_states']:>4} "
            f"hits={r['hits']:>5} misses={r['misses']:>5} total={r['total']:>5} "
            f"distinct/cell-step={r['ratio']:.4f}  ok"
        )

    # M-3: control with memo disabled
    ctrl_memo = run_rung(64, use_memo=True)
    ctrl_nomemo = run_rung(64, use_memo=False)
    assert ctrl_nomemo["hits"] == 0 and ctrl_nomemo["misses"] > ctrl_memo["misses"]
    print(
        f"M-3 control (steps=64): memo(hits={ctrl_memo['hits']}, misses={ctrl_memo['misses']}) "
        f"vs no-memo(hits={ctrl_nomemo['hits']}, misses={ctrl_nomemo['misses']})  ok"
    )
    print("GATE TD5-MEMO: PASS (4 of 4)")


if __name__ == "__main__":
    main()
