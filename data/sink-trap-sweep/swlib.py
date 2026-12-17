"""swlib.py -- Langton ant sweep machinery for d = 2..100.

Conventions are the ones already fixed by the 3D/4D battery (antlib.py):
the ant carries an orthonormal frame of lattice axes, a rule maps colour c to a
body rotation X_c, the step is rotate the frame, move one cell along the new
heading, flip the colour left behind, colour 0 is unvisited.

What is new here is only representation.  At d = 100 the rotation group
2^d d! cannot be enumerated, so an orientation is carried as a signed
permutation and only the columns a rule actually needs are ever touched.

    orientation t: tuple of d ints, t[i] = s_i * (p_i + 1), s_i in {+1,-1}
    matrix M with M[i][p_i] = s_i;  composition (M1 M2)[i] = s1_i * M2[p1_i]

    frame after one step    f -> f . X_c          (body rotation, CHOICE)
    heading                 column 0 of f  =  +- e_{p^-1(0)}

A pure run of colour c applies X_c repeatedly, so the headings inside that run
are the run's start frame applied to a fixed cycle of X_c's own headings.  A
step therefore costs O(1) in d; the frame is recomposed only when the colour
changes, and then by binary exponentiation.

Verdicts
    V_period   the rigorous test, and the one the settling fraction uses
               periodic     heading sequence P-periodic (P <= pmax), zero net
                            displacement over P, board reproduced
               translating heading sequence P-periodic with displacement v,
                            board reproduced translated by v
               unbounded    neither inside the step budget
    V_disp     a displacement test with no period cap
               bounded      terminal drift <= DRIFT_BOUNDED cells/step
               drifting     terminal drift >= DRIFT_DRIFTING
               between      otherwise
"""

import math

import numpy as np

DRIFT_WINDOW = 2000
DRIFT_BOUNDED = 0.02
DRIFT_DRIFTING = 0.30


# ---------------------------------------------------------------- elements

def perm_sign(p):
    n = len(p)
    seen = [False] * n
    s = 1
    for i in range(n):
        if seen[i]:
            continue
        L = 0
        j = i
        while not seen[j]:
            seen[j] = True
            j = p[j]
            L += 1
        if L % 2 == 0:
            s = -s
    return s


def make_elem(perm, signs):
    return tuple(signs[i] * (perm[i] + 1) for i in range(len(perm)))


def compose(t1, t2):
    out = [0] * len(t1)
    for i, a in enumerate(t1):
        b = t2[a - 1 if a > 0 else -a - 1]
        out[i] = b if a > 0 else -b
    return tuple(out)


def identity(d):
    return tuple(range(1, d + 1))


def neg_identity(d):
    return tuple(-(i + 1) for i in range(d))


def rand_elem(d, rng):
    perm = [int(v) for v in rng.permutation(d)]
    signs = [1 if v > 0 else -1 for v in rng.integers(0, 2, size=d) * 2 - 1]
    if perm_sign(perm) * int(np.prod(signs)) != 1:
        signs[0] = -signs[0]
    return make_elem(perm, signs)


def order_of(t):
    """Order of a signed permutation, from its cycles.

    A cycle of length L whose signs multiply to +1 contributes L; if they
    multiply to -1 the element flips that cycle's signs as well, so it
    contributes 2L.  The order is the lcm.  This is O(d); iterating powers
    until the identity costs O(order) and a random signed permutation in S_97
    can have order in the millions, which is what made high d crawl.
    """
    d = len(t)
    p = [abs(v) - 1 for v in t]
    seen = [False] * d
    k = 1
    for i in range(d):
        if seen[i]:
            continue
        j = i
        L = 0
        prod = 1
        while not seen[j]:
            seen[j] = True
            if t[j] < 0:
                prod = -prod
            L += 1
            j = p[j]
        k = k * (L if prod > 0 else 2 * L) // math.gcd(k, (L if prod > 0 else 2 * L))
    return k


def cycle_of_zero(t):
    p = [abs(v) - 1 for v in t]
    j = 0
    L = 1
    while p[j] != 0:
        j = p[j]
        L += 1
    return L


def xpow(x, j):
    """X^j by binary exponentiation."""
    d = len(x)
    if j == 0:
        return identity(d)
    if j == 1:
        return x
    result = None
    base = x
    k = j
    while k:
        if k & 1:
            result = base if result is None else compose(result, base)
        k >>= 1
        if k:
            base = compose(base, base)
    return result


def colmap(x):
    """For each column a of X: the row i holding its entry and that entry's sign."""
    cm = [None] * len(x)
    for i, v in enumerate(x):
        cm[abs(v) - 1] = (i, 1 if v > 0 else -1)
    return tuple(cm)


