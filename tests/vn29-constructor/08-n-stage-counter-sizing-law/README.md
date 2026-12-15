# The counter exists, and it is measured twice, 2026-12-15 14:20

Corrected reissue of the 14:00 package. The paper went separately at 1a27997855697c74 and is
not repeated here. Every number below is printed by `chain4_measure.py` in this zip; nothing
here is quoted from a run that the script does not reproduce.

## 1. The result

A three-stage counter on the 29-state grid counts 0, 1, 2, 3, 0, 1, 2, 3, 0 at the clock pulse
boundary, and recycles. The three blocks' G3 cells are back at C00 at both zero boundaries.

Measured at 73x4, gate column 15: perimeter 150, period 151, clear-bus return 67, so the period
is 84 above the bus and ten cells above the 74 switch that section 2 measures.

## 2. The governing condition, measured to the single step

**Clock period minus clear-bus return must be at least 74.**

The bus is 67 cells whatever the clock's width, because its length does not depend on w. The
minimum clock that works at all is therefore 141: bus 67, P - L_ret = 74, no margin. At 151 the
period is 84 above the bus, ten cells of margin.

The 77 in the table is not the size being built. It is the stress probe: five extra rows on the
bus, two cells each, which lengthens it from 67 to 77 and lands exactly on the switch at
P - L_ret = 74 with B1's G3 at S_eps. That is how the ten cells are measured - spend them and
the counter stops reading zero.

Every size was swept and recorded, as the script prints them:

| size | period | bus | period - bus | reads | G3 at the first zero |
| --- | --- | --- | --- | --- | --- |
| 64x4 | 133 | 67 | 66 | 0,1,2,3,1,2 | no zero read |
| 65x4 | 135 | 67 | 68 | 0,1,2,3,1,1 | no zero read |
| 67x4 | 139 | 67 | 72 | 0,1,2,3,1,1 | no zero read |
| 68x4 | 141 | 67 | 74 | 0,1,2,3,0,1 | S_eps, C00, C00 |
| 66x6 | 141 | 67 | 74 | 0,1,2,3,0,1 | S_eps, C00, C00 |
| 70x4 | 145 | 67 | 78 | 0,1,2,3,0,1 | C00, C00, C00 |
| 73x4 | 151 | 67 | 84 | 0,1,2,3,0,1 | C00, C00, C00 |
| 75x4 | 155 | 67 | 88 | 0,1,2,3,0,1 | C00, C00, C00 |
| 73x4 probe, +5 rows | 151 | 77 | 74 | 0,1,2,3,0,1 | S_eps, C00, C00 |
| 73x4 probe, +6 rows | 151 | 79 | 72 | 0,1,2,3,1,1 | no zero read |

Two readings of the table, both of them the point of it. The switch is at 74 and one cell
short of it fails. And 145 is the first period at which the blocks are fully back to C00 by the
time the zero is read; at 141 the count is right and B1's G3 has not settled.

The height term was confirmed again at 66x6, which switches at the same 141 as 68x4. Both are
72 cells across plus height, so the same period, which is what the condition predicts.

## 3. The design rules, each with the failure that produced it

- **A block may not be stopped by the gate that armed it.** That gate's output is what the next
  stage reads. Measured as B2 clearing itself and B3 never arming.
- **The counter is a thermometer, not a one-hot shift.** A shift gives 0, 1, 1, 1, 0, and a
  count is what a counter is for.
- **The clear must come from a gate downstream of everything.**
- **A confluent in a through path costs one step more than the wire cell it replaces, not two.**
  Measured: the same bus is 65 cells with plain corners and 67 with the two taps, one step each.

## 4. The structural consequence

The clear bus has to reach back to the first block, so its length grows with the number of
stages, and the period has to grow with the length. A fixed period cannot carry an arbitrary
counter.

## 5. What is not claimed

- No figure of the counter bus exists. The paper's counter section is text and a table only.
- Section W of `routing_design.txt` still carries the superseded gate-19 numbers. It is being
  rewritten rather than patched, so read it as the record of how the pass condition was found,
  not as the current geometry.

## What is in this zip

