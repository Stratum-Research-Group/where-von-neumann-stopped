import json, os

W = "/downloads/antwork"
jobs = [json.loads(l) for l in open(W + "/jobs.jsonl")]
start = len(jobs)
new = []
def add(out, args, tag):
    new.append({"out": out, "args": args, "tag": tag})

# C5a: same seeds as C5 but with the standard 200-period window, for the pass-at-200 vs pass-at-2000 comparison
for s in range(60001, 60201):
    add("C5a.jsonl", ["--shape","cloud","--k","128","--dens","0.5","--seed",str(s),
                      "--cap","2000000","--margin","9000","--cert"], "c5a_200p")
for s in range(61001, 61051):
    add("C5La.jsonl", ["--shape","cloud","--k","32","--dens","0.5","--seed",str(s),
                       "--cap","2000000","--margin","17000","--cert"], "c5la_200p")

# C6b: the same seeds as C6 with detection, so the forced check can be scored against the true onset
for s in range(62001, 62051):
    add("C6b.jsonl", ["--shape","cloud","--k","32","--dens","0.5","--seed",str(s),
                      "--cap","200000","--cert"], "c6b")

# C8/C9/C10: solid block, before its highway and across it
for s in range(63001, 63011):
    add("C8.jsonl", ["--shape","solid","--l","600","--seed",str(s),"--cap","5000","--cert"], "c8")
    add("C9.jsonl", ["--shape","solid","--l","600","--seed",str(s),"--cap","200000","--cert"], "c9")
    for T in (3000, 5000, 15000):
        add("C10.jsonl", ["--shape","solid","--l","600","--seed",str(s),"--cap","200000",
                          "--certat",str(T)], "c10")

# C11/C12: very small clouds, short window (negative) and long window (they do build a highway)
for k in (1, 2, 3):
    for s in range(64001, 64021):
        add("C11.jsonl", ["--shape","cloud","--k",str(k),"--dens","0.5","--seed",str(s),
                          "--cap","3000","--cert"], "c11")
    for s in range(64001, 64011):
        add("C12.jsonl", ["--shape","cloud","--k",str(k),"--dens","0.5","--seed",str(s),
                          "--cap","200000","--cert"], "c12")

with open(W + "/jobs.jsonl", "a") as f:
    for j in new:
        f.write(json.dumps(j) + "\n")
print("appended", len(new), "jobs, total", start + len(new))
