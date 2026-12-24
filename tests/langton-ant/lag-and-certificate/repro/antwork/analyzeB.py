import json, glob, os, math, random, statistics as st

W = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "lag_cert_repro/antwork")
V2 = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "lag_cert_repro/antv2/v2/out")

def load(p):
    out = []
    if not os.path.exists(p):
        return out
    for l in open(p):
        l = l.strip()
        if l:
            try:
                out.append(json.loads(l))
            except Exception:
                pass
    return out

def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - s) / d, (c + s) / d)

def cp_upper_zero(n, alpha=0.05):
    return 1.0 if n <= 0 else 1 - (alpha / 2) ** (1.0 / n)

def fmt_ci(c, n):
    lo, hi = wilson(c, n)
    return '%d/%d = %.4f  [%.4f, %.4f]' % (c, n, c / n if n else float('nan'), lo, hi)

report = []
def say(s=''):
    report.append(s)
    print(s)

say('=' * 78)
say('STUDY B: the 20-period read-pattern certificate against known negatives')
say('=' * 78)

# ---- 1. recount the v2 size study -------------------------------------------------
tot = 0; passed = 0; fails = []
for p in sorted(glob.glob(V2 + '/V2S_k*.jsonl')):
    for r in load(p):
        if r['onset'] < 0:
            continue
        tot += 1
        if r.get('cert') == 20:
            passed += 1
        else:
            fails.append((r['k'], r['seed'], r['cert'], r['certpat'], r['certdrift'], r['onset']))
say('v2 size study recounted from the run files: %d of %d runs pass cert=20' % (passed, tot))
for f in fails:
    say('  fail: k=%d seed=%d cert=%d certpat=%d certdrift=%d onset=%d' % f)

# ---- 2. rule negatives: detector --------------------------------------------------
c1 = load(W + '/out/C1.jsonl')
say()
say('C1 rule strings that cannot build a highway (shape blank, cap 200,000, --cert, detection on)')
byrule = {}
for r in c1:
    byrule.setdefault(r['rule'], []).append(r)
for rule in sorted(byrule):
    rows = byrule[rule]
    fired = sum(1 for r in rows if r['onset'] >= 0)
    say('  rule=%-6s n=%3d  detector fired: %s' % (rule, len(rows), fmt_ci(fired, len(rows))))

# ---- 3. rule negatives: forced certificate ---------------------------------------
c2 = load(W + '/out/C2.jsonl')
say()
say('C2 the same runs, certificate forced at fixed times (detector bypassed)')
byrule = {}
for r in c2:
    byrule.setdefault(r['rule'], []).append(r)
tot_ev = 0; tot_pass = 0
for rule in sorted(byrule):
    rows = byrule[rule]
    ev = [r for r in rows if r.get('forced') and r.get('cert', -1) >= 0]
    ps = sum(1 for r in ev if r['cert'] == 20)
    tot_ev += len(ev); tot_pass += ps
    say('  rule=%-6s evaluations=%3d  pass cert=20: %s' % (rule, len(ev), fmt_ci(ps, len(ev))))
say('  ALL rule negatives: %s' % fmt_ci(tot_pass, tot_ev))

# ---- 4. corridor below the clearance threshold ------------------------------------
c3 = load(W + '/out/C3.jsonl')
say()
say('C3 clouds in a corridor below the clearance threshold (k=32, torus 64+2m, cap 2,000,000)')
bym = {}
for r in c3:
    bym.setdefault(r['torus'], []).append(r)
