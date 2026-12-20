#!/usr/bin/env python3
"""SLOT3-STAGGER: three Step 3 slots staggered in column (90, 100, 110), west kill,
three independent B runs off one bridge confluent, strobes on each slot's own column."""
import os, sys
REPO = os.environ.get("WVNS_REPO", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import variant_b as vb, vn29
T, C = vn29.T, vn29.C
R, UP, LEFT, DN = vn29.DIR_RIGHT, vn29.DIR_UP, vn29.DIR_LEFT, vn29.DIR_DOWN
O_R, O_U, O_L, O_D = T(0, R, 0), T(0, UP, 0), T(0, LEFT, 0), T(0, DN, 0)
SLOTS = [(66, 90), (86, 100), (106, 110)]
DA = (60, 120); DA_IN = (59, 120)
DA_OUT = [(60, 119), (61, 120), (60, 121)]
DS = (62, 92)
BC = (108, 88)
CAP = 200000
MOVES = [(0, 1, O_R), (0, -1, O_L), (1, 0, O_D), (-1, 0, O_U)]


class Cap(Exception):
    pass


def build(bits_4=(1, 0, 0, 0)):
    cells, owners = vb.build_variant_b(bits_4=bits_4)

    def put(pos, val, who):
        vb.set_guarded(cells, owners, pos, val, who)

    for k, (r, col) in enumerate(SLOTS):
        put((r, col), C(0, 0), "slot%d_cf" % k)
        put((r + 1, col), O_R, "slot%d_out" % k)
        for c in range(1, 5):
            put((r, col + c), O_L, "slot%d_A" % k)
            put((r + 1, col + c), O_R, "slot%d_arm" % k)
        put((r, col + 5), C(0, 0), "slot%d_A_cf" % k)
        # strobe wires and slot%d_S_cf laid in full() once w_k is known
        put((r + 1, col - 2), O_R, "slot%d_tap" % k)
        put((r + 1, col - 1), T(1, R, 0), "slot%d_kill" % k)
    put(DA, C(0, 0), "dist_A")
    put(DA_IN, O_D, "DA_in")
    for c in range(71, 131):
        put((14, c), O_R, "b0_to_DA")
    for r in range(15, 60):
        put((r, 130), O_D, "b0_to_DA")
    for c in range(129, 120, -1):
        put((59, c), O_L, "b0_to_DA")
    for k, o in enumerate(DA_OUT):
        d = (o[0] - DA[0], o[1] - DA[1])
        put(o, O_D if d[0] > 0 else O_L, "DA_out%d" % k)
    put(DS, C(0, 0), "DS")
    for rr in range(54, 25, -1):
        put((rr, 86), O_U, "sfeed")
    for cc in range(86, 93):
        put((25, cc), O_R, "sfeed")
    for rr in range(26, 62):
        put((rr, 92), O_D, "sfeed")
    put(BC, C(0, 0), "BC")
    return cells, owners


def route(cells, start, goal, dir_out, length=None, cap=CAP, reserve=()):
    """BFS shortest path from start to goal with the last cell aimed dir_out, then
    pad to length with 2-cell bumps at free cells. Hard cap on expanded states."""
    from collections import deque
    occ = set(cells) | set(reserve)
    prev = {(start, None): None}
    q = deque([(start, None)])
    found = None
    nodes = 0
    while q and found is None:
        cell, d = q.popleft()
        nodes += 1
        if nodes > cap:
            return None
        if cell == goal and (dir_out is None or d == dir_out):
            found = (cell, d)
            break
        if cell == goal:
            continue
        for dr, dc, st in MOVES:
            nxt = (cell[0] + dr, cell[1] + dc)
            if not (14 <= nxt[0] <= 130 and 50 <= nxt[1] <= 130):
                continue
            if nxt in occ or (nxt, st) in prev:
                continue
            if nxt == goal and dir_out is not None and st != dir_out:
                continue
            prev[(nxt, st)] = (cell, d)
            q.append((nxt, st))
    if found is None:
        return None
    path = []
    st = found
    while st is not None:
        path.append(st[0])
        st = prev[st]
    path.reverse()
    if length is not None:
        need = length - len(path)
        if need < 0 or need % 2:
            return None
        i = len(path) - 2
        while need > 0 and i >= 0:
            cur, nxt = path[i], path[i + 1]
            dd = (nxt[0] - cur[0], nxt[1] - cur[1])
            placed = False
            for perp in ((dd[1], dd[0]), (-dd[1], -dd[0])):
                for d in range(need // 2, 0, -1):
                    tooth, ok = [], True
                    for m in range(1, d + 1):
                        a = (cur[0] + perp[0] * m, cur[1] + perp[1] * m)
                        b = (a[0] + dd[0], a[1] + dd[1])
                        if a in occ or b in occ or a in path or b in path:
                            ok = False
                            break
                        tooth.append(a)
                    if not ok:
                        continue
                    tooth += [(c[0] + dd[0], c[1] + dd[1]) for c in reversed(tooth)]
                    path = path[:i + 1] + tooth + path[i + 1:]
                    for c in tooth:
                        occ.add(c)
                    need -= 2 * d
                    placed = True
                    break
                if placed:
                    break
            i -= 1
        if need > 0:
            return None
    return path


def lay(cells, owners, path, who, special=False, dir_out=None):
    if path is None:
        print(f"FAIL: route {who} returned None", flush=True)
        sys.exit(1)
    for i, cell in enumerate(path):
        if i + 1 < len(path):
            nxt = path[i + 1]
            d = (nxt[0] - cell[0], nxt[1] - cell[1])
            st = {m[:2]: m[2] for m in MOVES}[d]
        else:
            st = dir_out
        if special:
            st = T(1, vn29.t_parts(st)[1], vn29.t_parts(st)[2])
        vb.set_guarded(cells, owners, cell, st, who)


def excited(v):
    return vn29.is_T(v) and vn29.t_parts(v)[2] == 1


def full(bits=(1, 0, 0, 0)):
    cells, owners = build(bits_4=bits)
    a_starts = [(60, 118), (62, 120), (61, 121)]   # one cell on from each DA_OUT
    mins = [abs(a_starts[k][0] - SLOTS[k][0]) + abs(a_starts[k][1] - (SLOTS[k][1] + 6)) + 1 for k in range(3)]
    a_len = max(mins)
    while any((a_len - m) % 2 for m in mins):
        a_len += 1
    s_starts = [(DS[0], DS[1] - 1), (DS[0] + 1, DS[1]), (DS[0], DS[1] + 1)]
    smins = [abs(s_starts[k][0] - (SLOTS[k][0] - 7)) + abs(s_starts[k][1] - SLOTS[k][1]) + 1 for k in range(3)]
    s_len = max(smins)
    while any((s_len - m) % 2 for m in smins):
        s_len += 1
    print('route feed', flush=True)
    strobe_cols = [(rr, col) for r, col in SLOTS for rr in range(max(15, r - 40), r)]
    a_short = []
    for k in (1, 0, 2):
        r, col = SLOTS[k]
        p = route(cells, a_starts[k], (r, col + 6), O_L, None, reserve=[x for i, x in enumerate(a_starts) if i != k] + strobe_cols)
        if p is None:
            print('FAIL: shortest A%d returned None' % k, flush=True)
            sys.exit(1)
        a_short.append(len(p))
    a_len = max(a_short)
    while any((a_len - m) % 2 for m in a_short):
        a_len += 1
    print('A shortest:', a_short, '-> a_len=%d' % a_len, flush=True)
    a_paths = [None, None, None]
    for k in (1, 0, 2):
        r, col = SLOTS[k]
        print('route A%d'%k, flush=True)
        p = route(cells, a_starts[k], (r, col + 6), O_L, a_len, reserve=[x for i, x in enumerate(a_starts) if i != k] + strobe_cols)
        lay(cells, owners, p, "run%d" % k)
        a_paths[k] = p
    from itertools import permutations
    fan_cells = [(DS[0], DS[1] - 1), (DS[0] + 1, DS[1]), (DS[0], DS[1] + 1)]
    b_corridor = [
        p for p in (
            [(rr, cc) for rr in range(65, 70) for cc in range(85, 89)]
            + [(rr, cc) for rr in range(83, 90) for cc in range(94, 99)]
            + [(rr, cc) for rr in range(103, 110) for cc in range(104, 109)]
        )
        if p not in fan_cells
    ]
    s_paths = None
    s_len = None
    for perm in permutations(fan_cells):
        s_starts = list(perm)
        s_short = []
        ok_short = True
        for k in (0, 1, 2):
            r, col = SLOTS[k]
            p = route(cells, s_starts[k], (r - 7, col), O_D, None, reserve=[x for i, x in enumerate(s_starts) if i != k])
            if p is None:
                ok_short = False
                break
            s_short.append(len(p))
        if not ok_short:
            continue
        s_max = max(s_short)
        s_total = 7 + s_max
        trial_cells = dict(cells)
        trial_owners = dict(owners)
        trial_paths = [None, None, None]
        ok_perm = True
        for k in (0, 1, 2):
            r, col = SLOTS[k]
            res = [x for i, x in enumerate(s_starts) if i != k] + b_corridor
            best_w = None
            best_rem = None
            for w_try in range(5, min(41, r - 16)):
                if any((rr, col) in trial_cells for rr in range(r - 1, r - w_try - 2, -1)):
                    break
                p_try = route(trial_cells, s_starts[k], (r - w_try - 2, col), O_D, None, reserve=res)
                if p_try is None:
                    continue
                rem = (s_total - w_try) - len(p_try)
                if rem >= 0 and rem % 2 == 0 and (best_rem is None or rem < best_rem):
                    best_rem = rem
                    best_w = w_try
                    if rem == 0:
                        break
            if best_w is None:
                ok_perm = False
                break
            w_k = best_w
            f_len = s_total - w_k
            for rr in range(r - 1, r - w_k - 1, -1):
                vb.set_guarded(trial_cells, trial_owners, (rr, col), O_D, "slot%d_strobe" % k)
            vb.set_guarded(trial_cells, trial_owners, (r - w_k - 1, col), C(0, 0), "slot%d_S_cf" % k)
            goal = (r - w_k - 2, col)
            p = route(trial_cells, s_starts[k], goal, O_D, f_len, reserve=res)
            if p is None and f_len > s_short[k]:
                for wr in range(18, 62, 2):
                    if p is not None:
                        break
                    for wc in range(90, 118, 2):
                        w = (wr, wc)
                        if w in trial_cells or w in res or w == s_starts[k] or w == goal:
                            continue
                        p1 = route(trial_cells, s_starts[k], w, None, None, reserve=res)
                        if p1 is None:
                            continue
                        p2 = route(trial_cells, w, goal, O_D, None, reserve=list(res) + p1[:-1])
                        if p2 is not None and len(p1) + len(p2) - 1 == f_len:
                            p = p1[:-1] + p2
                            break
            if p is None:
                ok_perm = False
                break
            lay(trial_cells, trial_owners, p, "S%d" % k)
            trial_paths[k] = p
        if ok_perm:
            cells, owners = trial_cells, trial_owners
            s_paths = trial_paths
            s_len = s_total
            print('S perm=%s s_total=%d' % (s_starts, s_len), flush=True)
            break
    if s_paths is None:
        print('FAIL: no S permutation routed all three', flush=True)
        sys.exit(1)
    feed = route(cells, (22, 71), (BC[0], BC[1] - 1), O_R)
    lay(cells, owners, feed, "bfeed")
    b_paths = []
    for k, (r, col) in enumerate(SLOTS):
        print('route B%d'%k, flush=True)
        p = route(cells, (BC[0], BC[1] + 1) if k == 0 else (BC[0] + 1, BC[1]), (r + 1, col - 3), O_R)
        lay(cells, owners, p, "B%d" % k, special=True, dir_out=O_R)
        b_paths.append(p)
    return cells, a_paths, s_paths, b_paths, a_len, s_len


def run(bits, train_start, steps=360, built=None):
    cells = dict(built) if built else full(bits)[0]
    cells[(54, 75)] = O_R
    if not bits[0]:
        cells[(14, 50)] = O_R
    if not bits[1]:
        cells[(22, 50)] = O_R
    ag = vb.cu4.ActiveGrid(cells)
    A = []; AR = []; K = []
    for t in range(steps):
        if t == train_start:
            ag.set(54, 75, T(0, R, 1))
        for k, (r, col) in enumerate(SLOTS):
            if k >= len(A) and excited(ag.get(r, col + 1)):
                A.append((k, t))
            if k >= len(AR) and excited(ag.get(r + 1, col + 4)):
                AR.append((k, t))
            if k >= len(K) and excited(ag.get(r + 1, col)):
                K.append((k, t))
        ag.step()
    return A, AR, K


def main():
    try:
        cells, a_paths, s_paths, b_paths, a_len, s_len = full()
        print("PASS no collision: %d cells; A runs %s, strobes %s, B %s cells"
              % (len(cells), [len(p) for p in a_paths], [len(p) for p in s_paths], [len(p) for p in b_paths]))
    except Cap:
        print("FAIL router hit the node cap of %d" % CAP)
        return 1
    ts = 117
    base_cells = dict(cells)
    A, AR, K = run((1, 0, 0, 0), ts, built=base_cells)
    same = len(AR) == 3 and len({t for _, t in AR}) == 1
    print("%s A=1 B=0: A inputs %s, arms %s, all three at one step %s"
          % ("PASS" if same else "FAIL", A, AR, same))
    A2, AR2, K2 = run((1, 1, 0, 0), ts, built=base_cells)
    quiet = not AR2
    print("%s A=1 B=1: arms %s, kills at %s" % ("PASS" if quiet else "FAIL", AR2, K2))
    A3, AR3, K3 = run((0, 0, 0, 0), ts, built=base_cells)
    print("%s A=0 B=0: arms %s outputs %s" % ("PASS" if not AR3 else "FAIL", AR3, K3))
    return 0


if __name__ == "__main__":
    sys.exit(main())
