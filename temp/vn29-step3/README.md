# vn29 Step 3 wiring: scripts and their status

Copies of the Step 3 band-wiring gates, kept here so they survive a wiped sandbox.
The canonical copies live under `tests/vn29-constructor/153-crossover/`.

Run either with `WVNS_REPO=<checkout> python3 <file>`.

| file | status | from |
|---|---|---|
| `step3_slot_from_band_gate.py` | PASS 7 of 7 (SB-0..SB-6) | `step3-stagger` @ 77db18b |
| `step3_stagger_gate.py` | PASS 4 of 4 | `step3-stagger` @ 1e722ef |
| `step3_three_slots_gate.py` | SUPERSEDED by `step3_stagger_gate.py`; kept for the A-distribution measurement | `step3-three-slots` @ aa3e64c |

## Single slot off the band (`step3_slot_from_band_gate.py`)

One Step 3 opcode slot selects off Variant B's export band with nothing set on a slot cell
after t=0. A comes from the b0 export on row 14, B from the b1 export on row 22 through a
one-confluent ordinary-to-special bridge at (70,84), and the strobe from the advance train
on row 54. Total 300 cells: band 117, routes 160, slot 17.

- SB-0 160 route cells, none shared with the band or the trains.
- SB-1 the slot fires at exactly one advance-train offset. Swept 0..200 and 85 is the only
  start that fires; arm at t=118. The strobe window is one step wide.
- SB-2 B through the bridge inhibits at launch steps 0..22 and clears from 23. The inhibit
  window is 23 launches wide.
- SB-3 the bridge alone: ordinary pulse at (70,83) t=81 to an excited special at (70,85) t=84.
- SB-4 a quiescent A blocks the strobe and severing A unblocks it: the confluent fires only
  when every attached aimed ordinary input is excited in the same step, so an attached but
  quiescent wire blocks and an absent one does not.
- SB-5 the eight (A, B, S) combinations, all driven from the band. S=0 starts the advance
  train at 100, outside the window, so A still arrives (its wire is excited at t=108) and the
  arm stays silent. Only (A=1, B=0, S=1) fires, at t=118.
- SB-6 physical wire cuts. Cutting b1 at (22,71) with bits (1,1,0,0) gives A 108, confluent
  113, arm 118, exactly B=0, so the inhibit travelled along b1. Cutting the advance train at
  (54,76) leaves A arriving at 108 with the confluent never firing (113 in the baseline) and
  no arm, so the silence isolates the strobe rather than killing the run.

## Three slots on the band (`step3_stagger_gate.py`)

Three Step 3 slots staggered in column at (66,90), (86,100) and (106,110), sharing one A
delay, west kill. 630 cells; A runs 47 cells each, B runs 44, 30 and 20.

- A=1 B=0: all three A inputs arrive together at t=195, arms at t=202.
- A=1 B=1: taps at 174/160/150, kills at 175/161/151, no arms fire. Margin 23 steps against
  the output that would have fired at 198.
- A=0 B=0: nothing.
- Layout: 30 aimed cross-wire edges, all intended and gated (a planted stray aimed at
  train_return gives 31 and 1 unintended, FAIL, exit 1), and 123 parallel adjacencies, which
  are adjacency only and cannot inject.

Limits this gate states in its own PASS line: the slot fires on A, so the strobe is not an
independent input at three slots (owned by `step3_slot_from_band_gate.py`), and the one-shot
limit is proven by `rule_monotonicity_gate.py`.

The 23-step kill margin and the 23-launch inhibit window in SB-2 are the same quantity
measured two ways, so quote it once and note that both gates agree.

## Rule facts both gates rest on, both measured

- A transmission cell receives only from its own class (vn29.py lines 145-148), so no wire
  can carry an ordinary pulse into a special input. This is why the B line needs a confluent
  bridge, and why a tap laid in the wrong class is killed instead of relayed.
- An excited confluent excites any adjacent transmission cell pointing away from it, in any
  direction and in either class (lines 149-155), which is why one C00 is a class bridge and
  also a fan-out point.
- Killing dominates reception: an excited transmission state of the opposite class aimed at a
  cell sends it to U before any reception is considered.