def compose_cols(g, cm):
    """Frame g held column-wise, composed on the right by X given as colmap.

    g[a] = s*(i+1) means column a of the frame is s*e_i.  Column a of g.X is
    s_i * column i of g, so the update is O(d) and the heading is g[0].
    """
    return tuple(sg * g[i] for (i, sg) in cm)


def heading_cycle(x):
    """heads[j] = (axis, sign) of X^j e_0 for j = 0..K-1, X^K e_0 = e_0."""
    I = identity(len(x))
    cm = colmap(x)
    heads = []
    cur = I
    while True:
        v = cur[0]
        heads.append((abs(v) - 1, 1 if v > 0 else -1))
        cur = compose_cols(cur, cm)
        if cur == I:
            break
    return heads


def apply_frame(f, a, s):
    """World heading of body heading s*e_a under frame f."""
    v = f[a]
    return (abs(v) - 1, s if v > 0 else -s)


# ------------------------------------------------------------------ the run

def simulate(x0, x1, steps):
    """One run.  Returns heading sequence, checkpoints, terminal positions."""
    d = len(x0)
    heads0 = heading_cycle(x0)
    heads1 = heading_cycle(x1)
    K0 = len(heads0)
    K1 = len(heads1)

    board = {}
    pos = [0] * d
    key = tuple(pos)
    frun = identity(d)
    c_run = -1
    j_run = 0
    seq = bytearray()
    rad = {}
    marks = sorted({m for m in (1, 10, 100, 1000, 10000, steps) if m <= steps})
    ms = set(marks)
    tail_from = max(0, steps - DRIFT_WINDOW)
    pos_tail = None
    rmax = 0

    for t in range(steps):
        if t in ms:
            rad[t] = max(abs(v) for v in pos)
        if t == tail_from:
            pos_tail = list(pos)
        inb = key in board
        if inb:
            del board[key]
            c = 1
        else:
            board[key] = 1
            c = 0
        if c != c_run:
            if c_run >= 0:
                frun = compose_cols(frun, colmap(xpow(x0 if c_run == 0 else x1, j_run)))
            c_run = c
            j_run = 0
        if c == 0:
            a, s = heads0[(j_run + 1) % K0]
        else:
            a, s = heads1[(j_run + 1) % K1]
        a, s = apply_frame(frun, a, s)
        seq.append(2 * a + (0 if s > 0 else 1))
        pos[a] += s
        key = tuple(pos)
        j_run += 1
        v = pos[a]
        if v > rmax:
            rmax = v
        elif -v > rmax:
            rmax = -v

    rad[steps] = max(abs(v) for v in pos)
    if pos_tail is None:
        pos_tail = [0] * d
    tail = [pos[i] - pos_tail[i] for i in range(d)]
    w = steps - tail_from
    drift = (sum(v * v for v in tail) ** 0.5 / w) if w > 0 else 0.0
    return {"seq": seq, "pos": pos, "board": board, "rad": rad,
            "drift": drift, "rmax": rad[steps], "d": d}


def _trace_with_snap(x0, x1, steps, snap_at, windows=()):
    """Second pass: board snapshots at snap_at, cells visited from track_from."""
    d = len(x0)
    heads0 = heading_cycle(x0)
    heads1 = heading_cycle(x1)
    K0 = len(heads0)
    K1 = len(heads1)
    board = {}
    pos = [0] * d
    key = tuple(pos)
    frun = identity(d)
    c_run = -1
    j_run = 0
    snaps = {}
    frames = {}
    visited = [set() for _ in windows]
    for t in range(steps + 1):
        if t in snap_at:
            snaps[t] = frozenset(board)
            if c_run >= 0:
                frames[t] = compose_cols(
                    frun, colmap(xpow(x0 if c_run == 0 else x1, j_run)))
            else:
                frames[t] = frun
        if t == steps:
            break
        for wi, (a, b) in enumerate(windows):
            if a <= t < b:
                visited[wi].add(key)
        inb = key in board
        if inb:
            del board[key]
            c = 1
        else:
            board[key] = 1
            c = 0
        if c != c_run:
            if c_run >= 0:
                frun = compose_cols(frun, colmap(xpow(x0 if c_run == 0 else x1, j_run)))
            c_run = c
            j_run = 0
        if c == 0:
            a, s = heads0[(j_run + 1) % K0]
        else:
            a, s = heads1[(j_run + 1) % K1]
        a, s = apply_frame(frun, a, s)
        pos[a] += s
        key = tuple(pos)
        j_run += 1
    return snaps, visited, frames


