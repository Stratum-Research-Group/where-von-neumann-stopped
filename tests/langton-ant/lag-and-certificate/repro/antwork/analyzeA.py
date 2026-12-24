import json, glob, os, random, math, statistics as st

W = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "lag_cert_repro/antwork")
V2 = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "lag_cert_repro/antv2/v2/out")

def load(p):
    out = []
    for l in open(p):
        l = l.strip()
        if l:
            try:
                out.append(json.loads(l))
            except Exception:
                pass
    return out

def med(x):
    return st.median(x)

def q(x, p):
    xs = sorted(x)
    if not xs:
        return float('nan')
    i = (len(xs) - 1) * p
    lo = int(math.floor(i)); hi = int(math.ceil(i))
    if lo == hi:
        return xs[lo]
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)

def boot_median(x, B=4000, rng=None):
    rng = rng or random.Random(12345)
    n = len(x)
    ms = []
    for _ in range(B):
        s = [x[rng.randrange(n)] for _ in range(n)]
        ms.append(st.median(s))
    ms.sort()
    return ms[int(0.025 * B)], ms[int(0.975 * B) - 1]

def boot_ratio(x, y, B=4000, rng=None):
    """ratio of medians median(x)/median(y), independent samples"""
    rng = rng or random.Random(999)
    nx, ny = len(x), len(y)
    r = []
    for _ in range(B):
        sx = [x[rng.randrange(nx)] for _ in range(nx)]
        sy = [y[rng.randrange(ny)] for _ in range(ny)]
        m = st.median(sy)
        if m > 0:
            r.append(st.median(sx) / m)
    r.sort()
    return r[int(0.025 * len(r))], r[int(0.975 * len(r)) - 1]

def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - s) / d, (c + s) / d)

def cp_upper_zero(n, alpha=0.05):
    if n <= 0:
        return 1.0
    return 1 - (alpha / 2) ** (1.0 / n)

def ks2(a, b):
    a = sorted(a); b = sorted(b)
    n, m = len(a), len(b)
    i = j = 0; d = 0.0
    while i < n and j < m:
        if a[i] <= b[j]:
            i += 1
        else:
            j += 1
        d = max(d, abs(i / n - j / m))
    return d

def ks_crit(n, m, alpha=0.05):
    return 1.36 * math.sqrt((n + m) / (n * m))

def pct(x, y):
    return 100.0 * x / y if y else float('nan')

# ---------------------------------------------------------------- study A: lag
def lags(rows):
    return [r['onset'] - r['first_exit'] for r in rows if r['onset'] >= 0 and r['first_exit'] >= 0]

SIZES = [(128, V2 + '/V2S_k128.jsonl'), (256, V2 + '/V2S_k256.jsonl'),
         (384, V2 + '/V2S_k384.jsonl'), (512, V2 + '/V2S_k512.jsonl'),
         (768, V2 + '/V2S_k768.jsonl'), (1024, V2 + '/V2S_k1024.jsonl'),
         (2048, V2 + '/V2S_k2048.jsonl'), (4096, V2 + '/V2S_k4096.jsonl'),
         (4096, W + '/out/L4096.jsonl'), (8192, W + '/out/L8192.jsonl'),
         (16384, W + '/out/L16384.jsonl')]

report = []
def say(s=''):
    report.append(s)
    print(s)

say('=' * 78)
say('STUDY A: the lag, onset minus first exit')
say('=' * 78)

per_k = {}
for k, p in SIZES:
    if not os.path.exists(p):
        continue
    rows = load(p)
    n = len(rows)
    cens = sum(1 for r in rows if r['onset'] < 0)
    oob = sum(1 for r in rows if r.get('oob'))
    L = lags(rows)
    on = [r['onset'] for r in rows if r['onset'] >= 0]
    fe = [r['first_exit'] for r in rows if r['onset'] >= 0]
    lo, hi = boot_median(L)
    say('k=%-6d file=%-28s n=%3d cens=%d oob=%d  median onset=%12.0f  median fe=%12.0f  '
        'median lag=%9.0f [%9.0f,%9.0f]  diffmed=%10.0f'
        % (k, os.path.basename(p), n, cens, oob, med(on), med(fe), med(L), lo, hi, med(on) - med(fe)))
    per_k.setdefault(k, []).extend(L)

say()
say('lag deciles by k (pooled across files at the same k)')
say('%6s %8s %9s %9s %9s %9s %9s %9s %9s %9s' % ('k', 'n', 'q10', 'q20', 'q30', 'q40', 'q50', 'q60', 'q80', 'q90'))
for k in sorted(per_k):
    L = per_k[k]
    say('%6d %8d %9.0f %9.0f %9.0f %9.0f %9.0f %9.0f %9.0f %9.0f'
        % (k, len(L), q(L, .1), q(L, .2), q(L, .3), q(L, .4), q(L, .5), q(L, .6), q(L, .8), q(L, .9)))

say()
say('fraction of runs whose lag is under a fixed threshold (better determined than the median)')
say('%6s %6s %10s %18s %10s %18s %10s %18s' % ('k', 'n', 'P(lag<=10k)', '95% CI', 'P(lag<=50k)', '95% CI', 'P(lag<=100k)', '95% CI'))
for k in sorted(per_k):
    L = per_k[k]; n = len(L)
    row = '%6d %6d' % (k, n)
    for th in (10000, 50000, 100000):
        c = sum(1 for v in L if v <= th)
        lo, hi = wilson(c, n)
        row += ' %10.3f %18s' % (c / n, '%.3f-%.3f' % (lo, hi))
    say(row)

say()
say('growth test: ratio of median lag, independent bootstrap')
for a, b in [(4096, 8192), (8192, 16384), (2048, 16384)]:
    if a in per_k and b in per_k:
        lo, hi = boot_ratio(per_k[b], per_k[a])
        say('  median lag k=%d / k=%d = %.2f  [%.2f, %.2f]' % (b, a, med(per_k[b]) / med(per_k[a]), lo, hi))

say()
say('distribution shift test (two sample KS)')
for a, b in [(4096, 8192), (8192, 16384)]:
    if a in per_k and b in per_k:
        d = ks2(per_k[a], per_k[b]); c = ks_crit(len(per_k[a]), len(per_k[b]))
        say('  KS k=%d vs k=%d: D=%.4f  critical(5%%)=%.4f  %s' % (a, b, d, c, 'DIFFERENT' if d > c else 'not distinguishable'))

say()
say('onset medians and the additive form')
for k in sorted(per_k):
    L = per_k[k]
    say('  k=%-6d n=%-4d median lag=%-10.0f mean lag=%-12.0f' % (k, len(L), med(L), st.mean(L)))

with open(W + '/report_A.txt', 'w') as f:
    f.write('\n'.join(report) + '\n')
