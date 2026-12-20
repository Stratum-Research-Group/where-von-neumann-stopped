"""rules3.py -- collisions, refusal, and reproducibility, measured on bare lattices."""
import itertools, random
from antlib import DIRNAME
import rules as RL

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)

BOX = (-6, -6, 6, 6)


def collide_run(a1, h1, policy, order, a2=None, h2=None, rng=None, ticks=8):
    cells = {}
    ants = [RL.RoleAnt(0, a1, h1, max_steps=ticks, role=0), RL.RoleAnt(1, a2, h2, max_steps=ticks, role=1)]
    hit = []
    for t in range(ticks):
        occupied = set()
        for a in (ants if order == 'id' else (ants if rng.random() < 0.5 else ants[::-1])):
            if a.done:
                continue
            before = (a.x, a.y)
            a.step(cells, occupied, policy)
            if (a.x, a.y) in occupied:
                hit.append((t, (a.x, a.y)))
            occupied.add((a.x, a.y))
        if all(a.done for a in ants):
            break
    return dict(collisions=len(hit), refusals=sum(a.refusals for a in ants),
                steps=sum(a.steps for a in ants), cells=len(cells))


def find_collisions(n=200, seed=1):
    rng = random.Random(seed)
    found = []
    for _ in range(n):
        a1 = (rng.randint(BOX[0], BOX[2]), rng.randint(BOX[1], BOX[3]))
        a2 = ((rng.randint(BOX[0], BOX[2])), rng.randint(BOX[1], BOX[3]))
        h1, h2 = rng.randrange(4), rng.randrange(4)
        r = collide_run(a1, h1, policy='ignore', order='id', a2=a2, h2=h2)
        if r['collisions']:
            found.append((a1, h1, a2, h2, r['collisions']))
    return found


def test_collisions():
    say("=" * 78)
    say("COLLISIONS AND REFUSAL, measured on bare lattices")
    say("=" * 78)
    f = find_collisions(400)
    say(f"  random pairs of ants on a 13x13 lattice: {len(f)} of 400 pairs occupy the same")
    say(f"  cell in the same tick under the ignore policy, so collisions are common, not exotic")
    say("")
    say("  pair                       | policy | collisions | refusals | steps")
    for a1, h1, a2, h2, c in f[:5]:
        for policy in ('ignore', 'refuse', 'queue'):
            r = collide_run(a1, h1, policy=policy, order='id', a2=a2, h2=h2)
            say(f"  {str(a1):9s}{DIRNAME[h1]} vs {str(a2):9s}{DIRNAME[h2]} | {policy:6s} |"
                f" {r['collisions']:10d} | {r['refusals']:8d} | {r['steps']:5d}")
    say("")
    say("  refusal and queueing both remove the collision; they differ in what the second")
    say("  ant does (turn back versus wait), which changes where it ends up and its step count.")
    return f


def test_reproducible():
    say("")
    say("=" * 78)
    say("REPRODUCIBILITY ACROSS INTERLEAVINGS")
    say("=" * 78)
    f = find_collisions(60, seed=7)[:6]
    say("  policy | distinct outcomes over 20 interleavings (per pair, mean) | refusals")
    for policy in ('refuse', 'queue', 'ignore'):
        for order in ('id', 'random'):
            ds, ref = [], 0
            for a1, h1, a2, h2, c in f:
                outs = set()
                for seed in range(20):
                    rng = random.Random(seed)
                    r = collide_run(a1, h1, policy=policy, order=order, a2=a2, h2=h2, rng=rng)
                    outs.add((r['collisions'], r['refusals'], r['steps'], r['cells']))
                    ref += r['refusals']
                ds.append(len(outs))
            say(f"  {policy:6s} | {order:5s}  {sum(ds)/len(ds):5.1f} distinct outcomes"
                f"                                    | {ref}")
    say("")
    say("  A fixed total order by ant id makes every run reproducible: one outcome per pair.")
    say("  A random order leaves several, and refusal does not change that, because the order")
    say("  decides who is refused as well as who collides.")


if __name__ == '__main__':
    f = test_collisions()
    test_reproducible()
    open('rules3.log', 'w').write("\n".join(OUT) + "\n")
