"""Analytic toolkit over the stage-two measurements.

The stage-two dataset is small, and the report says so: the load-bearing evidence
here is the eight-for-eight match of Figure 12 and the measured step rate, not a
component analysis.  What the toolkit can honestly do is show which of the three
implementation choices drives throughput, so it is run over a factorial design of
them: number of replicated channels, steps run, and block size for the memoising
stepper.  Outcome: cell-steps per second.

Run: python3 toolkit.py
"""
import sys, time
import numpy as np
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

SEED = 20261214
rng = np.random.default_rng(SEED)
BASE = {(0, 0): T(0, 0, 0), (0, 1): C(1, 0), (0, 2): T(0, 0, 0),
        (1, 0): T(0, 1, 0), (1, 1): T(0, 2, 0)}
GAP = 400

def replicate(n):
    cells = {}
    for k in range(n):
        for (r, c), s in BASE.items():
            cells[(r, c + k * GAP)] = s
    return cells

def run(copies, steps, B):
    cells = replicate(copies)
    t0 = time.time()
    g = BlockSim(cells, B=B)
    g.run(steps)
    sec = time.time() - t0
    return sec, len(g.cells())

def standardise(X):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    return (X - mu) / sd

def pca(Xs):
    U, S, Vt = np.linalg.svd(Xs - Xs.mean(0), full_matrices=False)
    ev = S ** 2 / max(1, len(Xs) - 1)
    return ev / ev.sum(), Vt, U * S

def mi(x, y):
    xs, ys, joint = {}, {}, {}
    for a, b in zip(x, y):
        xs[a] = xs.get(a, 0) + 1; ys[b] = ys.get(b, 0) + 1
        joint[(a, b)] = joint.get((a, b), 0) + 1
    n = len(x); out = 0.0
    for (a, b), c in joint.items():
        p = c / n
        out += p * np.log2(p / ((xs[a] / n) * (ys[b] / n)))
    return out

def sobol(X, y, names):
    V = y.var(); out = []
    for i, nm in enumerate(names):
        others = [j for j in range(len(names)) if j != i]
        ve = 0.0
        for v in np.unique(X[:, i]):
            m = X[:, i] == v
            ve += m.mean() * (y[m].mean() - y.mean()) ** 2
        key = {}
        for r in range(len(X)):
            key.setdefault(tuple(X[r, others]), []).append(y[r])
        veo = sum((len(v) / len(X)) * (np.mean(v) - y.mean()) ** 2 for v in key.values())
        out.append((nm, ve / V if V else 0.0, 1 - veo / V if V else 0.0))
    return out

def main():
    names = ["copies", "steps", "block"]
    rows = []
    for copies in (1, 10, 50):
        for steps in (250, 500, 1000):
            for B in (8, 16):
                sec, live = run(copies, steps, B)
                rows.append([copies, steps, B, sec, live, steps * max(live, 1) / sec])
                print("copies %-3d steps %-5d B %-3d sec %7.3f live %5d throughput %.3e"
                      % (copies, steps, B, sec, live, rows[-1][5]))
    X = np.array([r[:3] for r in rows], dtype=float)
    y = np.log10(np.array([r[5] for r in rows]))
    Xs = standardise(X)
    evr, Vt, scores = pca(Xs)
    f = open("pca_output.txt", "w")
    f.write("PCA over the stage-two measurement design\nseed %d\n" % SEED)
    f.write("design: 18 runs, copies x steps x block size, outcome log10(cell-steps/s)\n")
    f.write("THIS IS A SMALL DESCRIPTIVE DATASET. The evidence for stage two is the\n")
    f.write("eight-for-eight Figure 12 match and the measured rate in measure.log, not\n")
    f.write("anything below. Read the loadings as a description of the benchmark, not\n")
    f.write("as a property of the automaton.\n\n")
    f.write("scree (explained variance ratio): " + " ".join("%.3f" % v for v in evr) + "\n")
    f.write("cumulative:                       " + " ".join("%.3f" % v for v in np.cumsum(evr)) + "\n\n")
    f.write("%-10s %9s %9s %9s\n" % ("loading", "PC1", "PC2", "PC3"))
    for j, k in enumerate(names):
        f.write("%-10s %9.3f %9.3f %9.3f\n" % (k, Vt[0, j], Vt[1, j], Vt[2, j]))
    f.write("\noutcome read against the components:\n")
    for c in range(3):
        r = np.corrcoef(scores[:, c], y)[0, 1] if scores[:, c].std() > 0 else 0.0
        f.write("  corr(log throughput, PC%d) = %+.3f\n" % (c + 1, r))
    f.write("\nmutual information with the outcome, decile-binned (bits):\n")
    for j, k in enumerate(names):
        f.write("  %-10s %.4f\n" % (k, mi(X[:, j], np.digitize(y, np.quantile(y, [0.2, 0.4, 0.6, 0.8])))))
    f.write("\nSobol first and total order on log throughput:\n")
    f.write("%-10s %10s %10s\n" % ("factor", "S1", "T"))
    for nm, s1, tt in sobol(X, y, names):
        f.write("%-10s %10.3f %10.3f\n" % (nm, s1, tt))
    f.close()
    print()
    print(open("pca_output.txt").read())

if __name__ == "__main__":
    main()
