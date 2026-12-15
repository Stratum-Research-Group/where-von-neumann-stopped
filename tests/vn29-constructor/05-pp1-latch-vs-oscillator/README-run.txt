RUN THIS ONE COMMAND AND COMPARE THE FOUR NUMBERS TO THE FOUR BELOW.
Unzip into an empty folder and run it from that folder.

THE TEST: is PP(1) a latch or an oscillator. a+ is driven once at t=0, then 240 steps run, and
every one of the block's 50 cells is classified as constant 0, constant 1, or changing.

   Command:  python3 latch.py

   Expect:
       turn-on transient: 26 cells changed at some step before t=60
       after t=60, constant 0: 45 cells
       after t=60, constant 1: 5 cells  [(2, 11), (2, 12), (2, 13), (3, 11), (3, 12)]
       after t=60, still changing: 0 cells
       VERDICT: LATCH - after turn-on, no cell of the block changes
       RESULT: PASS

   PASS if RESULT prints PASS.

WHAT A CHANGE WOULD MEAN: the 26 cells that change before t=60 are the block turning on, which
is expected. If any cell keeps changing after that, the block has a period of its own, the
latch reading is wrong, and the clock-tapped architecture built on it is wrong with it. If
that happens send me the whole printed output.
