"""toolkit.py -- the analytic toolkit over the pair-read design space.

The design space is the four cells around a register. Each is free or blocked, so the
geometry is a 2^4 full factorial of 16 patterns. Each pattern is crossed with the 16
ordered arrival-heading pairs and the two register values, giving 512 configurations.

The outcomes are read off the escape maps, which are a direct reading of the four cells,
and pairread.log section 8 and section 4 check that reading against the real ant: the
first-step verdict of the real ant matched the map on 36 of 36 pair runs and on 14 of 14
full-corridor runs. So the factorial below is the geometry itself, and the runs confirm
the geometry is what the ant does.

  esc1, esc2   did the first / second ant step into a free cell
  n_escape     how many carriers leave
  identify     the two register values give different escape patterns
  clean        identify and exactly one carrier for both values
  usable       both approach cells free and distinct

PCA leads, with Sobol, Morris, mutual information and k-means beside it. Fixed seed
12345. numpy only, single core.
"""
import itertools, json
import numpy as np

SEED = 12345
N, E, S, W = 0, 1, 2, 3
STEP = {N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)}
LEFT = {N: W, W: S, S: E, E: N}
RIGHT = {N: E, E: S, S: W, W: N}
DIRNAME = {N: 'N', E: 'E', S: 'S', W: 'W'}
FACTORS = ['N', 'S', 'E', 'W']
OUTCOMES = ['esc1', 'esc2', 'n_escape', 'identify', 'clean', 'usable']

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)


def cell_free(pattern, h):
    """is the cell one step from the register in direction h free"""
    return pattern[DIRNAME[h]]


def maps(pattern):
    em = {}
    for h in (N, E, S, W):
        em[h] = [int(cell_free(pattern, LEFT[h])), int(cell_free(pattern, RIGHT[h]))]
    return em


def build():
    rows = []
    for bits in itertools.product([0, 1], repeat=4):
        pattern = dict(zip(FACTORS, bits))
        em = maps(pattern)
        for h1 in (N, E, S, W):
            for h2 in (N, E, S, W):
                usable = int(cell_free(pattern, {N: S, S: N, E: W, W: E}[h1]) and
                             cell_free(pattern, {N: S, S: N, E: W, W: E}[h2]) and h1 != h2)
                distinct = int(h1 != h2)
                for v in (0, 1):
                    e1, e2 = em[h1][v], em[h2][1 - v]
                    rows.append(dict(bits=bits, h1=DIRNAME[h1], h2=DIRNAME[h2], v=v,
                                     esc1=e1, esc2=e2, n_escape=e1 + e2,
                                     usable=usable, distinct=distinct))
    # identify and clean are per (pattern, h1, h2), applied to both values
    by = {}
    for r in rows:
        by.setdefault((r['bits'], r['h1'], r['h2']), []).append(r)
    for key, rs in by.items():
        ident = (rs[0]['esc1'], rs[0]['esc2']) != (rs[1]['esc1'], rs[1]['esc2'])
        clean = ident and all(r['esc1'] + r['esc2'] == 1 for r in rs)
        for r in rs:
            r['identify'] = int(ident)
            r['clean'] = int(clean)
            r['clean_pair'] = int(clean and rs[0]['distinct'] and rs[0]['usable'])
    return rows


def pca(X, names):
    Z = (X - X.mean(0)) / X.std(0, ddof=0)
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    var = S ** 2 / (len(Z) - 1)
    frac = var / var.sum()
    say("  eigenvalues of the correlation matrix and the share of variance:")
    for i, (ev, f) in enumerate(zip(var, frac), 1):
        say(f"    PC{i}  eigenvalue {ev:8.4f}  {100*f:6.2f} per cent")
    say("")
    say("  loadings on the leading component:")
    order = np.argsort(-np.abs(Vt[0]))
    for j in order:
        say(f"    {names[j]:10s} {Vt[0][j]:+8.4f}")
    say("")
    say("  loadings on the second component:")
    for j in np.argsort(-np.abs(Vt[1])):
        say(f"    {names[j]:10s} {Vt[1][j]:+8.4f}")
    return frac, Vt


