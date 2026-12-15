#!/usr/bin/env python3
"""onset_k6_sample.py -- the k = 6 two-colour onset sample, standalone.

One file, Python 3 standard library only, no imports beyond os/sys/time. It draws
random 6 by 6 colourings at density 50 per cent, runs Langton's ant with the
classic rule (right on white, left on black, flip, step), and records the onset
step for each draw under the certificate used everywhere in this work: the onset
is the last step at which the turn trace differs from the trace 104 steps
earlier, and a run is certified once the trace has repeated for 20 full periods
and the ant is at least 20 cells beyond the box of every cell it touched before
the onset, in both coordinates of its direction of travel.

Resumable by construction. The 100,000,000-draw target is cut into 500 chunks of
200,000 draws; chunk c is written to cNNN_onsets.txt only when it is finished, so
a killed run costs one chunk and never the whole sample.

    python3 onset_k6_sample.py status
    python3 onset_k6_sample.py run            # one pending chunk
    python3 onset_k6_sample.py run 3          # three pending chunks
    python3 onset_k6_sample.py run 1 --dir ~/k6

Draws and chunk numbering are bit-identical to the reference run on the machine
that produced the banked chunks, so a chunk file made here and one made there are
interchangeable: chunk c always covers draws [200000*c, 200000*(c+1)) and every
draw's colouring is fixed by the seeding below, not by the order of execution.

Seeding, exactly: draw j inside chunk c has salt
    s = mix64(SEED + c + 0x9E3779B97F4A7C15 * (j + 1))
and the cell (x, y) of that draw is black iff
    mix64(((uint32)x << 32 | (uint32)y) ^ s) % 100 < 50
where mix64 is the splitmix64 finaliser with its increment. A cell the ant never
touches is never materialised, so the board costs only the cells it walks.

Cost, measured on this file: 4.65 milliseconds a draw, so a 200,000-draw chunk is
about 15 minutes and the 500 chunks of the full target are about 130 hours of one
core. That is the price of standard library only. The reference machine used the
same algorithm in C at about 50 seconds a chunk, 18 times faster.

The chunk files this writes have the same format as the reference run's, field for
field, so the two can be compared byte for byte and merged.
"""
import os
import sys
import time

SEED = 20261214
W = H = 6
DENSITY_PCT = 50
CHUNK = 200000
CHUNKS = 500                     # 100,000,000 draws
CAP = 5000000
PERIOD = 104
NPERIODS = 20
MARGIN = 20
CERTLEN = (NPERIODS + 1) * PERIOD
MASK64 = (1 << 64) - 1


def mix64(z):
    z = (z + 0x9E3779B97F4A7C15) & MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return z ^ (z >> 31)


def draw_salt(chunk, j):
    return mix64((SEED + chunk + 0x9E3779B97F4A7C15 * (j + 1)) & MASK64)


