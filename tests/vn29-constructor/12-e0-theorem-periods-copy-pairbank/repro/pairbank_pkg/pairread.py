"""pairread.py -- two carry ants at one register: does the pair recover the bit?

The static carry condition (addendum 1) says a register cell c holding v is carryable at
arrival heading h iff the cell the ant steps into after its turn is free. The turn is
fixed by v, so at a fixed h only one of the two values escapes. The question here: send
two ants, one per arrival heading, in a stated order, and see whether the pair's escape
pattern identifies v, and whether the ant that escapes carries v away.

An arrival heading h needs one more thing the earlier census did not state: the ant has
to come from somewhere, so the approach cell p = c - STEP[h] must be free. A heading
whose approach cell is inside a gate body is not an arrival heading at all.
"""
import itertools, json
from antlib import *
import multiant as X
import pairlib as L

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)

ROWS = []
BUDGET = 1200


def machines():
    out = []
    for k in (2, 3):
        ch, base = L.base_machine(k, (0,) * (k + 1))
        bodies, regs = L.bodies_regs(ch)
        out.append(dict(k=k, ch=ch, base=base, bodies=bodies, regs=regs, tg=L.targets(ch)))
    return out


def classify(M):
    """static classification of every usable ordered heading pair"""
    bodies, regs, tg = M['bodies'], M['regs'], M['tg']
    ems, usable = {}, {}
    for c, lab in tg:
        ems[c] = L.esc_map(c, bodies, regs)
        usable[c] = [h for h in (N, E, S, W) if L.launch(c, h, bodies, regs)]
    tot = dict(pairs=0, ident=0, one=0, both=0, none=0)
    clean = []
    for c, lab in tg:
        em = ems[c]
        for h1 in usable[c]:
            for h2 in usable[c]:
                l1, l2 = L.launch(c, h1, bodies, regs), L.launch(c, h2, bodies, regs)
                if l1 is None or l2 is None or l1[0] == l2[0]:
                    continue
                o0 = (em[h1][0], em[h2][1])
                o1 = (em[h1][1], em[h2][0])
                tot['pairs'] += 1
                tot['ident'] += o0 != o1
                for o in (o0, o1):
                    s = o[0] + o[1]
                    tot['one'] += s == 1
                    tot['both'] += s == 2
                    tot['none'] += s == 0
                if o0 != o1 and o0[0] + o0[1] == 1 and o1[0] + o1[1] == 1:
                    clean.append((c, DIRNAME[h1], DIRNAME[h2]))
    return ems, usable, tot, clean


def run_pairs(M):
    """both ants on the lattice, ant 1 at tick 0 and ant 2 at tick 1"""
    bodies, regs, tg, base = M['bodies'], M['regs'], M['tg'], M['base']
    ems, usable, _, _ = classify(M)
    out = []
    for c, lab in tg:
        em = ems[c]
        for h1 in usable[c]:
            for h2 in usable[c]:
                l1, l2 = L.launch(c, h1, bodies, regs), L.launch(c, h2, bodies, regs)
                if l1 is None or l2 is None or l1[0] == l2[0]:
                    continue
                for v in (0, 1):
                    cells = dict(base)
                    cells[c] = bool(v)
                    cells[l1[0]] = True
                    cells[l2[0]] = True
                    a1 = X.Ant('A', l1[0], l1[1], None, max_steps=BUDGET)
                    a2 = X.Ant('B', l2[0], l2[1], None, max_steps=BUDGET)
                    X.run_multi(cells, [a1, a2], order=lambda t: ([0] if t == 0 else [0, 1]))
                    r1, r2 = L.analyse(a1, c, bodies, regs), L.analyse(a2, c, bodies, regs)
                    sf1 = int(r1.get('first_step') is not None
                              and r1['first_step'] not in bodies and r1['first_step'] not in regs)
                    sf2 = int(r2.get('first_step') is not None
                              and r2['first_step'] not in bodies and r2['first_step'] not in regs)
                    back = [i for i, r in enumerate(a1.reads) if r[0] == c]
                    out.append(dict(k=M['k'], cell=c, labels=lab, h1=DIRNAME[h1],
                                    h2=DIRNAME[h2], v=v, read1=r1.get('read'),
                                    read2=r2.get('read'), out1=r1.get('heading_out'),
                                    out2=r2.get('heading_out'), stepfree1=sf1, stepfree2=sf2,
                                    model1=em[h1][v], model2=em[h2][1 - v],
                                    rev1=r1.get('revisits'), rev2=r2.get('revisits'),
                                    return_step=(back[1] if len(back) > 1 else None),
                                    complement=int(r2.get('read') == 1 - v),
                                    payloads=[x for x, f in ((r1.get('read'), sf1),
                                                             (r2.get('read'), sf2)) if f]))
    return out


