import os
import json, math, statistics as st, random

W = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "lag_cert_repro/antwork")
def load(p):
    return [json.loads(l) for l in open(p) if l.strip()]

def boot_median(x, B=4000, seed=7):
    rng = random.Random(seed); n = len(x); ms = []
    for _ in range(B):
        s = [x[rng.randrange(n)] for _ in range(n)]
        ms.append(st.median(s))
    ms.sort()
    return ms[int(0.025*B)], ms[int(0.975*B)-1]

print('--- rule negatives that are genuine periodic translations ---')
c1 = load(W + '/out/C1.jsonl')
for rule in ('RRLL', 'RLLR'):
    rows = [r for r in c1 if r['rule'] == rule]
    on = [r['onset'] for r in rows]
    print(rule, 'n=%d onset min=%d median=%d max=%d cert=%s' % (len(rows), min(on), st.median(on), max(on), set(r['cert'] for r in rows)))

print()
print('--- onset medians with bootstrap intervals ---')
for f, k in (('L4096.jsonl', 4096), ('L8192.jsonl', 8192), ('L16384.jsonl', 16384)):
    rows = load(W + '/out/' + f)
    on = [r['onset'] for r in rows if r['onset'] >= 0]
    lo, hi = boot_median(on)
    print('k=%-6d n=%3d median onset=%12.0f  [%12.0f, %12.0f]  onset/blackcells=%.3f'
          % (k, len(on), st.median(on), lo, hi, st.median(on)/((2*k+1)**2/2)))

print()
print('--- additive form, fitted on v2 medians, extrapolated ---')
a5, L5 = 0.7011, 507432.0
a3, L3 = 0.6770, 844333.0
med = {128:63284, 256:179036, 384:274300, 512:422396, 768:708968, 1024:1227304, 2048:4092764, 4096:12121512}
med_new = {4096: st.median([r['onset'] for r in load(W+'/out/L4096.jsonl')]),
           8192: st.median([r['onset'] for r in load(W+'/out/L8192.jsonl')]),
           16384: st.median([r['onset'] for r in load(W+'/out/L16384.jsonl')])}
for k in (8192, 16384):
    p5 = a5*k*k + L5; p3 = a3*k*k + L3; m = med_new[k]
    print('k=%-6d measured=%12.0f  five-point fit=%12.0f ratio=%.3f   three-point fit=%12.0f ratio=%.3f'
          % (k, m, p5, m/p5, p3, m/p3))
print('k=4096 new sample %d vs v2 sample %d' % (med_new[4096], med[4096]))

print()
print('--- exact bounds on a zero count ---')
for n in (240, 270, 500, 750):
    print('0/%d -> 95%% upper bound %.4f' % (n, 1-(0.05/2)**(1.0/n)))

print()
print('--- how many runs would narrow the median-lag ratio ---')
# observed log half width from the 8192/4096 bootstrap
rng = random.Random(3)
A = [r['onset']-r['first_exit'] for r in load(W+'/out/L4096.jsonl')]
B = [r['onset']-r['first_exit'] for r in load(W+'/out/L8192.jsonl')]
rs = []
for _ in range(2000):
    sa = [A[rng.randrange(len(A))] for _ in range(len(A))]
    sb = [B[rng.randrange(len(B))] for _ in range(len(B))]
    rs.append(st.median(sb)/st.median(sa))
rs.sort()
lo, hi = rs[50], rs[1949]
hw = (math.log(hi)-math.log(lo))/2
print('median lag ratio 8192/4096 = %.2f [%.2f, %.2f], log half width %.3f at n=%d/%d'
      % (st.median(B)/st.median(A), lo, hi, hw, len(A), len(B)))
for target in (0.20, 0.15):
    scale = (hw/target)**2
    print('  for a log half width of %.2f: about %.0fx the runs, i.e. n~%d at k=4096 and n~%d at k=8192'
          % (target, scale, int(len(A)*scale), int(len(B)*scale)))
