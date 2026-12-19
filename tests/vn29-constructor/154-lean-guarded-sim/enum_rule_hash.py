#!/usr/bin/env python3
"""Hash vn29.py's rule over all 29^5 neighbourhoods, in the order the Lean side uses.

Order: own state 0..28, then the four neighbours east, north, west, south, each
0..28, nested with the last neighbour fastest. Hash: 64-bit FNV offset basis and
prime, adding the next state's integer code, wrapping at 2^64.
"""
import os, sys

REPO = os.environ.get("WVNS_REPO", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import vn29

MASK = (1 << 64) - 1
h = 1469598103934665603
n = 0
tr = vn29.transition
for own in range(29):
    for n0 in range(29):
        for n1 in range(29):
            for n2 in range(29):
                for n3 in range(29):
                    h = (h * 1099511628211 + tr(own, (n0, n1, n2, n3))) & MASK
                    n += 1
print("python count %d hash %d" % (n, h))
for own in range(29):
    hh = 1469598103934665603
    for n0 in range(29):
        for n1 in range(29):
            for n2 in range(29):
                for n3 in range(29):
                    hh = (hh * 1099511628211 + tr(own, (n0, n1, n2, n3))) & MASK
    print("own %d %d" % (own, hh))