def same_heading(M):
    """the exactly-one form needs the same heading twice, so the same approach cell"""
    bodies, regs, tg, base = M['bodies'], M['regs'], M['tg'], M['base']
    _, usable, _, _ = classify(M)
    n = arr = comp = one = 0
    first_wrong = []
    for c, lab in tg:
        for h in usable[c]:
            l = L.launch(c, h, bodies, regs)
            if l is None:
                continue
            for v in (0, 1):
                cells = dict(base)
                cells[c] = bool(v)
                cells[l[0]] = True
                a1 = X.Ant('A', l[0], l[1], None, max_steps=BUDGET)
                a2 = X.Ant('B', l[0], l[1], None, max_steps=BUDGET)
                X.run_multi(cells, [a1, a2], order=lambda t: ([0] if t == 0 else [0, 1]))
                r1, r2 = L.analyse(a1, c, bodies, regs), L.analyse(a2, c, bodies, regs)
                sf1 = int(r1.get('first_step') is not None
                          and r1['first_step'] not in bodies and r1['first_step'] not in regs)
                sf2 = int(r2.get('first_step') is not None
                          and r2['first_step'] not in bodies and r2['first_step'] not in regs)
                n += 1
                arr += bool(r2.get('arrived'))
                comp += int(r2.get('read') == 1 - v)
                one += int(sf1 + sf2 == 1)
                if not r2.get('arrived'):
                    first_wrong.append((c, DIRNAME[h], v, a2.reads[0][0] if a2.reads else None))
    return n, arr, comp, one, first_wrong


