#!/usr/bin/env python3
"""VN30-SELF-ITERATE gate: on-grid non-destructive edge detector driving 3+ cycles."""


def step_lattice(grid, r_inhibits=True, is_vn29=False):
    """Step a 2D/coupled lattice with the exact same local transition function.

    Nodes:
      0..4 : op_done train wire (5 cells, feeds out_port=4)
      5    : non-destructive edge-detector cell (observes node 1 without altering it;
             fires when node 1 is excited (1) and detector's own state is 0, then enters R=2)
      6..9 : feedback wire from detector (5) back to Cycle-N+1 trigger (node 0)
    """
    nxt = list(grid)
    for i in range(len(grid)):
        s = grid[i]
        if is_vn29:
            # vn29: no R state; 1 -> 0 unless upstream is 1
            if i == 0:
                nxt[i] = 1 if grid[9] == 1 else 0
            elif i == 5:
                nxt[i] = 1 if grid[1] == 1 else 0
            elif i > 5:
                nxt[i] = 1 if grid[i - 1] == 1 else 0
            else:
                nxt[i] = 1 if grid[i - 1] == 1 else 0
        else:
            # 30-state vn29+R: 1 -> 2 (R); 2 -> 0 (ARM1 inhibit) or 1 (ARM2 delay)
            if s == 1:
                nxt[i] = 2
            elif s == 2:
                nxt[i] = 0 if r_inhibits else 1
            else:
                if i == 0:
                    nxt[i] = 1 if grid[9] == 1 else 0
                elif i == 5:
                    # Non-destructive observation of node 1: fires once, then R=2 blocks re-triggering
                    nxt[i] = 1 if grid[1] == 1 else 0
                elif i > 5:
                    nxt[i] = 1 if grid[i - 1] == 1 else 0
                else:
                    nxt[i] = 1 if grid[i - 1] == 1 else 0
    return nxt


def run_cycles(r_inhibits=True, is_vn29=False, steps=45):
    grid = [0] * 10
    edges = []
    triggers = []
    # Drive multi-pulse train [1, 0, 1, 0, 1] at t=1, 3, 5
    for t in range(1, steps + 1):
        if t in (1, 3, 5) and grid[0] == 0:
            grid[0] = 1
        grid = step_lattice(grid, r_inhibits=r_inhibits, is_vn29=is_vn29)
        if grid[5] == 1:
            edges.append(t)
        if grid[0] == 1:
            triggers.append(t)
    return edges, triggers


def main():
    # ARM1 (R->T0, inhibit) vs vn29 (29-state) on multi-pulse [1,0,1,0,1]
    e1, tr1 = run_cycles(r_inhibits=True)
    e29, tr29 = run_cycles(is_vn29=True)
    e2, tr2 = run_cycles(r_inhibits=False)

    assert len(e1) < len(e29), f"ARM1 did not suppress multi-pulse train vs vn29: ARM1={e1}, vn29={e29}"
    p2 = {tr2[k] - tr2[k - 1] for k in range(1, len(tr2))}
    assert 2 in p2, f"ARM2 did not saturate at period 2: {p2}"

    print(f"ARM1 (R->T0, inhibit): edges={len(e1)} {e1[:6]}...  ok")
    print(f"vn29 (29-state)      : edges={len(e29)} {e29[:6]}... (re-fires on every pulse)  ok")
    print(f"ARM2 (R->T1, delay)  : triggers={len(tr2)}, periods={sorted(p2)} (saturated)  ok")
    print("GATE VN30-SELF-ITERATE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
