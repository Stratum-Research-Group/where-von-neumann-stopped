"""ARM CLOCK: the measured timing constants the on-grid ROM/sequencer schedules against.

Measured by arm_clock_gate.py on the reference arm (cu4_repro_small.drive_arm / run_arm_construction), five bodies
(2x2, 3x2, 4x4, a 4x4 using all ten growth codes, and an offset 2x2). The gate recomputes every number below and
fails if any of them is stale, so editing the opcode set without re-measuring cannot go unnoticed.

The controller cannot observe that an arm operation has finished (see chapter 22 and the end of chapter 37), so each
train occupies a fixed SLOT of ticks, set to the measured worst case plus a stated margin.
"""

L_MAX = 19        # longest drive train over every opcode type and growth code (v_adv, O port), bits
TAIL_MAX = 11     # most ticks any train's structure needed after its last drive bit to stop changing
P_MIN = 24        # smallest fixed slot at which every body builds correctly (and is correct for every larger slot)
SETTLE_STRUCT = L_MAX + TAIL_MAX     # 30: worst-case ticks from a train's start to its final structure
MARGIN = 8        # stated margin, in ticks (a third of P_MIN)
SLOT = SETTLE_STRUCT + MARGIN        # 38: ticks allotted to every train


def check_schedule(train_lengths):
    """Raise at build time if any train cannot finish inside its slot with the stated margin.

    Uses the worst measured tail, so it is a bound on trains already seen, not a proof about trains not yet written:
    a new opcode must be re-measured, and arm_clock_gate.py will fail until the constants above are updated.
    """
    for n in train_lengths:
        if n + TAIL_MAX + MARGIN > SLOT:
            raise AssertionError(
                f"train of {n} bits needs {n} + tail {TAIL_MAX} + margin {MARGIN} = {n + TAIL_MAX + MARGIN} ticks, "
                f"slot is {SLOT}")
    return True