GOLD = 0x9E3779B97F4A7C15
MASK64 = (1 << 64) - 1


def exact_pass(x0, x1, steps):
    """Exact state-repeat detection: (position, frame, board fingerprint).

    Returns (onset, period) for the first repeat, or None.  The frame is
    identified by the hash of the current run's start frame together with the
    run colour and step count, which is exact within a run and only ever
    conflates states whose frames are equal, never the reverse.
    """
    d = len(x0)
    heads0 = heading_cycle(x0)
    heads1 = heading_cycle(x1)
    K0 = len(heads0)
    K1 = len(heads1)
    board = {}
    pos = [0] * d
    key = tuple(pos)
    frun = identity(d)
    fh = hash(frun)
    c_run = -1
    j_run = 0
    n1 = 0
    hsh = 0
    seen = {}
    for t in range(steps):
        inb = key in board
        if inb:
            del board[key]
            n1 -= 1
        else:
            board[key] = 1
            n1 += 1
        hsh ^= (hash(key) * GOLD) & MASK64
        # the position enters the state key as its hash: at d = 100 storing the
        # tuple itself costs ~100 MB and thrashes, and a 64-bit collision among
        # 20000 states is about 1e-11 per rule.
        st = (hash(key), fh, c_run, (j_run % K0) if c_run == 0 else
              ((j_run % K1) if c_run == 1 else 0), hsh, n1)
        prev = seen.get(st)
        if prev is not None:
            return prev, t - prev
        seen[st] = t
        c = 1 if inb else 0
        if c != c_run:
            if c_run >= 0:
                frun = compose_cols(frun, colmap(xpow(x0 if c_run == 0 else x1, j_run)))
                fh = hash(frun)
            c_run = c
            j_run = 0
        if c == 0:
            a, s = heads0[(j_run + 1) % K0]
        else:
            a, s = heads1[(j_run + 1) % K1]
        a, s = apply_frame(frun, a, s)
        pos[a] += s
        key = tuple(pos)
        j_run += 1
    return None