c3_tot = 0; c3_fired = 0; c3_cert = 0
for S in sorted(bym):
    rows = bym[S]
    fired = [r for r in rows if r['onset'] >= 0]
    cert = sum(1 for r in fired if r.get('cert') == 20)
    c3_tot += len(rows); c3_fired += len(fired); c3_cert += cert
    say('  m=%-3d n=%3d  fired %s   cert=20 among fired: %d' % ((S - 64) // 2, len(rows), fmt_ci(len(fired), len(rows)), cert))
say('  ALL corridor negatives: %s' % fmt_ci(c3_fired, c3_tot))

c4 = load(W + '/out/C4.jsonl')
say()
say('C4 the same corridor runs, certificate forced at fixed times')
bym = {}
for r in c4:
    bym.setdefault(r['torus'], []).append(r)
c4_ev = 0; c4_pass = 0
for S in sorted(bym):
    ev = [r for r in bym[S] if r.get('forced') and r.get('cert', -1) >= 0]
    ps = sum(1 for r in ev if r['cert'] == 20)
    c4_ev += len(ev); c4_pass += ps
    say('  m=%-3d evaluations=%4d  pass cert=20: %s' % ((S - 64) // 2, len(ev), fmt_ci(ps, len(ev))))
say('  ALL corridor forced evaluations: %s' % fmt_ci(c4_pass, c4_ev))

# ---- 5. solid block ---------------------------------------------------------------
c8 = load(W + '/out/C8.jsonl'); c9 = load(W + '/out/C9.jsonl'); c10 = load(W + '/out/C10.jsonl')
say()
say('C8 solid block of side 600, cap 5,000 (before its highway exists), detection on')
f = sum(1 for r in c8 if r['onset'] >= 0)
say('  detector fired: %s' % fmt_ci(f, len(c8)))
say('C10 the same block, certificate forced at 3,000 / 5,000 / 15,000')
for T in (3000, 5000, 15000):
    ev = [r for r in c10 if r.get('certat') == T and r.get('cert', -1) >= 0]
    ps = sum(1 for r in ev if r['cert'] == 20)
    say('  T=%-6d evaluations=%3d  pass cert=20: %s' % (T, len(ev), fmt_ci(ps, len(ev))))
say('C9 solid block of side 600, cap 200,000 (road forms inside, then the block edge destroys it)')
f = [r for r in c9 if r['onset'] >= 0]
ps = sum(1 for r in f if r.get('cert') == 20)
say('  detector fired: %s ; cert=20 among fired: %s' % (fmt_ci(len(f), len(c9)), fmt_ci(ps, len(f))))

# ---- 6. very small clouds ---------------------------------------------------------
c11 = load(W + '/out/C11.jsonl'); c12 = load(W + '/out/C12.jsonl')
say()
say('C11 very small clouds (k=1,2,3), cap 3,000: negative only in that window')
byk = {}
for r in c11:
    byk.setdefault(r['k'], []).append(r)
for k in sorted(byk):
    f = sum(1 for r in byk[k] if r['onset'] >= 0)
    say('  k=%d n=%d  detector fired: %s' % (k, len(byk[k]), fmt_ci(f, len(byk[k]))))
say('C12 the same clouds at cap 200,000: they do build a highway, so they are not negatives')
byk = {}
for r in c12:
    byk.setdefault(r['k'], []).append(r)
for k in sorted(byk):
    rows = byk[k]
    f = [r for r in rows if r['onset'] >= 0]
    ps = sum(1 for r in f if r.get('cert') == 20)
    say('  k=%d n=%d  fired: %s  cert=20: %s  median onset %s'
        % (k, len(rows), fmt_ci(len(f), len(rows)), fmt_ci(ps, len(f)),
           ('%.0f' % st.median([r['onset'] for r in f])) if f else 'n/a'))

# ---- 7. positive control for the forced instrument --------------------------------
c6 = load(W + '/out/C6.jsonl'); c6b = load(W + '/out/C6b.jsonl')
onset = {r['seed']: r['onset'] for r in c6b}
say()
say('C6 instrument control: certificate forced at t=100,000 on open-plane clouds that do have a highway')
ok = 0; bad = 0; skipped = 0
for r in c6:
    on = onset.get(r['seed'], -1)
    if on < 0 or on > 100000 - 2288:
        skipped += 1
        continue
    if r.get('cert') == 20:
        ok += 1
    else:
        bad += 1
say('  forced check passes on a real road: %s  (skipped %d runs whose road was not yet 2,288 steps old)'
    % (fmt_ci(ok, ok + bad), skipped))

# ---- 8. the known detector false positive ----------------------------------------
c7 = load(W + '/out/C7.jsonl')
say()
say('C7 reproduction of the known detector false positive, k=4096 seed 7058')
for r in c7:
    say('  onset=%d cert=%d certpat=%d certdrift=%d' % (r['onset'], r['cert'], r['certpat'], r['certdrift']))

# ---- 9. certificate outcomes in the new large-k runs -----------------------------
say()
say('C13 the certificate in the new large-k runs (a detector false positive shows as cert<20)')
for f, name in (('L4096.jsonl', 'k=4096'), ('L8192.jsonl', 'k=8192'), ('L16384.jsonl', 'k=16384')):
    rows = [r for r in load(W + '/out/' + f) if r['onset'] >= 0]
    ps = sum(1 for r in rows if r.get('cert') == 20)
    fails = [(r['seed'], r['cert'], r['onset']) for r in rows if r.get('cert') != 20]
    say('  %s n=%d  cert=20: %s' % (name, len(rows), fmt_ci(ps, len(rows))))
    for x in fails:
        say('    fail: seed=%d cert=%d onset=%d' % x)

# ---- 10. stability of a passing certificate --------------------------------------
say()
say('C5 stability: does a 20-period pass at 200 periods still hold later')
for a, b, name in (('C5a.jsonl', 'C5.jsonl', 'k=128, 200 vs 2,000 periods'),
                   ('C5La.jsonl', 'C5L.jsonl', 'k=32, 200 vs 5,000 periods')):
    A = {r['seed']: r for r in load(W + '/out/' + a)}
    B = {r['seed']: r for r in load(W + '/out/' + b)}
    seeds = sorted(set(A) & set(B))
    both = [s for s in seeds if A[s].get('cert') == 20 and A[s].get('oob') == 0]
    later_ok = sum(1 for s in both if B[s].get('cert') == 20)
    broke = [(s, B[s].get('cert'), B[s].get('oob')) for s in both if B[s].get('cert') != 20]
    say('  %s: %d runs pass at 200 periods; %d still pass later (%s); %d broke'
        % (name, len(both), later_ok, fmt_ci(later_ok, len(both)), len(broke)))
    for x in broke[:10]:
        say('    seed=%d cert_later=%s oob=%s' % x)

with open(W + '/report_B.txt', 'w') as f:
    f.write('\n'.join(report) + '\n')
