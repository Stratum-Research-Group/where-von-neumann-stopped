"""design_rules.py -- the rule set as a design space, with the analytic toolkit on top.

Factors, full factorial, every configuration run:
  role        role by entry direction (geometry) or by internal state (a flag in the ant)
  order       fixed total order by ant id, or a random order each tick
  collision   refuse an occupied cell, queue, or ignore
  ants        2 or 3 ants on the lattice

Outcomes over 20 collision-prone ant pairs: collisions, refusals, steps, cells.
"""
import itertools, json
import numpy as np
import rules as RL
import rules3 as R3
import design as D

FACTORS = ['role', 'order', 'collision', 'ants']
LEVELS = {'role': [0, 1], 'order': [0, 1], 'collision': [0, 1, 2], 'ants': [2, 3]}
ORDERS = {0: 'id', 1: 'random'}
POLICIES = {0: 'refuse', 1: 'queue', 2: 'ignore'}
OUTCOMES = ['collisions', 'refusals', 'steps', 'cells']


def evaluate(cfg):
    RL.ROLE_STATE = bool(cfg['role'])
    pairs = R3.find_collisions(60, seed=7)[:6]
    tot = dict(collisions=0, refusals=0, steps=0, cells=0)
    for a1, h1, a2, h2, _ in pairs:
        for seed in range(4):
            rng = __import__('random').Random(seed)
            r = R3.collide_run(a1, h1, policy=POLICIES[cfg['collision']], order=ORDERS[cfg['order']],
                               a2=a2, h2=h2, rng=rng)
            for k in tot:
                tot[k] += r[k]
    RL.ROLE_STATE = False
    return tot


def main():
    rows = []
    for combo in itertools.product(*[LEVELS[f] for f in FACTORS]):
        cfg = dict(zip(FACTORS, combo))
        res = evaluate(cfg)
        rows.append(dict(cfg, **res))
        print(cfg, res, flush=True)
    D.FACTORS = FACTORS
    X = np.array([[r[f] for f in FACTORS] for r in rows], dtype=float)
    Z, eig, vec, mu, sd = D.pca(X)
    expl = eig / eig.sum()
    out = ["PCA ON THE RULE-SET DESIGN SPACE",
           f"{len(rows)} configurations (full factorial), {len(FACTORS)} standardised factors, seed 12345",
           "", "eigenvalues and explained variance"]
    for i, (e, v) in enumerate(zip(eig, expl)):
        out.append(f"  PC{i+1}  eigenvalue {e:8.4f}  explained {100*v:6.2f}%")
    out += ["", "loadings"]
    out.append("  " + " " * 14 + "".join(f"PC{i+1:<9d}" for i in range(len(FACTORS))))
    for j, f in enumerate(FACTORS):
        out.append(f"  {f:14s}" + "".join(f"{vec[j, i]:+9.3f}" for i in range(len(FACTORS))))
    out += ["", "correlation of each outcome with each component"]
    out.append("  " + " " * 14 + "".join(f"PC{i+1:<9d}" for i in range(len(FACTORS))))
    for o in OUTCOMES:
        y = np.array([r[o] for r in rows], dtype=float)
        yz = (y - y.mean()) / (y.std() or 1.0)
        out.append(f"  {o:14s}" + "".join(f"{float(np.dot(Z[:, i], yz) / len(y)):+9.3f}"
                                          for i in range(len(FACTORS))))
    open('pca_output.txt', 'w').write("\n".join(out) + "\n")
    print("\n".join(out))
    lines = []
    for o in OUTCOMES:
        S, V = D.sobol_exact(rows, o)
        lines.append(f"SOBOL, exact from the full factorial, outcome = {o} (V = {V:.4f})")
        for f in FACTORS:
            lines.append(f"  {f:14s} S1 {S[f][0]:+.4f}   ST {S[f][1]:+.4f}")
        lines.append("")
    for o in OUTCOMES:
        m = D.morris_grid(rows, o)
        lines.append(f"MORRIS, elementary effects, outcome = {o}")
        for f in FACTORS:
            a, b, c, n = m[f]
            lines.append(f"  {f:14s} mu {a:+10.3f}  mu* {b:10.3f}  sigma {c:10.3f}  n {n}")
        lines.append("")
    open('tables_sobol_morris.txt', 'w').write("\n".join(lines) + "\n")
    print("\n".join(lines))
    lines = []
    for o in OUTCOMES:
        vals = [r[o] for r in rows]
        qs = np.quantile(np.array(vals, dtype=float), [0.25, 0.5, 0.75])
        binned = [int(np.searchsorted(qs, v)) for v in vals]
        lines.append(f"MUTUAL INFORMATION WITH THE OUTCOME, outcome = {o} (quartile bins)")
        for f in FACTORS:
            lines.append(f"  {f:14s} {D.mi([r[f] for r in rows], binned):.4f} bits")
        lines.append("")
    lab, C = D.kmeans(Z, 4)
    lines.append("K-MEANS, k = 4, standardised design, seed 12345")
    for j in range(4):
        idx = [i for i in range(len(rows)) if lab[i] == j]
        lines.append(f"  cluster {j}: n={len(idx):3d}  mean collisions {np.mean([rows[i]['collisions'] for i in idx]):6.2f}"
                     f"  mean refusals {np.mean([rows[i]['refusals'] for i in idx]):6.2f}"
                     + "".join(f"  {f} {C[j, k]:+6.2f}" for k, f in enumerate(FACTORS)))
    lines.append(f"  MI(cluster ; collisions) = {D.mi(list(lab), [r['collisions'] for r in rows]):.4f} bits")
    lines.append(f"  MI(cluster ; refusals)   = {D.mi(list(lab), [r['refusals'] for r in rows]):.4f} bits")
    open('tables_mi_kmeans.txt', 'w').write("\n".join(lines) + "\n")
    print("\n".join(lines))
    json.dump(rows, open('rules_rows.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