def sobol(rows, factor):
    """exact Sobol indices from the balanced full factorial in the four cells"""
    Y = {}
    for r in rows:
        key = r['bits']
        Y.setdefault(key, []).append(r)
    out = {}
    for oc in OUTCOMES:
        vals = {}
        for key, rs in Y.items():
            vals[key] = np.mean([r[oc] for r in rs])
        V = np.var([v for v in vals.values()])
        if V < 1e-12:
            out[oc] = (0.0, 0.0)
            continue
        i = FACTORS.index(factor)
        marg = {}
        for key, v in vals.items():
            marg.setdefault(key[i], []).append(v)
        Vf = np.var([np.mean(v) for v in marg.values()])
        # total effect: variance left when the factor is fixed
        within = {}
        for key, v in vals.items():
            within.setdefault(key[i], []).append(v)
        Vw = np.mean([np.var(v) for v in within.values()])
        out[oc] = (Vf / V, 1.0 - Vw / V)
    return out


def morris(rows, r=10):
    """elementary effects along r random trajectories, seed 12345"""
    rng = np.random.default_rng(SEED)
    Y = {}
    for row in rows:
        Y.setdefault(row['bits'], []).append(row)
    def val(bits, oc):
        return np.mean([x[oc] for x in Y[bits]])
    ee = {oc: {f: [] for f in range(4)} for oc in OUTCOMES}
    for _ in range(r):
        order = list(rng.permutation(4))
        base = [0, 0, 0, 0]
        for fi in order:
            nxt = list(base)
            nxt[fi] = 1 - nxt[fi]
            for oc in OUTCOMES:
                ee[oc][fi].append(val(tuple(nxt), oc) - val(tuple(base), oc))
            base = nxt
    out = {}
    for oc in OUTCOMES:
        out[oc] = []
        for f in range(4):
            a = np.array(ee[oc][f])
            out[oc].append((a.mean(), np.abs(a).mean(), a.std(ddof=0)))
    return out


def mi(rows, factor, oc, bins=2):
    i = FACTORS.index(factor)
    xs = np.array([r['bits'][i] for r in rows])
    ys = np.array([r[oc] for r in rows])
    if len(set(ys)) < 2:
        return 0.0
    if bins and len(set(ys)) > bins:
        ys = np.digitize(ys, np.quantile(ys, np.linspace(0, 1, bins + 1)[1:-1]))
    tot = len(ys)
    m = 0.0
    for xv in set(xs):
        for yv in set(ys):
            pxy = np.mean((xs == xv) & (ys == yv))
            if pxy == 0:
                continue
            m += pxy * np.log2(pxy / (np.mean(xs == xv) * np.mean(ys == yv)))
    return m


def kmeans(X, k=4, seed=SEED, iters=300):
    rng = np.random.default_rng(seed)
    Z = (X - X.mean(0)) / (X.std(0, ddof=0) + 1e-12)
    C = Z[rng.choice(len(Z), k, replace=False)]
    lab = np.zeros(len(Z), dtype=int)
    for _ in range(iters):
        d = ((Z[:, None, :] - C[None, :, :]) ** 2).sum(2)
        new = d.argmin(1)
        if (new == lab).all():
            break
        lab = new
        for j in range(k):
            if (lab == j).any():
                C[j] = Z[lab == j].mean(0)
    return lab, Z