def find_period(seq, pmax):
    b = bytes(seq)
    L = len(b)
    lim = min(pmax, L // 3)
    for P in range(1, lim + 1):
        tail = b[-P:]
        if tail == b[-2 * P:-P] and tail == b[-3 * P:-2 * P]:
            return P
    return None


def shift_keys(keys, disp):
    d = len(disp)
    return frozenset(tuple(k[i] + disp[i] for i in range(d)) for k in keys)


def period_verdict(x0, x1, steps, pmax=2000, r=None):
    """periodic / translating / unbounded, with the board reproduction check.

    The heading sequence fixes a candidate period P; the board can have a
    longer period than the headings (an ant that retraces a cell needs two
    heading cycles to restore it), so multiples kP for k = 1..4 are tested.
    """
    if r is None:
        r = simulate(x0, x1, steps)
    seq = r["seq"]
    d = len(x0)
    P = find_period(seq, pmax)
    out = {"cls": "unbounded", "period": None, "disp": None, "how": None}
    if P is None:
        hit = exact_pass(x0, x1, steps)
        if hit is not None:
            out["cls"] = "periodic"
            out["period"] = hit[1]
            out["onset"] = hit[0]
            out["disp"] = [0] * d
            out["how"] = "exact-repeat"
        return out, r
    ks = [k for k in (1, 2, 3, 4) if steps - 3 * k * P >= 0]
    times = set()
    for k in ks:
        times.add(steps - 3 * k * P)
        times.add(steps - 2 * k * P)
    wins = [(steps - 3 * k * P, steps - 2 * k * P) for k in ks]
    snaps, visited, frames = _trace_with_snap(x0, x1, steps, times, wins)
    for k in ks:
        t0 = steps - 3 * k * P
        t1 = t0 + k * P
        if t0 not in snaps or t1 not in snaps:
            continue
        b0 = snaps[t0]
        b1 = snaps[t1]
        disp = [0] * d
        for t in range(t0, t1):
            code = seq[t]
            disp[code >> 1] += 1 if (code & 1) == 0 else -1
        if all(v == 0 for v in disp):
            if b0 == b1:
                out["cls"] = "periodic"
                out["period"] = k * P
                out["disp"] = disp
                out["onset"] = t0
                out["how"] = "heading-period"
                return out, r
            continue
        V = visited[ks.index(k)]
        lhs = shift_keys(frozenset(b0) & V, disp)
        rhs = frozenset(b1) & shift_keys(V, disp)
        if lhs == rhs:
            out["cls"] = "translating"
            out["period"] = k * P
            out["disp"] = disp
            out["onset"] = t0
            out["how"] = "heading-period"
            return out, r
    return out, r


def disp_verdict(drift):
    if drift <= DRIFT_BOUNDED:
        return "bounded"
    if drift >= DRIFT_DRIFTING:
        return "drifting"
    return "between"


# ---------------------------------------------------------------- features

def feature_row(x0, x1, d):
    p0 = [abs(v) - 1 for v in x0]
    p1 = [abs(v) - 1 for v in x1]
    seen = {0}
    stack = [0]
    while stack:
        c = stack.pop()
        for p in (p0, p1):
            n = p[c]
            if n not in seen:
                seen.add(n)
                stack.append(n)
    rank = len(seen)
    ident0 = 1 if x0 == identity(d) else 0
    ident1 = 1 if x1 == identity(d) else 0
    nid = neg_identity(d)
    iso0 = 1 if compose(x0, x0) == nid else 0
    iso1 = 1 if compose(x1, x1) == nid else 0
    o0 = order_of(x0)
    o1 = order_of(x1)
    cs0 = cycle_of_zero(x0)
    cs1 = cycle_of_zero(x1)
    supp0 = d - sum(1 for i in range(d) if x0[i] == i + 1)
    supp1 = d - sum(1 for i in range(d) if x1[i] == i + 1)
    return {
        "d": d,
        "rank": rank,
        "commute": 1 if compose(x0, x1) == compose(x1, x0) else 0,
        "ident0": ident0, "ident1": ident1,
        "same": 1 if x0 == x1 else 0,
        "iso0": iso0, "iso1": iso1,
        "iso_any": max(iso0, iso1),
        "order0": o0, "order1": o1,
        "cyc0": cs0, "cyc1": cs1,
        "cyc_max": max(cs0, cs1),
        "single_span": max(cs0, cs1),
        "supp0": supp0, "supp1": supp1,
        "sign0": perm_sign(p0), "sign1": perm_sign(p1),
        "dmod2": d % 2, "dmod3": d % 3, "dmod4": d % 4,
    }


def bipartite_tristate(x0, x1, d, cap=4000):
    """1 bipartite, 0 not, -1 undetermined.

    Certified not bipartite when a generator has odd order (an odd-length
    relation) or is the identity (a self-loop).  Certified bipartite when both
    generators have odd permutation parity: f -> parity(p_f) is then a
    Z2-grading.  Otherwise a bounded BFS on the reachable orientation graph
    settles it when that graph is small, else -1.
    """
    if x0 == identity(d) or x1 == identity(d):
        return 0
    if order_of(x0) % 2 == 1 or order_of(x1) % 2 == 1:
        return 0
    if perm_sign([abs(v) - 1 for v in x0]) == -1 and \
       perm_sign([abs(v) - 1 for v in x1]) == -1:
        return 1
    I = identity(d)
    lid = {I: 0}
    order = [I]
    qi = 0
    while qi < len(order):
        o = order[qi]
        qi += 1
        for x in (x0, x1):
            o2 = compose(o, x)
            if o2 not in lid:
                if len(order) >= cap:
                    return -1
                lid[o2] = len(order)
                order.append(o2)
    m = len(order)
    adj = [[] for _ in range(m)]
    for i, o in enumerate(order):
        for x in (x0, x1):
            j = lid[compose(o, x)]
            adj[i].append(j)
            adj[j].append(i)
    col = [-1] * m
    for s in range(m):
        if col[s] != -1:
            continue
        col[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if col[v] == -1:
                    col[v] = col[u] ^ 1
                    stack.append(v)
                elif col[v] == col[u]:
                    return 0
    return 1


def minus_identity_member(x0, x1, d, cap=2000):
    """Is -I in the generated rotation group?  1 yes, 0 no, -1 undetermined.

    -I has det (-1)^d, so it is never in SO(d) for odd d: the stratum is empty
    there and the answer is a structural 0, not a measurement.  For even d the
    exact test is a BFS of the generated group; it is capped, and a cheap
    sufficient test (a power of one generator equal to -I) runs first because
    it is O(d) and catches the common case.
    """
    nid = neg_identity(d)
    if d % 2 == 1:
        return 0
    for x in (x0, x1):
        cur = identity(d)
        for _ in range(2 * d + 2):
            cur = compose(cur, x)
            if cur == nid:
                return 1
            if cur == identity(d):
                break
    I = identity(d)
    seen = {I}
    frontier = [I]
    while frontier:
        M = frontier.pop()
        for x in (x0, x1):
            M2 = compose(M, x)
            if M2 == nid:
                return 1
            if M2 not in seen:
                if len(seen) >= cap:
                    return -1
                seen.add(M2)
                frontier.append(M2)
    return 0
