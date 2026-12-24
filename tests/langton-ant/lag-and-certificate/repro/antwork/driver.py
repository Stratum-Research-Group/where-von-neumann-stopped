import json, os, subprocess, sys, time

W = os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "lag_cert_repro/antwork")
BIN = W + "/antx"
budget = float(sys.argv[1]) if len(sys.argv) > 1 else 100.0
tag_filter = sys.argv[2] if len(sys.argv) > 2 else None

jobs = [json.loads(l) for l in open(W + "/jobs.jsonl")]
done_path = W + "/done.jsonl"
done = set()
if os.path.exists(done_path):
    for l in open(done_path):
        try:
            done.add(json.loads(l)["i"])
        except Exception:
            pass

t0 = time.time()
nrun = 0
failed = []
for i, j in enumerate(jobs):
    if i in done:
        continue
    if tag_filter and not j["tag"].startswith(tag_filter):
        continue
    if time.time() - t0 > budget:
        break
    cmd = [BIN] + j["args"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        out = r.stdout.strip()
        if r.returncode != 0 or not out:
            failed.append((i, j["tag"], r.returncode, r.stderr.strip()[:200]))
            out = ""
    except subprocess.TimeoutExpired:
        failed.append((i, j["tag"], "timeout", ""))
        out = ""
    if out:
        with open(os.path.join(W, "out", j["out"]), "a") as f:
            f.write(out + "\n")
    with open(done_path, "a") as f:
        f.write(json.dumps({"i": i, "tag": j["tag"], "ok": bool(out)}) + "\n")
    done.add(i)
    nrun += 1

remaining = sum(1 for i in range(len(jobs)) if i not in done)
print("ran %d in %.1fs, remaining %d of %d, failed %d" % (nrun, time.time()-t0, remaining, len(jobs), len(failed)))
for f in failed[:5]:
    print("FAIL", f)