| file | what it is | source | size |
| --- | --- | --- | --- |
| `README.md` | this file | written here | see `FILELIST.txt` |
| `chain3.py` | the three-stage chain at gate column 15, the baseline the measurement was built against | message 1a2797f9433b3561, 13:38 | 5,056 bytes |
| `routing_design.txt` | the design document at its current state, 1,112 lines, section W at line 1037 | message 1a27979499d8307f, 13:32 | 58,340 bytes |
| `chain4_measure.py` | the harness that produced every number in this README, with its assertions | this package | see `FILELIST.txt` |
| `vn29.py` | the grid and cell model the scripts import | the 13:32 addendum, message 1a27979a6a5ff4fa | 13,051 bytes |
| `pp1.py` | the PP(1) block the scripts import | the 13:32 addendum, message 1a27979a6a5ff4fa | 1,225 bytes |

Unzip into one folder and run from that folder. `chain3.py` and `chain4_measure.py` both import
`vn29` and `pp1`, which sit beside them here, so both run as extracted:

    python3 chain4_measure.py     every number in this README, about 55 seconds
    python3 chain3.py             the three-stage chain at gate column 15

`chain4_measure.py` exits non-zero if the two-cycle readout or the C00 assertion fails. It
prints, in this order: the bus with and without the taps, the 26x4 failure, the swept sizes, the
two-cycle run at 73x4, and the two probes that spend the margin.

Run here from this package while building it, it prints (verbatim, sections abridged):

    == L_ret, 26x4, with and without the two taps
       taps=False g4 out [254, 311]  a1- [319, 376]  L_ret 65
       taps=True  g4 out [254, 368]  a1- [321, 435]  L_ret 67

    == the 26x4 cannot carry it: P=57
       d [29, 86, 143, 200, 257, 314]
       pulse-boundary reads [0, 1, 2, 3, 3, 3, 3, 3, 3]   <- the failure
       g4 out [254, 368, 482]  a1- [321, 435, 549]  L_ret 67
       the clear reaches B1 at 321: 64 steps after pulse 5 at 257, 7 after pulse 6 at 314

    == two cycles at 73x4, P=151, the size being built
       d [76, 227, 378, 529, 680, 831, 982, 1133, 1284]
       reads [0, 1, 2, 3, 0, 1, 2, 3, 0]
       L_ret 67  P-L_ret 84
       zero at pulse 5 (t=680): G3 ('C00', 'C00', 'C00')
       zero at pulse 9 (t=1284): G3 ('C00', 'C00', 'C00')
       PASS: two cycles, and all three G3 cells at C00 at both zero boundaries

    == the ten cells are spent by lengthening the bus, measured
       73x4 extra=5 L_ret=77 P-L_ret=74 reads [0, 1, 2, 3, 0, 1]  G3 ('S_eps', 'C00', 'C00')
       73x4 extra=6 L_ret=79 P-L_ret=72 reads [0, 1, 2, 3, 1, 1]  G3 -

## Corrected in this reissue

Four fixes against the 14:00 package, all found by Nick reviewing it against the harness.

1. The bus at 73x4 was given as 77. It is 67; the bus does not depend on the clock's width. The
   period is therefore 84 above the bus, ten cells above the 74 switch. 77 is the five-row
   stress probe that spends those ten cells, and it is now printed as a probe row, not as the
   size being built.
2. The harness ran six pulses and asserted nothing, so the README's two-cycle readout and the
   C00 claim were not produced by the code shipped with them. It now runs the two-cycle block at
   73x4, asserts `reads[:9] == [0,1,2,3,0,1,2,3,0]` and all three G3 cells at C00 at both zero
   boundaries, exits non-zero on mismatch, and prints every row of the table above.
3. The file table no longer says `vn29.py` and `pp1.py` were left out; both are in the zip.
4. `build1()` and `run()` are gone from the harness, and the armed-set read is indexed by step
   rather than rescanned.

## The harness that is not here, stated plainly

The external model's own script, `chain4_counter.py`, is **not** in this package. It lives on
Nick's machine and not in ours. Its numbers are quoted in conversation as cross-checked against
this harness, not shipped. `chain4_measure.py` is our harness, and it is the one that produced
the numbers above.
