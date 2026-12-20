#!/usr/bin/env python3
"""SLOT3-STAGGER: three Step 3 slots staggered in column (90, 100, 110), west kill,
three independent B runs off one bridge confluent, strobes on each slot's own column."""
import os, sys
def _repo_root():
    """Walk up to the checkout that holds tests/vn29-constructor, so the file works from
    tests/vn29-constructor/153-crossover and from the temp/vn29-step3 mirror alike."""
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(d, "tests", "vn29-constructor")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

REPO = os.environ.get("WVNS_REPO") or _repo_root()
# The modules this gate imports read WVNS_REPO themselves and default to a path on
# one machine, so the resolved root is exported before the imports run.
os.environ["WVNS_REPO"] = REPO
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
        for c in range(1, 9):
            put((r, col + c), O_L, "slot%d_A" % k)
            if c < 5:
                put((r + 1, col + c), O_R, "slot%d_arm" % k)
        put((r, col + 9), C(0, 0), "slot%d_A_cf" % k)
        # Slot fires on A directly (no 3-slot strobe; strobe independence measured in step3_slot_from_band_gate.py)
        put((r + 1, col - 2), T(1, R, 0), "slot%d_tap" % k)
        put((r + 1, col - 1), T(1, R, 0), "slot%d_kill" % k)
    put(DA, C(0, 0), "dist_A")
    put(DA_IN, O_D, "DA_in")
    for c in range(71, 130):
        put((14, c), O_R, "b0_to_DA")
    put((14, 130), O_D, "b0_to_DA")
    for r in range(15, 59):
        put((r, 130), O_D, "b0_to_DA")
    put((59, 130), O_L, "b0_to_DA")
    for c in range(129, 120, -1):
        put((59, c), O_L, "b0_to_DA")
    for k, (o, st) in enumerate(zip(DA_OUT, (O_L, O_D, O_D))):
        put(o, st, "DA_out%d" % k)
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
            assert dir_out is not None, f"lay {who} missing dir_out"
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
    # S0..S2 driven locally from each slot's own A confluent at (r, col+5)
    s_paths = [[] for _ in range(3)]
    s_len = 0
    print('route feed', flush=True)
    b_boxes = [(rr, cc) for r, col in SLOTS for rr in range(r + 1, r + 4) for cc in range(col - 5, col - 1)]
    a_short = []
    for k in (1, 0, 2):
        r, col = SLOTS[k]
        p = route(cells, a_starts[k], (r, col + 10), O_L, None, reserve=[x for i, x in enumerate(a_starts) if i != k] + b_boxes)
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
        p = route(cells, a_starts[k], (r, col + 10), O_L, a_len, reserve=[x for i, x in enumerate(a_starts) if i != k] + b_boxes)
        lay(cells, owners, p, "run%d" % k, dir_out=O_L)
        a_paths[k] = p
    from itertools import permutations
    b_exits = [(BC[0], BC[1] - 1), (BC[0] - 1, BC[1]), (BC[0], BC[1] + 1)]
    b_in = (BC[0] + 1, BC[1])
    b_paths = None
    for b_perm in permutations(b_exits):
        t_cells = dict(cells)
        t_owners = dict(owners)
        t_paths = [None, None, None]
        ok_b = True
        for k in (0, 1, 2):
            r, col = SLOTS[k]
            res = [x for i, x in enumerate(b_perm) if i != k] + [b_in]
            p = route(t_cells, b_perm[k], (r + 1, col - 3), O_R, reserve=res)
            if p is None:
                ok_b = False
                break
            lay(t_cells, t_owners, p, "B%d" % k, special=True, dir_out=O_R)
            t_paths[k] = p
        if ok_b:
            cells, owners = t_cells, t_owners
            b_paths = t_paths
            print('B perm=%s' % (list(b_perm),), flush=True)
            break
    if b_paths is None:
        print('FAIL: no B permutation routed all three', flush=True)
        sys.exit(1)
    feed = route(cells, (22, 71), b_in, O_U)
    lay(cells, owners, feed, "bfeed", dir_out=O_U)
    return cells, a_paths, s_paths, b_paths, a_len, s_len, owners


