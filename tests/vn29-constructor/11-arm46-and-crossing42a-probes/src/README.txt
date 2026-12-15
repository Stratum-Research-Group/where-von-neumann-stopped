vn29-20261215-1825-corrected2.zip
Figure 46 stage (c), corrected, and the two probes with the three defects fixed.

What is inside

  README.txt                      this file
  01_fig46_stage_c_corrected.txt  the corrected result, the trace, and what the paper should say
  probe01_arm46_schedule.py       Figure 46, stage (b) and stage (c), fixed
  probe02_crossing_phase.py       Figure 42(a) as an organ, fixed
  results/                        one run of each here on 15 December, plus the trace

What changed from the first package

  Fix 1, probe 01 tier 3. It drove the ordinary class only and omitted the o' port, and under
  vn29 an ordinary pulse never kills an ordinary cell, so every one of those runs was fixed to
  score 3 of 5 before it started. It also started the (c) drive from a grid that still held the
  quiescent port cells at (1,-1) and (2,0). Both fixed: both classes, all three ports, and the
  drive starts from the five frame (b) cells only.

  Fix 2, probe 02 section 3. It called itself the control and then excited a1 at phase 0, which
  crosses to b1 at steps 14 and 15, so it printed the opposite of the prose above it. It is now
  two null tests: the same wire run compared with itself, which must give an empty difference
  field, and a pulse far from the block, which must touch no output port. The dead two-port
  assignment and the unused at= parameter are gone.

  Fix 3, version. Both probes need the late snapshot of the stage-two package, the one that holds
  crossing.py as well as cross.py. The snapshot this was built and run against:
    vn29_stage2_figure_fidelity.zip, message 1a276c21a10f1987, 611,404 bytes,
    sha256 f1a4bd7952bbb07f746a9be83456a40d9e3a9c2918d0e7bdc6e94d81845048e5
  Earlier snapshots hold only cross.py and fail probe 02's import check.

  Index rows 8 and 9 from the first package, the pulser and periodic pulsers and the
  discriminator and coded channel, are closed by the parametric-organs package and are dropped.

How to run

  python3 probe01_arm46_schedule.py --pkg DIR --tier 1     about a second
  python3 probe01_arm46_schedule.py --pkg DIR --tier 2     about 15 seconds
  python3 probe01_arm46_schedule.py --pkg DIR --tier 3     about 90 seconds
  python3 probe02_crossing_phase.py --pkg DIR              under a second

  DIR is the folder holding vn29.py, and crossing.py for probe 02. Leave --pkg off if the
  scripts sit beside those files.