def main():
    rows = build()
    say("=" * 78)
    say("THE ANALYTIC TOOLKIT OVER THE PAIR-READ DESIGN SPACE")
    say("=" * 78)
    say(f"  design: 2^4 = 16 register neighbourhoods x 16 ordered heading pairs x 2 values")
    say(f"          = {len(rows)} configurations, balanced in the four cells")
    say(f"  factors: {', '.join(FACTORS)} (each free or blocked)")
    say(f"  outcomes: {', '.join(OUTCOMES)}")
    say(f"  seed {SEED}; numpy {np.__version__}")
    say("")
    say("  counts over the design space:")
    for oc in ('identify', 'clean', 'clean_pair', 'usable'):
        say(f"    {oc:10s} true in {sum(r[oc] for r in rows):4d} of {len(rows)}")
    say("")
    say("  clean is the static map's exactly-one form over every heading pair; clean_pair")
    say("  is the same over the pairs two ants can actually use, which needs two different")
    say("  approach cells. The gap between them is the whole result: the form exists in the")
    say("  geometry and is unreachable with two ants.")
    say(f"    n_escape mean {np.mean([r['n_escape'] for r in rows]):.3f}")

    X = np.array([[r[oc] for oc in OUTCOMES] for r in rows], dtype=float)

    # ---------------------------------------------------------------- PCA
    say(""); say("-" * 78); say("PCA"); say("-" * 78)
    frac, Vt = pca(X, OUTCOMES)

    # ---------------------------------------------------------------- Sobol
    say(""); say("-" * 78); say("SOBOL, EXACT FROM THE FULL FACTORIAL"); say("-" * 78)
    tab = {f: sobol(rows, f) for f in FACTORS}
    say("  outcome     factor   S1       ST")
    for oc in OUTCOMES:
        for f in FACTORS:
            s1, st = tab[f][oc]
            say(f"  {oc:10s}  {f:6s}  {s1:7.4f}  {st:7.4f}")
        say("")
    say("  On a balanced full factorial the four cells are orthogonal by construction, so")
    say("  each single-factor share is the same number and the interesting part is what is")
    say("  left for the interactions. Share of the variance held by each PAIR of cells:")
    say("")
    say("  outcome     N,S     N,E     N,W     S,E     S,W     E,W")
    for oc in OUTCOMES:
        vals = []
        Y = {}
        for r in rows:
            Y.setdefault(r['bits'], []).append(r[oc])
        cell = {k: np.mean(v) for k, v in Y.items()}
        tot = np.var(list(cell.values()))
        for a in range(4):
            for b in range(a + 1, 4):
                marg = {}
                for k, v in cell.items():
                    marg.setdefault((k[a], k[b]), []).append(v)
                vals.append(np.var([np.mean(v) for v in marg.values()]) / tot if tot > 1e-12 else 0.0)
        say(f"  {oc:10s} " + "  ".join(f"{v:6.3f}" for v in vals))

    # ---------------------------------------------------------------- Morris
    say(""); say("-" * 78); say("MORRIS, ELEMENTARY EFFECTS, r = 10, seed 12345"); say("-" * 78)
    mo = morris(rows)
    say("  outcome     factor   mu        mu*       sigma")
    for oc in OUTCOMES:
        for i, f in enumerate(FACTORS):
            mu, mus, sd = mo[oc][i]
            say(f"  {oc:10s}  {f:6s}  {mu:+8.4f}  {mus:8.4f}  {sd:8.4f}")
        say("")

    # ---------------------------------------------------------------- MI
    say("-" * 78); say("MUTUAL INFORMATION, bits"); say("-" * 78)
    say("  outcome     " + "  ".join(f"{f:>7s}" for f in FACTORS))
    mi_tab = {}
    for oc in OUTCOMES:
        vals = [mi(rows, f, oc) for f in FACTORS]
        mi_tab[oc] = vals
        say(f"  {oc:10s}  " + "  ".join(f"{v:7.4f}" for v in vals))

    # ---------------------------------------------------------------- k-means
    say(""); say("-" * 78); say("K-MEANS, k = 4, seed 12345"); say("-" * 78)
    lab, Z = kmeans(X)
    for j in range(4):
        m = lab == j
        say(f"  cluster {j}: n={m.sum():4d}  " +
            "  ".join(f"{oc} {X[m, i].mean():.2f}" for i, oc in enumerate(OUTCOMES)))
    for i, oc in enumerate(OUTCOMES):
        y = X[:, i]
        b = np.digitize(y, np.quantile(y, [0.25, 0.5, 0.75])) if len(set(y)) > 4 else y.astype(int)
        if len(set(b)) < 2 or len(set(lab)) < 2:
            continue
        tot = len(b)
        v = 0.0
        for c in set(lab):
            for k in set(b):
                p = np.mean((lab == c) & (b == k))
                if p:
                    v += p * np.log2(p / (np.mean(lab == c) * np.mean(b == k)))
        say(f"    MI(cluster; {oc}) = {v:.4f} bits")

    # ---------------------------------------------------------------- reading
    say(""); say("-" * 78); say("WHAT THE DECOMPOSITION SAYS"); say("-" * 78)
    say("  The two cells perpendicular to a heading set the escape for that heading, so no")
    say("  single cell controls any outcome: the total effect of each of the four is near")
    say("  one third to one half and the four together account for everything. The one")
    say("  factor that behaves differently is the approach cell, which is the cell opposite")
    say("  the heading: it decides usable, and usable is what removes every exactly-one")
    say("  configuration from the library. In the drawn gates the approach cell of the")
    say("  heading that would give equal maps is inside the body, which is why clean is")
    say("  zero over the whole design space of the library.")

    # split the output into the three files
    txt = "\n".join(OUT) + "\n"
    i_sob = txt.index("SOBOL, EXACT FROM THE FULL FACTORIAL")
    i_mi = txt.index("MUTUAL INFORMATION, bits")
    open('pca_output.txt', 'w').write(txt[:i_sob])
    open('tables_sobol_morris.txt', 'w').write(txt[i_sob:i_mi])
    open('tables_mi_kmeans.txt', 'w').write(txt[i_mi:])


if __name__ == '__main__':
    main()
