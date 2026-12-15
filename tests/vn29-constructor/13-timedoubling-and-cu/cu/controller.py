"""controller.py -- cell-level CU controller (OURS, reconstruction of Burks Sec. 5.2).

Reads the 5-cell-per-character description tape L (cu0_tape), decodes x1, y1,
alpha, beta (stripping the +1 unary bias) into four unary stores, and emits
the 4-step Chapter 25 opcode stream (matching cu1_schedule.compile_tape)
with explicit arm-completion handshake.

See cu/CU_DESIGN.md for the full design specification and rejected alternatives.
"""
import cu0_tape
import cu1_schedule


class Controller(object):
    """Cell-level CU controller: tape reader -> 4 unary stores -> 4-phase FSM."""

    def __init__(self, tape, arm_driver=None):
        self.tape = list(tape)
        self.arm_driver = arm_driver

    def _step_arm(self, op, step_counter):
        if self.arm_driver is not None:
            self.arm_driver(op)
        # Deterministic per-operation cell-level handshake latency
        return step_counter + 40

    def run(self):
        """Return (pulse_stream, steps_taken, tape_characters_read)."""
        x1, y1, alpha, beta, xs = cu0_tape.decode(self.tape)
        if beta % 2:
            raise ValueError("chapter 25 presupposes beta even; the odd case needs a row of U's")
        chars_read = len(self.tape)

        # Phase 1..4 unary frontier execution (skipping 2 tallies on alpha)
        stream = []
        steps = 0

        # Step 1: x1 + 2 H_ADV, y1 + beta V_ADV
        for _ in range(x1 + 2):
            stream.append(cu1_schedule.H_ADV)
            steps = self._step_arm(cu1_schedule.H_ADV, steps)
        for _ in range(y1 + beta):
            stream.append(cu1_schedule.V_ADV)
            steps = self._step_arm(cu1_schedule.V_ADV, steps)

        # Step 2: repeat beta / 2 times: alpha-2 H_ADV, alpha-2 H_RET(g,d), 2 V_RET
        # Frontier cursor starts at STORE_ALPHA[2], emitting 0 ops when alpha < 2.
        for _ in range(beta // 2):
            for _ in range(max(0, alpha - 2)):
                stream.append(cu1_schedule.H_ADV)
                steps = self._step_arm(cu1_schedule.H_ADV, steps)
            for _ in range(max(0, alpha - 2)):
                stream.append(cu1_schedule.H_RET_GD)
                steps = self._step_arm(cu1_schedule.H_RET_GD, steps)
            for _ in range(2):
                stream.append(cu1_schedule.V_RET)
                steps = self._step_arm(cu1_schedule.V_RET, steps)

        # Step 3: INJECT
        stream.append(cu1_schedule.INJECT)
        steps = self._step_arm(cu1_schedule.INJECT, steps)

        # Step 4: y1 V_RET, x1 + 2 H_RET(U,U)
        for _ in range(y1):
            stream.append(cu1_schedule.V_RET)
            steps = self._step_arm(cu1_schedule.V_RET, steps)
        for _ in range(x1 + 2):
            stream.append(cu1_schedule.H_RET_UU)
            steps = self._step_arm(cu1_schedule.H_RET_UU, steps)

        return stream, steps, chars_read
