#!/usr/bin/env python3
"""Harness for gate design work on the 2002 drawn library.

Two jobs:
  1. transcribe a drawn gate from the vector preprint and run it (validated: the drawn AND
     reproduces the paper's 124, 124, 132, 224 once the blank row under the body is closed);
  2. test a candidate body you have drawn: chaining rule of chapter 9, then the truth table.

usage:
  python3 gate_harness.py --pdf gmj.pdf --gate AND
  python3 gate_harness.py --body body.txt --entry 0,5 --heading E --in 8,0,9,0 --out 9,21,10,21

body.txt: one line per drawn cell, "x y".
"""
import argparse, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gatekit.pdfx import render
from gatekit.gate import transcribe, run, read, close_rows

BOX={'AND':(7,(1333,1392,3033,2709),20),'NOT':(7,(3574,1372,4784,2281),None),
     'Copy':(8,(1334,3539,2745,4792),20),'Duplicate':(8,(3309,3541,4758,4490),13),
     'Cross':(8,(2009,5600,3962,6933),None)}
HEAD={'N':0,'E':1,'S':2,'W':3}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--pdf'); ap.add_argument('--gate',choices=list(BOX))
    ap.add_argument('--body'); ap.add_argument('--entry'); ap.add_argument('--heading',default='E')
    ap.add_argument('--in',dest='inp'); ap.add_argument('--out',dest='outp')
    ap.add_argument('--close'); ap.add_argument('--cap',type=int,default=200000)
    a=ap.parse_args()
    if a.gate:
        page,box,blank=BOX[a.gate]
        g=transcribe(render(a.pdf,page),box)
        body={p for p,v in g['cells'].items() if v=='body'}
        if blank is not None and a.close: body=close_rows(body,[blank])
        print(f"{a.gate}: lattice {g['nx']-1}x{g['ny']-1}, drawn cells {len(body)}")
        return
    body={(int(x),int(y)) for x,y in (l.split() for l in open(a.body) if l.strip())}
    entry=tuple(int(v) for v in a.entry.split(','))
    inp=tuple(int(v) for v in a.inp.split(',')); outp=tuple(int(v) for v in a.outp.split(','))
    regs=[(inp[0],inp[1]),(inp[2],inp[3])]; out=[(outp[0],outp[1]),(outp[2],outp[3])]
    off=(entry[0]-regs[0][0])+(entry[1]-regs[0][1])
    print(f"chaining offset (xe-x1)+(ye-r) = {off}: {'odd, chains' if off%2 else 'even, does not chain'}")
    class G: nx=max(x for x,y in body)+2; ny=max(y for x,y in body)+2
    g={'nx':G.nx,'ny':G.ny}
    for bits in [(0,0),(0,1),(1,0),(1,1)]:
        r=run(g,body,regs+out,[bits[0],bits[1],0,0],entry,HEAD[a.heading],cap=a.cap)
        print(bits,'->',read(r['grid'],out),'steps',r['steps'],'exited',r['exited'])

if __name__=='__main__': main()
