import json, os

jobs = []
def add(out, args, tag):
    jobs.append({"out": out, "args": args, "tag": tag})

BASE = "/downloads/antwork/out"
os.makedirs(BASE, exist_ok=True)

# ---------------- lag study ----------------
for s in range(20001, 20121):
    add("L4096.jsonl", ["--shape","cloud","--k","4096","--dens","0.5","--seed",str(s),
                        "--cap","400000000","--cert"], "lag4096")
for s in range(30001, 30161):
    add("L8192.jsonl", ["--shape","cloud","--k","8192","--dens","0.5","--seed",str(s),
                        "--cap","1200000000","--cert"], "lag8192")
for s in range(40001, 40051):
    add("L16384.jsonl", ["--shape","cloud","--k","16384","--dens","0.5","--seed",str(s),
                         "--cap","1500000000","--cert"], "lag16384")

# ---------------- C1: rule negatives, detector ----------------
RULES = ["RR","LL","RRR","RLLR","RRLL","RLR","spiral","rand"]
for r in RULES:
    for s in range(50001, 50011):
        add("C1.jsonl", ["--shape","blank","--rule",r,"--seed",str(s),
                         "--cap","200000","--cert"], "c1")

# ---------------- C2: rule negatives, forced certificate ----------------
for r in RULES:
    for s in range(50001, 50011):
        for T in (3000, 10000, 50000, 200000):
            add("C2.jsonl", ["--shape","blank","--rule",r,"--seed",str(s),
                             "--cap","200000","--certat",str(T)], "c2")

# ---------------- C3: corridor below clearance, detector ----------------
for m in (6, 8, 10, 12):
    S = str(64 + 2*m)
    for s in range(51001, 51051):
        add("C3.jsonl", ["--shape","toruscloud","--k","32","--torus",S,"--dens","0.5",
                         "--seed",str(s),"--cap","2000000","--cert"], "c3")

# ---------------- C4: corridor below clearance, forced certificate ----------------
for m in (8, 10, 12):
    S = str(64 + 2*m)
    for s in range(51001, 51021):
        for T in (500000, 1000000, 1500000, 2000000):
            add("C4.jsonl", ["--shape","toruscloud","--k","32","--torus",S,"--dens","0.5",
                             "--seed",str(s),"--cap","2000000","--certat",str(T)], "c4")

# ---------------- C5: stability of a passing certificate ----------------
for s in range(60001, 60201):
    add("C5.jsonl", ["--shape","cloud","--k","128","--dens","0.5","--seed",str(s),
                     "--cap","2000000","--extra","208000","--margin","9000","--cert"], "c5_2000p")
for s in range(61001, 61051):
    add("C5L.jsonl", ["--shape","cloud","--k","32","--dens","0.5","--seed",str(s),
                      "--cap","2000000","--extra","520000","--margin","17000","--cert"], "c5_5000p")

# ---------------- C6: positive control for the forced instrument ----------------
for s in range(62001, 62051):
    add("C6.jsonl", ["--shape","cloud","--k","32","--dens","0.5","--seed",str(s),
                     "--cap","200000","--certat","100000"], "c6")

# ---------------- C7: reproduce the known detector false positive ----------------
add("C7.jsonl", ["--shape","cloud","--k","4096","--dens","0.5","--seed","7058",
                 "--cap","400000000","--cert"], "c7")

with open("/downloads/antwork/jobs.jsonl", "w") as f:
    for j in jobs:
        f.write(json.dumps(j) + "\n")
print(len(jobs), "jobs")
from collections import Counter
print(Counter(j["tag"] for j in jobs))
