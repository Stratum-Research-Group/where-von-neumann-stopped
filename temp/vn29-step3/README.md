# vn29 Step 3 wiring: scripts and their status

Copies of the Step 3 band-wiring gates, kept here so they survive a wiped sandbox.
The canonical copies live under `tests/vn29-constructor/153-crossover/`.

Run either with `WVNS_REPO=<checkout> python3 <file>`.

| file | status | from |
|---|---|---|
| `step3_slot_from_band_gate.py` | PASS 5 of 5 | `step3-slot-from-band` @ 3809263 |
| `step3_three_slots_gate.py` | PARTIAL: A distribution measured, meanders and B and the strobes not laid | `step3-three-slots` @ aa3e64c |

What the single-slot gate establishes: one Step 3 opcode slot selects off Variant B's
export band with nothing set on a slot cell after t=0. A comes from the b0 export on row
14, B from the b1 export on row 22 through a one-confluent ordinary-to-special bridge at
(70,84), and the strobe from the advance train on row 54. SB-0 160 route cells with none
shared with the band or the trains; SB-1 the slot fires at exactly one advance-train
offset, 85, with the arm at t=118; SB-2 B through the bridge inhibits at launch steps
0..22; SB-3 the bridge measured alone, ordinary at (70,83) at t=81 to an excited special
at (70,85) at t=84; SB-4 a quiescent A blocks the strobe and severing A unblocks it.

Two rule facts the gates rest on, both measured:
- A transmission cell receives only from its own class (vn29.py lines 145-148), so no wire
  can carry an ordinary pulse into a special input.
- An excited confluent excites any adjacent transmission cell pointing away from it, in any
  direction and in either class (lines 149-155), which is why one C00 is a class bridge and
  also a fan-out point.

What the three-slot gate establishes so far: the A distribution reaches all three slots and
the skew equals the route-length difference exactly. Runs of 10, 30 and 52 cells give A
input excitation steps 117, 137 and 159. To equalise at 52 the pads are 42 and 22, both
even. The meanders are not laid: with the slots 20 rows apart there are only two clear rows
above the first slot, and every descent column in 91 to 94 is blocked at rows 66, 86 and 106
by the slots' own A wires.