def main():
    say("=" * 78)
    say("TWO CARRY ANTS AT ONE REGISTER: THE PAIR READ")
    say("=" * 78)
    say("  Machines: the k=2 and k=3 NAND-fold machines, routed as in the main package,")
    say("  each run for one pass on the all-zero input row. The lattice the carriers work")
    say("  on is the post-pass state, so the register values are the ones a pass leaves.")
    MS = machines()
    for M in MS:
        say(f"    k={M['k']}: {len(M['ch'].gates)} gates, {len(M['base'])} lattice cells, "
            f"{len(M['bodies'])} body cells, {len(M['tg'])} distinct register cells")

    # ---------------------------------------------------------------- static
    say(""); say("-" * 78)
    say("1. THE STATIC MAP: WHICH HEADINGS ARE ARRIVAL HEADINGS AT ALL")
    say("-" * 78)
    say("  N E S W = the four cells around the register; 1 means free of gate body and of")
    say("  live registers. approach = the cell one step behind the arrival heading, which")
    say("  the ant has to have come from. escape0 / escape1 = the cell the ant steps into")
    say("  for each value, a dot when that cell is blocked.")
    say("")
    ems = {}
    for M in MS:
        say(f"  k={M['k']}")
        say("  register     N E S W   heading  approach  escape0  escape1")
        for c, lab in M['tg']:
            em = L.esc_map(c, M['bodies'], M['regs'])
            ems[(M['k'], c)] = em
            nb = {DIRNAME[h]: (c[0] + STEP[h][0], c[1] + STEP[h][1]) for h in (N, E, S, W)}
            f = ''.join('1' if (nb[DIRNAME[h]] not in M['bodies']
                                and nb[DIRNAME[h]] not in M['regs']) else '.'
                        for h in (N, E, S, W))
            for h in (N, E, S, W):
                dx, dy = STEP[h]
                p = (c[0] - dx, c[1] - dy)
                pok = p not in M['bodies'] and p not in M['regs']
                say(f"  {str(c):12s} {f}   {DIRNAME[h]}        {'free' if pok else 'body':8s}  "
                    f"{(DIRNAME[LEFT[h]] if em[h][0] else '.'):7s}  "
                    f"{(DIRNAME[RIGHT[h]] if em[h][1] else '.')}")
        say("")
    nf = sum(len([h for h in (N, E, S, W) if L.launch(c, h, M['bodies'], M['regs'])])
             for M in MS for c, _ in M['tg'])
    say(f"  (register, heading) pairs that are arrival headings at all: {nf} of "
        f"{4 * sum(len(M['tg']) for M in MS)} over both machines")

    # ------------------------------------------------------- pair classification
    say(""); say("-" * 78)
    say("2. WHAT THE PAIR CAN DO, FROM THE STATIC MAP")
    say("-" * 78)
    say("  For an ordered heading pair (h1, h2) the outcome for value v is")
    say("  (esc(h1,v), esc(h2,1-v)): the second ant reads the complement because the first")
    say("  ant's visit flipped the cell. A pair is usable only if both approach cells are")
    say("  free and distinct, because two ants cannot share an approach cell.")
    say("")
    say("  k   register     usable pairs  identifies  exactly-one  both-out  neither")
    T = dict(pairs=0, ident=0, one=0, both=0, none=0)
    CLEAN = []
    for M in MS:
        _, usable, tot, clean = classify(M)
        CLEAN += [(M['k'],) + t for t in clean]
        for k in T:
            T[k] += tot[k]
        for c, lab in M['tg']:
            em = ems[(M['k'], c)]
            n = dict(pairs=0, ident=0, one=0, both=0, none=0)
            for h1 in usable[c]:
                for h2 in usable[c]:
                    l1, l2 = L.launch(c, h1, M['bodies'], M['regs']), \
                             L.launch(c, h2, M['bodies'], M['regs'])
                    if l1 is None or l2 is None or l1[0] == l2[0]:
                        continue
                    o0 = (em[h1][0], em[h2][1])
                    o1 = (em[h1][1], em[h2][0])
                    n['pairs'] += 1
                    n['ident'] += o0 != o1
                    for o in (o0, o1):
                        s = o[0] + o[1]
                        n['one'] += s == 1
                        n['both'] += s == 2
                        n['none'] += s == 0
            say(f"  {M['k']}   {str(c):11s} {n['pairs']:8d}  {n['ident']:10d}  "
                f"{n['one']:11d}  {n['both']:8d}  {n['none']:7d}")
    say("")
    say(f"  total usable ordered heading pairs: {T['pairs']}")
    say(f"    identifies v:        {T['ident']} of {T['pairs']}")
    say(f"    exactly one escapes: {T['one']} of {2*T['pairs']} value-cases")
    say(f"    both escape:         {T['both']}")
    say(f"    neither escapes:     {T['none']}")
    say(f"  clean pair reads, meaning identify v and exactly one carrier for both values: "
        f"{len(CLEAN)}")

    # -------------------------------------------------------------- the theorem
    say(""); say("-" * 78)
    say("3. WHY THE EXACTLY-ONE FORM CANNOT BE BUILT")
    say("-" * 78)
    say("  At arrival heading h the escape depends on the bit alone, so only one bit escapes.")
    say("  Write em[h] = [esc for 0, esc for 1], read off the two cells perpendicular to h.")
    say("  For two headings h1 and h2 the pair outcome for value v is (em[h1][v], em[h2][1-v]).")
    say("")
    say("  The two maps are either equal or complementary:")
    say("    equal maps [a,b] and [a,b]   v=0 -> (a,b), v=1 -> (b,a)")
    say("                                 identifies iff a!=b, exactly one iff a+b=1, so the")
    say("                                 two conditions come as one package")
    say("    complementary maps           em[h2] = 1-em[h1], so the second ant escapes")
    say("                                 exactly when the first does: (x,x) or nothing")
    say("")
    say("  Two headings have the same perpendicular pair only when they are the same heading")
    say("  or opposite ones, and opposite headings give the pair in swapped order, which is")
    say("  equal only when the two cells are equal, and then a=b and nothing is identified.")
    say("  So equal maps with a!=b require h1 = h2: the exactly-one form needs the same")
    say("  arrival heading twice, and that needs the same approach cell twice. The first ant")
    say("  flips that cell, so the second ant turns the other way there and loses the")
    say("  heading. Section 6 runs it and counts it.")
    say("")
    say("  What is left is the complementary pair: both ants escape for one value, neither")
    say("  for the other. That identifies v, by how many carriers leave rather than by what")
    say("  they carry, and it delivers carriers only for the one value.")

    # -------------------------------------------------------------- the runs
    say(""); say("-" * 78)
    say("4. THE RUNS: TWO REAL ANTS, ONE TICK APART")
    say("-" * 78)
    say("  Both ants are placed on their approach cells with the heading and cell state that")
    say("  turn them in. Ant 1 steps at tick 0, ant 2 at tick 1, so ant 2 reads the cell one")
    say("  tick after ant 1 flipped it. That is the immediate-successor schedule the")
    say("  rendezvous enumeration found necessary, and it is the tightest there is.")
    say("")
    say("  k  cell        h1 h2 v | read1 read2 | out1 out2 | model | ok | rev1 rev2 | out")
    RUNS = []
    for M in MS:
        rs = run_pairs(M)
        RUNS += rs
        for r in rs:
            say(f"  {r['k']}  {str(r['cell']):11s} {r['h1']}  {r['h2']}  {r['v']} | "
                f"{r['read1']}     {r['read2']}     | "
                f"{DIRNAME[r['out1']] if r['out1'] is not None else '-'}    "
                f"{DIRNAME[r['out2']] if r['out2'] is not None else '-'}    | "
                f"({r['model1']},{r['model2']}) | "
                f"{'ok' if (r['stepfree1'], r['stepfree2']) == (r['model1'], r['model2']) else 'NO'} | "
                f"{r['rev1']}    {r['rev2']}    | ({r['stepfree1']},{r['stepfree2']})")
    match = sum(1 for r in RUNS if (r['stepfree1'], r['stepfree2']) == (r['model1'], r['model2']))
    ident = 0
    for key in {(r['k'], r['cell'], r['h1'], r['h2']) for r in RUNS}:
        rs = [r for r in RUNS if (r['k'], r['cell'], r['h1'], r['h2']) == key]
        if len(rs) == 2 and (rs[0]['stepfree1'], rs[0]['stepfree2']) != \
                (rs[1]['stepfree1'], rs[1]['stepfree2']):
            ident += 1
    comp = sum(r['complement'] for r in RUNS)
    say("")
    say(f"  runs: {len(RUNS)}")
    say(f"  first-step verdict matching the static map, both ants: {match} of {len(RUNS)}")
    say(f"  configurations whose escape pattern identifies v: {ident} of {len(RUNS)//2}")
    say(f"  ant 2 read exactly the complement of v: {comp} of {len(RUNS)}")
    say(f"  ant 1 came back to the register within {BUDGET} steps: "
        f"{sum(1 for r in RUNS if (r['rev1'] or 0) > 0)} of {len(RUNS)}")
    rs_ret = [r['return_step'] for r in RUNS if r['return_step']]
    say(f"  earliest return of ant 1 to the register: step {min(rs_ret) if rs_ret else '-'}, "
        f"so the second ant has that many ticks of margin")

    # -------------------------------------------------------------- what they carry
    say(""); say("-" * 78)
    say("5. WHAT THE ESCAPING ANTS CARRY")
    say("-" * 78)
    say("  k  cell        h1 h2 | value 0: escaped ants and what they read | value 1")
    for key in sorted({(r['k'], r['cell'], r['h1'], r['h2']) for r in RUNS}):
        rs = [r for r in RUNS if (r['k'], r['cell'], r['h1'], r['h2']) == key]
        line = f"  {key[0]}  {str(key[1]):11s} {key[2]}  {key[3]} |"
        for r in sorted(rs, key=lambda z: z['v']):
            line += f"  v={r['v']}: {r['payloads']} ({r['stepfree1']},{r['stepfree2']}) |"
        say(line)
    say("")
    say("  Reading: for the value that escapes, the first ant carries the register's own")
    say("  value and the second carries its complement, so one value leaves twice, once in")
    say("  each polarity. For the other value nothing leaves. The value asymmetry of the")
    say("  single carry ant is unchanged, and the pair doubles the carriers of the value")
    say("  that does escape.")

    # -------------------------------------------------------------- same heading
    say(""); say("-" * 78)
    say("6. THE EXACTLY-ONE FORM, RUN: TWO ANTS ON THE SAME HEADING")
    say("-" * 78)
    say("  The static map says the only exactly-one form is h1 = h2, which means one")
    say("  approach cell shared by both ants. Run it, one tick apart.")
    say("")
    tot = arr = comp = one = 0
    wrong = []
    for M in MS:
        n, a, cp, on, w = same_heading(M)
        tot += n
        arr += a
        comp += cp
        one += on
        wrong += [(M['k'],) + x for x in w]
    say(f"  runs: {tot}")
    say(f"    second ant reached the register at all:            {arr}")
    say(f"    second ant read the complement of v:               {comp}")
    say(f"    pair produced the exactly-one escape pattern:      {one}")
    say(f"    second ant turned the wrong way at its first cell: {len(wrong)}")
    for k, c, h, v, cell in wrong[:6]:
        say(f"      k={k} {str(c):10s} heading {h} value {v}: first cell {cell}")
    say("")
    say("  The second ant does not arrive on the heading: it is turned away at the shared")
    say("  approach cell and only reaches the register, when it reaches it at all, by")
    say("  wandering in from another side. The exactly-one pattern does appear, in 21 of 52")
    say("  runs, but it is a by-product of the wandering: whether the second ant arrives,")
    say("  from which side, and what it reads are not fixed by the geometry, so it cannot")
    say("  be designed against.")

    # -------------------------------------------------------------- burst schedule
    say(""); say("-" * 78)
    say("7. THE LOOSE SCHEDULE: ANT 1 RUNS TO A STOP FIRST")
    say("-" * 78)
    say("  Same k=2 pairs, but ant 1 runs the full budget before ant 2 is placed. This is")
    say("  what happens when the two carriers are not synchronised.")
    say("")
    M = MS[0]
    bodies, regs, base = M['bodies'], M['regs'], M['base']
    ems2, usable, _, _ = classify(M)
    loose_ok = loose_n = 0
    for c, lab in M['tg']:
        for h1 in usable[c]:
            for h2 in usable[c]:
                l1, l2 = L.launch(c, h1, bodies, regs), L.launch(c, h2, bodies, regs)
                if l1 is None or l2 is None or l1[0] == l2[0]:
                    continue
                for v in (0, 1):
                    cells = dict(base)
                    cells[c] = bool(v)
                    cells[l1[0]] = True
                    a1 = X.Ant('A', l1[0], l1[1], None, max_steps=BUDGET)
                    X.run_multi(cells, [a1])
                    back = [i for i, r in enumerate(a1.reads) if r[0] == c]
                    cells2 = dict(cells)
                    for cc, was in a1.flips:
                        cells2[cc] = not was
                    cells2[l2[0]] = True
                    a2 = X.Ant('B', l2[0], l2[1], None, max_steps=BUDGET)
                    X.run_multi(cells2, [a2])
                    r2 = L.analyse(a2, c, bodies, regs)
                    ok = int(r2.get('read') == 1 - v)
                    loose_ok += ok
                    loose_n += 1
                    say(f"  {str(c):10s} {DIRNAME[h1]}  {DIRNAME[h2]}  {v} | read2 {r2.get('read','-')}"
                        f" | complement {'yes' if ok else 'no ':3s} | ant1 back at step "
                        f"{(back[1] if len(back) > 1 else '-'):>4} | revisits {len(back)-1}")
    say("")
    say(f"  ant 2 read the complement after the loose schedule: {loose_ok} of {loose_n}")

    # -------------------------------------------------------------- validation
    say(""); say("-" * 78)
    say("8. THE LOCAL LAUNCH AGAINST A FULL CORRIDOR")
    say("-" * 78)
    say("  The launch is only legitimate if it reproduces what an ant that walked a corridor")
    say("  from outside does at the register.")
    say("")
    say("  register  heading  corridor cells  value | corridor read/stepfree | launch | same")
    same = tot_v = 0
    M = MS[0]
    for c, lab in M['tg']:
        forb = (M['bodies'] | M['regs']) - {c}
        for h in (N, E, S, W):
            st, start, sh0 = None, None, None
            for which, (s, sh) in L.STARTS.items():
                st = X.corridor_states(s, c, forb, L.BOX, target_heading=h, start_heading=sh)
                if st is not None:
                    start, sh0 = s, sh
                    break
            if st is None:
                continue
            for v in (0, 1):
                cells = dict(M['base'])
                cells.update(st)
                cells[c] = bool(v)
                a = X.Ant('C', start, sh0, None, max_steps=len(st) + BUDGET)
                X.run_multi(cells, [a])
                rc = L.analyse(a, c, M['bodies'], M['regs'])
                l = L.launch(c, h, M['bodies'], M['regs'])
                if l is None:
                    continue
                cells2 = dict(M['base'])
                cells2[c] = bool(v)
                cells2[l[0]] = True
                rl, _ = L.run_at(cells2, l[0], l[1], c, BUDGET, M['bodies'], M['regs'])
                sfc = int(rc.get('first_step') is not None
                          and rc['first_step'] not in M['bodies']
                          and rc['first_step'] not in M['regs'])
                sfl = int(rl.get('first_step') is not None
                          and rl['first_step'] not in M['bodies']
                          and rl['first_step'] not in M['regs'])
                ok = (rc.get('read') == rl.get('read') and sfc == sfl)
                same += ok
                tot_v += 1
                say(f"  {str(c):9s} {DIRNAME[h]}        {len(st):6d}        {v}    | "
                    f"{rc.get('read','-')}/{sfc}                    | "
                    f"{rl.get('read','-')}/{sfl}      | {'yes' if ok else 'NO'}")
    say("")
    say(f"  identical read and first-step verdict: {same} of {tot_v}")

    json.dump([{k: (v if not isinstance(v, tuple) else list(v)) for k, v in r.items()}
               for r in RUNS], open('pairread_rows.json', 'w'), indent=1)
    open('pairread.log', 'w').write("\n".join(OUT) + "\n")


if __name__ == '__main__':
    main()
