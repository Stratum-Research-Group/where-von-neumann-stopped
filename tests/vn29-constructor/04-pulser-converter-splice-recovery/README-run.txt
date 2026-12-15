RUN THESE FOUR, COMPARE EACH PRINTED NUMBER TO THE NUMBER BESIDE IT, AND TELL ME WHICH ONES DIFFER.
Nothing else is needed. Unzip into an empty folder and run the four commands from that folder.
Every script is self-contained apart from vn29.py and pp1.py, which are in the zip.

1. THE PULSER AT TWO SIZES NEITHER MACHINE HAS RUN. Optional in the sense that it is the blind
   test: do not read the prediction line before you run it if you want it blind.
   Command:  python3 run1_pulser.py 17 5
   Expect:   perimeter 40, predicted period 41, measured 41, result PASS
   Command:  python3 run1_pulser.py 12 9
   Expect:   perimeter 38, predicted period 39, measured 39, result PASS
   PASS if both print PASS.

2. THE CONVERTER, TEST 3b ONLY (the corrected tree test).
   Command:  python3 run2_converter.py
   Expect, in the Test 3b block:
       lead T101 at t=1 only
       cell U at t0, S_eps t2, S_0 t3, S_00 t4, S_000 t5, T000 t6
       second special pulse at t=35 kills the built T000 back to U at t=37
       Test 3: PASS
   PASS if Test 3 prints PASS. Tests 1 and 2 above it should also print PASS.

3. THE COUNTER SPLICE, two PP(1) blocks in series.
   Command:  python3 run3_counter.py
   Expect:   block1 b first at t+20, continuous: True
             wire at block2 a+ first at t+24
             block2 b first at t+44, continuous: True
             RESULT: PASS
   PASS if RESULT prints PASS.

4. THE RECOVERY TEST, does PP(1) come back after a clean stop.
   Command:  python3 run4_recovery.py
   Expect:   b pulses 60, first t+20, last t+79
             block cells differing at t=200: 0 of 50
             cells built outside the block: 1
                 (2, 14)  U -> C00
             RESULT: PASS
   PASS if RESULT prints PASS.

If any number differs, send me the whole printed output for that item and nothing else.
