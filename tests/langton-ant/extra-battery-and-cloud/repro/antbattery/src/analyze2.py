"""Second pass: cage exponent against cloud size, T6 error metric, T10 with the larger samples."""
import json, math, os, random, statistics as st
OUT = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", "..")), "extrabattery_repro/antbattery/out")


def load(f):
    return [json.loads(l) for l in open(os.path.join(OUT, f))]


def ols(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs); sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx; a = my - b * mx
    ss = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys)); sst = sum((y - my) ** 2 for y in ys)
    se = math.sqrt(ss / (n - 2) / sxx) if n > 2 else float('nan')
    return b, a, se, 1 - ss / sst


def boot_median(v, B=4000, seed=7):
    rng = random.Random(seed); n = len(v); ms = []
    for _ in range(B):
        ms.append(st.median([v[rng.randrange(n)] for _ in range(n)]))
    ms.sort(); return ms[int(0.025 * B)], ms[int(0.975 * B)]


def spearman(a, b):
    def rank(v):
        idx = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[idx[j + 1]] == v[idx[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[idx[k]] = avg
            i = j + 1
        return r
    ra, rb = rank(a), rank(b); n = len(a); ma = sum(ra) / n; mb = sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else 0.0


print("=== cage exponent against cloud half-width k (T6 runs, 60 per size)")
print(" k   runs  maxR  pooled_slope  se     r2")
for k in (8, 16, 24, 32, 48, 64):
    rows = [r for r in load('T6_k%d.jsonl' % k) if r['onset'] >= 0]
    pts = [(rr, t) for r in rows for rr, t in r['rec'] if rr >= 2 and t > 0]
    b, a, se, r2 = ols([math.log(p[0]) for p in pts], [math.log(p[1]) for p in pts])
    maxR = max(rr for r in rows for rr, t in r['rec'])
    print("%3d  %4d  %4d  %12.3f  %5.3f  %.3f" % (k, len(rows), maxR, b, se, r2))
print("same, for the T2 runs: k=512 (30 runs), k=1024 (15 runs), radii to 1065 -> 1.965")

print()
print("=== T6 held-out prediction, symmetric multiplicative error")
train_k = [8, 16, 32, 64]; test_k = [24, 48]


def feats(r):
    rec = r['rec']; tr = {}
    for rr, t in rec:
        tr.setdefault(rr, t)
    f = [math.log(max(tr.get(rr, 1), 1)) for rr in (5, 10, 15, 20, 25, 30)]
    dw = [rec[i + 1][1] - rec[i][1] for i in range(len(rec) - 1) if rec[i][0] <= 20]
    f.append(math.log(max(sum(dw) / max(len(dw), 1), 1)))
    f.append(math.log(max(r['first_exit'], 1)))
    return f


X = [feats(r) for k in train_k for r in load('T6_k%d.jsonl' % k) if r['onset'] >= 0]
Y = [math.log(r['onset']) for k in train_k for r in load('T6_k%d.jsonl' % k) if r['onset'] >= 0]
Xt = [feats(r) for k in test_k for r in load('T6_k%d.jsonl' % k) if r['onset'] >= 0]
Yt = [math.log(r['onset']) for k in test_k for r in load('T6_k%d.jsonl' % k) if r['onset'] >= 0]
XX = [[1.0] + x for x in X]; n = len(XX[0])
A = [[sum(xx[i] * xx[j] for xx in XX) for j in range(n)] for i in range(n)]
bb = [sum(xx[i] * yy for xx, yy in zip(XX, Y)) for i in range(n)]
for i in range(n):
    p = max(range(i, n), key=lambda r: abs(A[r][i]))
    A[i], A[p] = A[p], A[i]; bb[i], bb[p] = bb[p], bb[i]
    for r in range(i + 1, n):
        f = A[r][i] / A[i][i]
        for c in range(i, n):
            A[r][c] -= f * A[i][c]
        bb[r] -= f * bb[i]
sol = [0] * n
for i in range(n - 1, -1, -1):
    sol[i] = (bb[i] - sum(A[i][j] * sol[j] for j in range(i + 1, n))) / A[i][i]
pred = [sol[0] + sum(w * x for w, x in zip(sol[1:], xx)) for xx in Xt]
perr = [max(math.exp(p - y), math.exp(y - p)) for p, y in zip(pred, Yt)]
base = st.median(Y)
berr = [max(math.exp(base - y), math.exp(y - base)) for y in Yt]
print("held-out n=%d  spearman=%.3f  median symmetric mult error=%.2f  (baseline %.2f)" % (
    len(Yt), spearman(pred, Yt), st.median(perr), st.median(berr)))
print("  fraction of held-out runs predicted within a factor 2: %.2f" % (sum(1 for e in perr if e <= 2) / len(perr)))
print("  fraction of held-out runs predicted within a factor 3: %.2f" % (sum(1 for e in perr if e <= 3) / len(perr)))

print()
print("=== T10 with the larger samples")
print("   k    n  cens   median_onset (95% CI)          median_first_exit  lag_med (95% CI)                onset/blackcells")
tab = {}
for k, f in [(1024, 'T2_k1024.jsonl'), (2048, 'T10_k2048.jsonl'), (4096, 'T10_k4096.jsonl'), (8192, 'T10_k8192.jsonl')]:
    rows = [r for r in load(f) if r['onset'] >= 0]
    on = [r['onset'] for r in rows]; fe = [r['first_exit'] for r in rows]
    lag = [o - x for o, x in zip(on, fe)]
    ci = boot_median(on); lci = boot_median(lag)
    tab[k] = dict(n=len(rows), onset=st.median(on), onset_ci=ci, fe=st.median(fe),
                  lag=st.median(lag), lag_ci=lci,
                  per_cell=st.median(on) / (0.5 * (2 * k + 1) ** 2))
    print("%5d %4d %5d  %10.0f [%9.0f,%9.0f]  %12.0f  %10.0f [%9.0f,%9.0f]  %.3f" % (
        k, len(rows), 0, st.median(on), ci[0], ci[1], st.median(fe), st.median(lag), lci[0], lci[1],
        tab[k]['per_cell']))
print()
print("two-parameter fit onset = a*k^2 + L on k=1024,2048,4096:")
ks = [1024, 2048, 4096]
a2, L2, se2, r22 = ols([k * k for k in ks], [tab[k]['onset'] for k in ks])
print("  a=%.4f  L=%.0f  r2=%.3f" % (a2, L2, r22))
for k in (1024, 2048, 4096, 8192):
    print("   k=%5d  predicted %12.0f  measured %12.0f  ratio %.3f" % (
        k, a2 * k * k + L2, tab[k]['onset'], (a2 * k * k + L2) / tab[k]['onset']))
print()
print("lag medians across sizes, and the ratio of consecutive sizes:")
prev = None
for k in sorted(tab):
    r = "" if prev is None else "  x%.2f" % (tab[k]['lag'] / prev)
    print("   k=%5d  lag_median %10.0f  ci [%9.0f,%9.0f]%s" % (k, tab[k]['lag'], tab[k]['lag_ci'][0], tab[k]['lag_ci'][1], r))
    prev = tab[k]['lag']
json.dump(tab, open(os.path.join(OUT, 't10_final.json'), 'w'), indent=1)
