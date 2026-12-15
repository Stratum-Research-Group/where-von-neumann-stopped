#!/usr/bin/env python3
"""TD-4  the second formulation that blew up: a node that needs its parent.

Chapter 26 lines 3695-3696: 'An aligned-tree recursion needs the node's parent for
context, which means restructuring the engine around a tree with parents.'

What it proves: res() reads only the node it is handed.  Three checks: the
signature has no parent argument; the same content gives the same result at
five different offsets in the plane; and the same content gives the same result
whether it is handed in at the root or reached by descending inside a larger
tree.

Run:  python3 td/td4_context.py
"""
import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import corpus
import gate
import hashdouble


def descend(t, nid, r, c):
    """Walk down to the level-4 node that contains node coordinate (r, c)."""
    while t.level(nid) > 4:
        half = 1 << (t.level(nid) - 1)
        a, b, cc, d = t.parts(nid)
        if r >= half and c >= half:
            nid, r, c = d, r - half, c - half
        elif r >= half:
            nid, r, c = cc, r - half, c
        elif c >= half:
            nid, r, c = b, r, c - half
        else:
            nid = a
    return nid


def main():
    gate.header("TD-4", "no parent context",
                "chapter 26, lines 3695-3696: 'An aligned-tree recursion needs the node's "
                "parent for context'")
    cells = corpus.crossing()

    params = [p for p in inspect.signature(hashdouble.Quadtree.res).parameters if p != "self"]
    print("  res() parameters: %s" % params)

    ref = None
    same_offset = 0
    for (dr, dc) in ((0, 0), (1, 3), (7, -5), (-64, 64), (1000, 1000)):
        got, _ = hashdouble.advance(corpus.translate(cells, dr, dc), 256)
        back = corpus.translate(got, -dr, -dc)
        if ref is None:
            ref = back
            same_offset += 1
        elif back == ref:
            same_offset += 1
    print("  offsets agreeing with the origin run: %d of 5" % same_offset)

    t = hashdouble.Quadtree()
    direct = t.res(t.from_cells(cells, 4, 0, 0))
    same_root = 0
    total = 0
    for k in range(4, 10):
        off = 0 if k == 4 else 16 << (k - 5)     # 16-aligned, inside the tree
        big = t.from_cells(cells, k, off, off)
        total += 1
        if t.res(descend(t, big, off, off)) == direct:
            same_root += 1
    print("  re-rooted extractions agreeing with the direct result: %d of %d"
          % (same_root, total))

    checks = [("res() takes no parent or context argument", 1, len(params), len(params) == 1),
              ("offsets agreeing, of 5", 5, same_offset, same_offset == 5),
              ("re-rooted results agreeing, of %d" % total, total, same_root, same_root == total)]
    return gate.run("TD-4", checks)


if __name__ == "__main__":
    sys.exit(main())
