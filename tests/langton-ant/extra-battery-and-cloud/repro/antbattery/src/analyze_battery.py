"""Analysis for the extra test battery. Standard library only.
Reads out/T*.jsonl, writes out/results.json, prints every number the txt quotes."""
import json, math, os, random, statistics as st

OUT = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", "..")), "extrabattery_repro/antbattery/out")


def load(f):
    return [json.loads(l) for l in open(os.path.join(OUT, f))]


def med(v):
    return st.median(v)


def q(v, p):
    v = sorted(v)
    if len(v) == 1:
        return v[0]
    k = (len(v) - 1) * p
    f = math.floor(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def boot_median(v, B=4000, seed=1):
    rng = random.Random(seed)
    n = len(v)
    ms = []
    for _ in range(B):
        ms.append(st.median([v[rng.randrange(n)] for _ in range(n)]))
    ms.sort()
    return ms[int(0.025 * B)], ms[int(0.975 * B)]


def ols(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    ss = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    sst = sum((y - my) ** 2 for y in ys)
    se = math.sqrt(ss / (n - 2) / sxx) if n > 2 else float('nan')
    return b, a, se, 1 - ss / sst if sst > 0 else float('nan')


def spearman(a, b):
    def rank(v):
        idx = sorted(range(len(v)), key=lambda i: v[i])
        r = [0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[idx[j + 1]] == v[idx[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[idx[k]] = avg
            i = j + 1
        return r
    ra, rb = rank(a), rank(b)
    n = len(a)
    ma = sum(ra) / n
    mb = sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den if den else 0.0


def hill(v, frac=0.10):
    v = sorted([x for x in v if x > 0])
    k = max(5, int(len(v) * frac))
    tail = v[-k:]
    xm = tail[0]
    if xm <= 0:
        return float('nan')
    return 1.0 / sum(math.log(x / xm) for x in tail) * k


def ks(a, b):
    a = sorted(a)
    b = sorted(b)
    i = j = 0
    d = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            i += 1
        else:
            j += 1
        d = max(d, abs(i / len(a) - j / len(b)))
    return d


R = {}

# ---------- T1 ----------
rows = load('T1.jsonl')
fam = {}
for r in rows:
    key = 'random walk' if r['rule'] == 'rand' else (
        'spiral' if r['rule'] == 'spiral' else (
            'Langton blank' if r['shape'] == 'blank' else 'Langton cloud k=32'))
    d = fam.setdefault(key, {'runs': 0, 'records': 0, 'maxinc': 0})
    d['runs'] += 1
    d['records'] += r['nrec']
    d['maxinc'] = max(d['maxinc'], r['maxinc'])
R['T1'] = fam

# ---------- T2 cage exponent ----------
recs = []
for f in ['T2_k512.jsonl', 'T2_k1024.jsonl']:
    for r in load(f):
        if r['onset'] >= 0:
            recs.append((r['k'], r['rec']))


def slope_pts(pts):
    if len(pts) < 5:
        return None
    b, a, se, r2 = ols([math.log(p[0]) for p in pts], [math.log(p[1]) for p in pts])
    return b, se, r2, len(pts)


pooled = [(r, t) for k, rec in recs for r, t in rec if r >= 2 and t > 0]
b, se, r2, n = slope_pts(pooled)
per = [slope_pts([(r, t) for r, t in rec if r >= 2 and t > 0])[0] for k, rec in recs]
wins = [(5, 20), (20, 60), (60, 150), (150, 400), (400, 1200)]
loc = []
for lo, hi in wins:
    pts = [(r, t) for k, rec in recs for r, t in rec if lo <= r < hi and t > 0]
    s = slope_pts(pts)
    loc.append({'window': [lo, hi], 'slope': round(s[0], 3) if s else None,
                'se': round(s[1], 3) if s else None, 'n': s[3] if s else 0})
R['T2'] = {'runs': len(recs), 'pooled_slope': round(b, 3), 'pooled_se': round(se, 3),
           'pooled_r2': round(r2, 3), 'points': n,
           'per_run_median': round(med(per), 2), 'per_run_min': round(min(per), 2),
           'per_run_max': round(max(per), 2), 'local': loc,
           'max_radius': max(r for k, rec in recs for r, t in rec)}

# ---------- T3 dwell ----------
bands = [(10, 30), (30, 60), (60, 120), (120, 250), (250, 530)]
dwell = {}
for k, rec in recs:
    for i in range(len(rec) - 1):
        r = rec[i][0]
        dw = rec[i + 1][1] - rec[i][1]
        for lo, hi in bands:
            if lo <= r < hi:
                dwell.setdefault((lo, hi), []).append(dw)
bands_out = []
for lo, hi in bands:
    v = dwell[(lo, hi)]
    bands_out.append({'band': [lo, hi], 'n': len(v), 'median': med(v),
                      'mean': round(sum(v) / len(v), 1), 'p90': q(v, 0.9),
                      'max': max(v), 'hill10': round(hill(v), 2)})
collapse = []
for i in range(len(bands) - 1):
    a = dwell[bands[i]]
    b2 = dwell[bands[i + 1]]
    ma, mb = med(a), med(b2)
    collapse.append({'bands': [list(bands[i]), list(bands[i + 1])],
                     'ks_raw': round(ks(a, b2), 3),
                     'ks_rescaled': round(ks([x / ma for x in a], [x / mb for x in b2]), 3)})
R['T3'] = {'bands': bands_out, 'collapse': collapse}

# ---------- T4 shapes ----------
t4 = {}
for f in sorted(os.listdir(OUT)):
    if f.startswith('T4_'):
        rows = [json.loads(l) for l in open(os.path.join(OUT, f))]
        ok = [r for r in rows if r['onset'] >= 0]
        name = f[3:-6]
        t4[name] = {'n': len(rows), 'censored': len(rows) - len(ok),
                    'onset_median': med([r['onset'] for r in ok]) if ok else None,
                    'dist_box_median': med([r['dist_box'] for r in ok]),
                    'dist_near_median': med([r['dist_near'] for r in ok]),
                    'dist_near_min': min(r['dist_near'] for r in ok),
                    'dist_near_max': max(r['dist_near'] for r in ok),
                    'inside_bbox': sum(1 for r in ok if r['dist_box'] == 0),
                    'on_material': sum(1 for r in ok if r['dist_near'] == 0)}
R['T4'] = t4

# ---------- T5 / T5b ----------
t5 = {}
for f in sorted(os.listdir(OUT)):
    if f.startswith('T5'):
        rows = [json.loads(l) for l in open(os.path.join(OUT, f))]
        ok = [r['onset'] for r in rows if r['onset'] >= 0]
        t5[f[:-6]] = {'n': len(rows), 'fired': len(ok), 'median_onset': med(ok) if ok else None}
R['T5'] = t5

# ---------- T6 predictor ----------
def feats(r):
    rec = r['rec']
    tr = {}
    for rr, t in rec:
        tr.setdefault(rr, t)
    f = []
    for rr in (5, 10, 15, 20, 25, 30):
        f.append(math.log(max(tr.get(rr, 1), 1)))
    dw = [rec[i + 1][1] - rec[i][1] for i in range(len(rec) - 1) if rec[i][0] <= 20]
    f.append(math.log(max(sum(dw) / max(len(dw), 1), 1)))
    f.append(math.log(max(r['first_exit'], 1)))
    return f


train_k = [8, 16, 32, 64]
test_k = [24, 48]
X = []
Y = []
for k in train_k:
    for r in load('T6_k%d.jsonl' % k):
        if r['onset'] >= 0:
            X.append(feats(r))
            Y.append(math.log(r['onset']))
Xt = []
Yt = []
for k in test_k:
    for r in load('T6_k%d.jsonl' % k):
        if r['onset'] >= 0:
            Xt.append(feats(r))
            Yt.append(math.log(r['onset']))


def fit(X, y):
    XX = [[1.0] + x for x in X]
    n = len(XX[0])
    A = [[sum(xx[i] * xx[j] for xx in XX) for j in range(n)] for i in range(n)]
    bb = [sum(xx[i] * yy for xx, yy in zip(XX, y)) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        bb[i], bb[p] = bb[p], bb[i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            for c in range(i, n):
                A[r][c] -= f * A[i][c]
            bb[r] -= f * bb[i]
    sol = [0] * n
    for i in range(n - 1, -1, -1):
        s = bb[i] - sum(A[i][j] * sol[j] for j in range(i + 1, n))
        sol[i] = s / A[i][i]
    return sol


w = fit(X, Y)
pred = [w[0] + sum(wi * xi for wi, xi in zip(w[1:], x)) for x in Xt]
pred_in = [w[0] + sum(wi * xi for wi, xi in zip(w[1:], x)) for x in X]
base = med(Y)
err = [abs(math.exp(p - y)) for p, y in zip(pred, Yt)]
err_in = [abs(math.exp(p - y)) for p, y in zip(pred_in, Y)]
R['T6'] = {'train_n': len(X), 'test_n': len(Xt),
           'heldout_spearman': round(spearman(pred, Yt), 3),
           'insample_spearman': round(spearman(pred_in, Y), 3),
           'heldout_median_mult_error': round(med(err), 2),
           'insample_median_mult_error': round(med(err_in), 2),
           'baseline_spearman': round(spearman([base] * len(Yt), Yt), 3)}

# ---------- T7 certificate + distance invariant ----------
t7 = {}
for k in (128, 256, 512, 1024, 2048):
    f = 'T7_k%d.jsonl' % k if k in (128, 256, 2048) else 'T2_k%d.jsonl' % k
    rows = [json.loads(l) for l in open(os.path.join(OUT, f))]
    ok = [r for r in rows if r['onset'] >= 0]
    certs = [r['cert'] for r in rows if r['cert'] >= 0]
    t7[k] = {'n': len(rows), 'cert20': sum(1 for r in rows if r['cert'] == 20),
             'cert_min': min(certs) if certs else None,
             'dist_max_median': med([r['radius_onset'] - k for r in ok]),
             'dist_pos_median': med([r['dist_box'] for r in ok])}
R['T7'] = t7

# ---------- T8 stripe / halfplane ----------
t8 = {}
for f in sorted(os.listdir(OUT)):
    if f.startswith('T8_'):
        rows = [json.loads(l) for l in open(os.path.join(OUT, f))]
        ok = [r for r in rows if r['onset'] >= 0]
        t8[f[3:-6]] = {'n': len(rows), 'censored': len(rows) - len(ok),
                       'onset_median': med([r['onset'] for r in ok]) if ok else None,
                       'dist_box_median': med([r['dist_box'] for r in ok]),
                       'dist_pos_x_median': med([abs(r['xon']) for r in ok]),
                       'cert20': sum(1 for r in rows if r['cert'] == 20)}
R['T8'] = t8

# ---------- T9 escape exponent ----------
t9 = {}
ks_ = []
fe = []
for k in (32, 64, 128, 256, 512, 1024):
    rows = load('T9_k%d.jsonl' % k)
    ok = [r for r in rows if r['onset'] >= 0]
    f_ = [r['first_exit'] for r in ok]
    t9[k] = {'n': len(rows), 'median_first_exit': med(f_), 'ratio_k2': round(med(f_) / k ** 2, 3),
             'median_onset': med([r['onset'] for r in ok])}
    ks_.append(math.log(k))
    fe.append(math.log(med(f_)))
b9, a9, se9, r29 = ols(ks_, fe)
allpts = [(math.log(r['k']), math.log(r['first_exit']))
          for k in (32, 64, 128, 256, 512, 1024) for r in load('T9_k%d.jsonl' % k)
          if r['onset'] >= 0]
bp, ap, sep, r2p = ols([p[0] for p in allpts], [p[1] for p in allpts])
R['T9'] = {'per_k': t9, 'slope_of_medians': round(b9, 3), 'se': round(se9, 3),
           'r2': round(r29, 3), 'pooled_slope': round(bp, 3), 'pooled_se': round(sep, 3),
           'pooled_r2': round(r2p, 3), 'n_pooled': len(allpts)}

# ---------- T10 lag and additive fit ----------
t10 = {}
for k, f in [(512, 'T2_k512.jsonl'), (1024, 'T2_k1024.jsonl'), (2048, 'T7_k2048.jsonl'),
             (4096, 'T10_k4096.jsonl'), (8192, 'T10_k8192.jsonl')]:
    rows = [json.loads(l) for l in open(os.path.join(OUT, f))]
    ok = [r for r in rows if r['onset'] >= 0]
    on = [r['onset'] for r in ok]
    fe2 = [r['first_exit'] for r in ok]
    lag = [o - f2 for o, f2 in zip(on, fe2)]
    lo, hi = boot_median(lag)
    t10[k] = {'n': len(rows), 'censored': len(rows) - len(ok), 'median_onset': med(on),
              'onset_ci': [int(v) for v in boot_median(on)],
              'median_first_exit': med(fe2), 'lag_median_of_diffs': med(lag),
              'lag_ci': [int(lo), int(hi)],
              'lag_diff_of_medians': med(on) - med(fe2),
              'onset_per_cell': round(med(on) / (2 * k + 1) ** 2, 4),
              'first_exit_per_k2': round(med(fe2) / k ** 2, 3)}
R['T10'] = t10
kk = [512, 1024, 2048]
aa, ll, se_a, _ = ols([k ** 2 for k in kk], [t10[k]['median_onset'] for k in kk])
R['T10_fit'] = {'a': round(aa, 4), 'L': round(ll, 0),
                'ratio_pred_over_measured': {k: round((aa * k * k + ll) / t10[k]['median_onset'], 3)
                                             for k in (512, 1024, 2048, 4096, 8192)}}

json.dump(R, open(os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", "..")), "extrabattery_repro/antbattery/out/results.json"), 'w'), indent=1)
print(json.dumps(R, indent=1))
