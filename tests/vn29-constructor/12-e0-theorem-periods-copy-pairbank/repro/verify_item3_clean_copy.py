"""Verify what the 8,050 v in {0,1} two-pair walks in search_two_write_copy.c actually are,
and check whether ANY walk in 24x48 maxlen=60 writes TWO clean 2-cell Copy output pairs
[(x1,y1),(x1+1,y1)] and [(x2,y2),(x2+1,y2)] >= 22 apart where BOTH cells of each pair are
ACTIVELY WRITTEN (or copied: (0,0) on v=0 and (1,1) on v=1)!
Wait: why did search_two_write_copy.c count 8,050 for v in {0,1}?
Let's run one or inspect in Python on antlib.py!
"""
import sys
sys.path.insert(0, "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell/vn29_1806_repro/antmachine_pkg")
from antlib import STEP, LEFT, RIGHT, DIRNAME

# Quick Python check of a small sample or C printout!
