#!/usr/bin/env python3
"""Measure the second ant after the exact 14 corridor trials in pairroute.py."""
import csv, sys
from antlib import *
import multiant as X
import pairlib as L
import pairroute as PR

HORIZON = 50_000

def measure():
    ch, base = L.base_machine(2, (0, 0, 0))
    bodies, regs = L.bodies_regs(ch)
    tg = L.targets(ch)
    rows = []
    for c, labels in tg:
        free = [h for h in (N, E, S, W) if L.launch(c, h, bodies, regs)]
        pool = PR.pool(c, (bodies | regs) - {c}, free)
        for key in list(pool)[:2]:
            start, sh, h = key
            st = pool[key]
            cells = dict(base)
            cells.update(st)
            cells[c] = False
            first = X.Ant('A', start, sh, None, max_steps=len(st) + 50)
            X.run_multi(cells, [first])
            first_end = (first.x, first.y)
            first_steps = first.steps
            flipped_cells = {p for p, _ in first.flips}
            second = X.Ant('B', start, sh, None, max_steps=HORIZON)
            X.run_multi(cells, [second])
            path = second.path
            end = (second.x, second.y)
            dists = [min(abs(x-px)+abs(y-py) for px,py in st) for x,y,_ in path]
            body_reads = [(i, p) for i,(p,_,_) in enumerate(second.reads) if p in bodies]
            reg_reads = [(i, p) for i,(p,_,_) in enumerate(second.reads) if p in regs]
            body_unique = {p for _,p in body_reads}
            reg_unique = {p for _,p in reg_reads}
            # Only call this a highway signature if the last 4 x 104 steps have
            # identical headings. The same moves then repeat with a nonzero drift.
            headings = [d for _,_,d in path]
            coords = [(x,y) for x,y,_ in path]
            period = 104
            tail = len(headings) - 4*period
            highway = None
            if tail >= 0 and headings[tail:tail+period] == headings[tail+period:tail+2*period] == headings[tail+2*period:tail+3*period] == headings[tail+3*period:tail+4*period]:
                disp = (coords[tail+period][0]-coords[tail][0], coords[tail+period][1]-coords[tail][1])
                if disp != (0,0):
                    highway = (tail, period, disp)
            fate = (f'highway signature in final 416 steps (period {highway[1]}, drift {highway[2]})' if highway
                    else f'still wandering at {second.steps}-step cutoff')
            # earliest exit from the finite gate/register footprint following wrong step
            first_hit_body = min((i for i,p in body_reads), default=None)
            first_hit_reg = min((i for i,p in reg_reads), default=None)
            row = {
                'register': c, 'labels': ','.join(labels), 'heading': DIRNAME[h],
                'corridor_cells': len(st), 'start': start, 'launch_heading': DIRNAME[sh],
                'first_ant_steps': first_steps, 'first_ant_end': first_end,
                'wrong_cell': second.reads[0][0] if second.reads else None,
                'second_steps': second.steps, 'endpoint': end,
                'endpoint_manhattan_from_corridor': dists[-1],
                'max_manhattan_from_corridor': max(dists),
                'fate': fate,
                'reentered_machine': bool(body_reads or reg_reads),
                'body_cells_touched': len(body_unique), 'body_flips': len(body_reads),
                'first_body_hit_step': first_hit_body,
                'register_cells_touched': len(reg_unique), 'register_visits': len(reg_reads),
                'first_register_hit_step': first_hit_reg,
                'corridor_cells_touched': len({p for p in flipped_cells if p in st}),
            }
            rows.append(row)
    return rows

def main():
    rows = measure()
    with open('/downloads/second_ant_wander.tsv','w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
    with open('/downloads/second_ant_wander.log','w') as f:
        f.write('Second-ant fate after traversing the exact 14 used-corridor trials from pairroute.py\n')
        f.write(f'Horizon: {HORIZON} steps per second ant. The first ant ran with max_steps=len(corridor)+50, matching pairroute.py.\n')
        for i,r in enumerate(rows,1):
            f.write(f"{i:02d} register={r['register']} {r['labels']} heading={r['heading']} corridor={r['corridor_cells']}\n")
            f.write(f"   first ant: {r['first_ant_steps']} steps, endpoint={r['first_ant_end']}; second wrong first cell={r['wrong_cell']}\n")
            f.write(f"   second: {r['second_steps']} steps, endpoint={r['endpoint']}, endpoint distance={r['endpoint_manhattan_from_corridor']}, max distance={r['max_manhattan_from_corridor']}; {r['fate']}\n")
            f.write(f"   machine re-entry={r['reentered_machine']}, body touched={r['body_cells_touched']} cells/{r['body_flips']} visits (first={r['first_body_hit_step']}), registers={r['register_cells_touched']} cells/{r['register_visits']} visits (first={r['first_register_hit_step']})\n")
    print(f'cases={len(rows)} horizon={HORIZON}')
    for r in rows:
        print('\t'.join(str(r[k]) for k in ['register','heading','corridor_cells','start','wrong_cell','second_steps','endpoint','endpoint_manhattan_from_corridor','max_manhattan_from_corridor','fate','reentered_machine','body_cells_touched','body_flips','first_body_hit_step','register_cells_touched','register_visits','first_register_hit_step']))
    print('totals:', 'body-touch',sum(r['body_flips']>0 for r in rows),'register-touch',sum(r['register_visits']>0 for r in rows),'maxed',sum('unresolved' in r['fate'] for r in rows))
if __name__ == '__main__': main()
