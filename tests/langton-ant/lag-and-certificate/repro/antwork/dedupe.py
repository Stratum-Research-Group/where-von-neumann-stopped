import json, os, glob, collections

W = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "lag_cert_repro/antwork")
# dedupe done.jsonl by index
seen = set(); rows = []
for l in open(W + "/done.jsonl"):
    try:
        d = json.loads(l)
    except Exception:
        continue
    if d["i"] in seen:
        continue
    seen.add(d["i"]); rows.append(d)
with open(W + "/done.jsonl", "w") as f:
    for d in rows:
        f.write(json.dumps(d) + "\n")
print("done entries", len(rows))

# dedupe each output file by (seed, rule, certat, k, torus)
for p in sorted(glob.glob(W + "/out/*.jsonl")):
    seen = set(); keep = []
    for l in open(p):
        l = l.strip()
        if not l:
            continue
        try:
            r = json.loads(l)
        except Exception:
            continue
        key = (r.get("seed"), r.get("rule"), r.get("certat"), r.get("k"), r.get("torus"), r.get("shape"))
        if key in seen:
            continue
        seen.add(key); keep.append(l)
    with open(p, "w") as f:
        f.write("\n".join(keep) + ("\n" if keep else ""))
    print(os.path.basename(p), len(keep))