def board(W_, H_, salt):
    """The black cells of one draw, as a set. Iteration order is row-major over the
    box -W//2 <= x < -W//2+W, -H//2 <= y < -H//2+H, which is the order the
    reference used; the resulting set does not depend on it."""
    xmin, ymin = -(W_ // 2), -(H_ // 2)
    cells = set()
    for j in range(H_):
        y = ymin + j
        for i in range(W_):
            x = xmin + i
            key = (((x & 0xFFFFFFFF) << 32) | (y & 0xFFFFFFFF)) & MASK64
            if mix64(key ^ salt) % 100 < DENSITY_PCT:
                cells.add((x, y))
    return cells


def onset(cells):
    """Run one configuration. Returns (status, onset, steps); status 0 certified,
    1 step cap reached, 3 periodic but not travelling."""
    grid = {}
    for c in cells:
        grid[c] = 1
    dx = (0, 1, 0, -1)
    dy = (1, 0, -1, 0)
    x = y = 0
    d = 0
    bx0 = bx1 = by0 = by1 = 0
    # rings of the box and the position, PERIOD back
    ring = (PERIOD + 1)
    rb0 = [0] * ring
    rb1 = [0] * ring
    rc0 = [0] * ring
    rc1 = [0] * ring
    px = [0] * ring
    py = [0] * ring
    turns = [0] * ring
    n = 0
    L = 0
    sb0 = sb1 = sc0 = sc1 = 0
    dispx = dispy = 0
    while n < CAP:
        n += 1
        c = grid.get((x, y), 0)
        if c:
            d = (d + 3) & 3
            t = 0
        else:
            d = (d + 1) & 3
            t = 1
        grid[(x, y)] = 0 if c else 1
        if x < bx0: bx0 = x
        elif x > bx1: bx1 = x
        if y < by0: by0 = y
        elif y > by1: by1 = y
        x += dx[d]
        y += dy[d]
        r = n % ring
        if n > PERIOD:
            p = (n - PERIOD) % ring
            if turns[p] != t:
                L = n - PERIOD
                sb0, sb1, sc0, sc1 = rb0[p], rb1[p], rc0[p], rc1[p]
        turns[r] = t
        rb0[r], rb1[r], rc0[r], rc1[r] = bx0, bx1, by0, by1
        px[r], py[r] = x, y
        if n >= L + CERTLEN:
            p = (n - PERIOD) % ring
            dispx = x - px[p]
            dispy = y - py[p]
            if dispx and dispy:
                okx = (x >= sb1 + MARGIN) if dispx > 0 else (x <= sb0 - MARGIN)
                oky = (y >= sc1 + MARGIN) if dispy > 0 else (y <= sc0 - MARGIN)
                if okx and oky:
                    return 0, L, n, dispx, dispy
    # status 3 only when the run reached the certification length and a displacement
    # component is zero; otherwise a cap hit. This matches onset_s.c exactly.
    status = 3 if (n >= L + CERTLEN and (dispx == 0 or dispy == 0)) else 1
    return status, L, n, dispx, dispy


def chunk_path(d, i):
    return os.path.join(d, "c%03d_onsets.txt" % i)


def run_chunk(d, i, draws):
    os.makedirs(d, exist_ok=True)
    path = chunk_path(d, i)
    tmp = path + ".part"
    cert = capped = nt = 0
    t0 = time.time()
    with open(tmp, "w") as f:
        for j in range(draws):
            st, s, steps, dispx, dispy = onset(board(W, H, draw_salt(i, j)))
            f.write("sample %d onset %d status %d steps %d disp %d,%d\n"
                    % (j, s, st, steps, dispx, dispy))
            if st == 0: cert += 1
            elif st == 1: capped += 1
            else: nt += 1
    os.replace(tmp, path)
    print("%s chunk %d done: %d draws, certified %d, cap %d, nontravelling %d, %.1f s"
          % (os.path.basename(d) or d, i, draws, cert, capped, nt, time.time() - t0))


def summarise(d, draws):
    ons = []
    capped = nt = 0
    for i in range(CHUNKS):
        p = chunk_path(d, i)
        if not os.path.exists(p):
            continue
        for line in open(p):
            t = line.split()
            st = int(t[5])
            if st == 0: ons.append(int(t[3]))
            elif st == 1: capped += 1
            else: nt += 1
    if not ons:
        return None
    ons.sort()
    n = len(ons)
    def q(p):
        return ons[min(int(p * n), n - 1)]
    above = sum(1 for v in ons if v > 233232)
    return dict(n=n, capped=capped, nt=nt, median=q(.5), q25=q(.25), q75=q(.75),
                q90=q(.9), q99=q(.99), largest=ons[-1], above=above)


def status(d, draws):
    done = sum(1 for i in range(CHUNKS) if os.path.exists(chunk_path(d, i)))
    s = summarise(d, draws)
    print("chunks landed %d of %d   draws %s of %d   directory %s"
          % (done, CHUNKS, "{:,}".format(done * draws), CHUNKS * draws, d))
    if s:
        print("draws %s  certified %s  censored %s  nontravelling %s"
              % ("{:,}".format(s['n']), "{:,}".format(s['n']), "{:,}".format(s['capped']), "{:,}".format(s['nt'])))
        print("median %d  q25 %d  q75 %d  q90 %d  q99 %d" % (s['median'], s['q25'], s['q75'], s['q90'], s['q99']))
        print("largest draw %s (a draw, not a maximum)   draws above 233,232: %d"
              % ("{:,}".format(s['largest']), s['above']))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    d = os.path.join(os.path.expanduser("~"), "k6")
    if "--dir" in args:
        k = args.index("--dir")
        d = args[k + 1]
        del args[k:k + 2]
    draws = CHUNK
    if "--draws" in args:
        k = args.index("--draws")
        draws = int(args[k + 1])
        del args[k:k + 2]
    cmd = args[0] if args else "status"
    if cmd == "status":
        status(d, draws)
    elif cmd == "run":
        want = int(args[1]) if len(args) > 1 else 1
        ran = 0
        for i in range(CHUNKS):
            if os.path.exists(chunk_path(d, i)):
                continue
            run_chunk(d, i, draws)
            ran += 1
            if ran >= want:
                break
        status(d, draws)
    else:
        print(__doc__)
