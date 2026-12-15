RUN THESE FOUR COMMANDS AND COMPARE EACH NUMBER TO THE ONE BESIDE IT.
Unzip into an empty folder and run from that folder. Interface: python3 clocksize.py <w> <h> [gcol]

1. THE CLOCK ACTUALLY BUILT.
   Command:  python3 clocksize.py 26 4 15
   Expect:   perimeter 56, period 57, d pulses [39, 96, 153, ...], gaps [57],
             d follows the period: YES, needs 47, margin 10 cells -> clears it, RESULT: PASS
   PASS if RESULT prints PASS.

2. A SMALLER CLOCK THAT INHERITS THE PERIOD BUT DOES NOT CLEAR THE BOUNDARY.
   Command:  python3 clocksize.py 15 4
   Expect:   perimeter 34, period 35, gaps [35], d follows the period: YES,
             needs 57, margin -22 cells -> SHORT, RESULT: FAIL
   This one is meant to fail, and the failure is the point: the period is inherited at 35,
   but 35 does not clear the turn-off boundary for this gate column. A clock can be a correct
   clock and still be the wrong size.

3. THE SAME AT ANOTHER SIZE.
   Command:  python3 clocksize.py 8 4
   Expect:   perimeter 20, period 21, gaps [21], d follows the period: YES,
             needs 57, margin -36 cells -> SHORT, RESULT: FAIL

4. THE TURN-OFF BOUNDARY, ON THE SHIPPED CLOCK AND ON THE OLDER ONE.
   Command:  python3 clocksize.py --boundary
   Expect:   26x4 gcol 15: stop 186 gives d [39, 96, 153] with 3 pulses, stop 187 gives
             [39, 96, 153, 210] with 4 pulses
             15x4 gcol 20: stop 139 gives d [63, 98, 133] with 3 pulses, stop 140 gives
             [63, 98, 133, 168] with 4 pulses
             RESULT: PASS
   One step either side of the boundary changes the pulse count by exactly one.

WHAT A FAILURE MEANS HERE: the first line of each run says whether d follows the period. If
that says NO, d is not inheriting the clock and the architecture is wrong. If it says YES and
the RESULT is FAIL, the clock is a correct clock that is the wrong size for the boundary, which
is what commands 2 and 3 show on purpose.