def run(bits, train_start, steps=360, built=None):
    cells = dict(built) if built else full(bits)[0]
    cells[(54, 75)] = O_R
    cells[(14, 50)] = T(0, R, 1) if bits[0] else O_R
    cells[(22, 50)] = T(0, R, 1) if bits[1] else O_R
    ag = vb.cu4.ActiveGrid(cells)
    A = []; AR = []; K = []
    watch = [DA, DA_IN, (60, 118), (62, 120), (61, 121)] + [(r, col + 5) for r, col in SLOTS] + list(SLOTS)
    first_ex = {pos: -1 for pos in watch}
    TAPS = {}; KILLS = {}
    for t in range(steps):
        if t == train_start:
            ag.set(54, 75, T(0, R, 1))
        for pos in watch:
            if first_ex[pos] == -1:
                v = ag.get(*pos)
                if excited(v) or (vn29.is_C(v) and v in (C(1, 0), C(1, 1))):
                    first_ex[pos] = t
        for k, (r, col) in enumerate(SLOTS):
            if k >= len(A) and excited(ag.get(r, col + 1)):
                A.append((k, t))
            if k >= len(AR) and excited(ag.get(r + 1, col + 4)):
                AR.append((k, t))
            if k not in TAPS and excited(ag.get(r + 1, col - 2)):
                TAPS[k] = t
            if k not in KILLS and excited(ag.get(r + 1, col - 1)):
                KILLS[k] = t
            if k >= len(K) and excited(ag.get(r + 1, col)):
                K.append((k, t))
        ag.step()
    return A, AR, K, first_ex, sorted(TAPS.items()), sorted(KILLS.items())


def main():
    try:
        cells, a_paths, s_paths, b_paths, a_len, s_len, owners = full()
        dir_vec = {R: (0, 1), UP: (-1, 0), LEFT: (0, -1), DN: (1, 0)}
        intended_prefixes = (
            ("b0_src", "b0_export"), ("b1_src", "b1_export"), ("b2_src", "b2_export"), ("b3_src", "b3_export"),
            ("b0_export", "b0_to_DA"), ("b0_to_DA", "DA_in"), ("DA_in", "dist_A"), ("b1_export", "bfeed"),
            ("DA_out", "run"), ("run", "slot"), ("slot", "slot"),
            ("B", "slot"), ("bfeed", "BC"),
        )
        aimed_edges = []
        unintended = []
        for (r, c), v in cells.items():
            if vn29.is_T(v):
                dr, dc = dir_vec[vn29.t_parts(v)[1]]
                if (r + dr, c + dc) in owners and owners[(r + dr, c + dc)] != owners[(r, c)]:
                    o1, o2 = owners[(r, c)], owners[(r + dr, c + dc)]
                    aimed_edges.append((o1, o2))
                    if not any(o1.startswith(p1) and o2.startswith(p2) for p1, p2 in intended_prefixes):
                        unintended.append(((r, c), o1, (r + dr, c + dc), o2))
        adj_diff = sum(
            1 for (r, c), own in owners.items()
            for nr, nc in ((r, c + 1), (r + 1, c))
            if (nr, nc) in owners and owners[(nr, nc)] != own
        )
        ok_edges = not unintended
        print("%s no collision: %d cells (set_guarded raises on differing overwrite; same-value unchecked), %d aimed cross-wire edges (%d unintended), %d parallel adjacencies; A runs %s, B %s cells (slot fires on A; strobe not an input at 3 slots, see step3_slot_from_band_gate.py; one-shot limit: rule_monotonicity_gate.py)"
              % ("PASS" if ok_edges else "FAIL", len(cells), len(aimed_edges), len(unintended), adj_diff, [len(p) for p in a_paths], [len(p) for p in b_paths]))
        if not ok_edges:
            print("FAIL unintended aimed edges:", unintended[:5])
            return 1
    except Cap:
        print("FAIL router hit the node cap of %d" % CAP)
        return 1
    ts = 117
    base_cells = dict(cells)
    A, AR, K, fex, _, _ = run((1, 0, 0, 0), ts, built=base_cells)
    same = len(AR) == 3 and len({t for _, t in AR}) == 1
    print("%s A=1 B=0: A inputs %s, arms %s, all three at one step %s"
          % ("PASS" if same else "FAIL", A, AR, same))
    if not same:
        print("trace A=1 B=0:", {p: fex[p] for p in fex}, flush=True)
    A2, AR2, K2, _, TAPS2, KILLS2 = run((1, 1, 0, 0), ts, built=base_cells)
    margin = min(t for _, t in K) - max(t for _, t in KILLS2) if (K and KILLS2) else -1
    ok11 = same and not AR2 and len(KILLS2) == 3 and margin > 0
    print("%s A=1 B=1: arms %s, taps %s, kills %s, margin %d steps (out %d - last kill %d)"
          % ("PASS" if ok11 else "FAIL", AR2, TAPS2, KILLS2, margin, min(t for _, t in K), max(t for _, t in KILLS2) if KILLS2 else -1))
    A3, AR3, K3, _, _, _ = run((0, 0, 0, 0), ts, built=base_cells)
    ok00 = same and not AR3
    print("%s A=0 B=0: arms %s outputs %s" % ("PASS" if ok00 else "FAIL", AR3, K3))
    return 0 if (same and ok11 and ok00) else 1


if __name__ == "__main__":
    sys.exit(main())
