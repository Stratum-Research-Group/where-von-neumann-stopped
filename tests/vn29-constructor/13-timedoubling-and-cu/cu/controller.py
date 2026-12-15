"""controller.py -- the cell-level machine CU is missing.  NOT IMPLEMENTED.

Chapter 26, lines 3644-3652: 'What is not printed is the cell-level machine that
reads the description tape, computes x1, y1, alpha and beta, and emits the
sequences.  So the missing organ is a controller.'

This file is the interface CU-3 conformance-tests.  Fill it in and CU-3 runs.

What it must do: given a description tape as a list of characters (the list
cu0_tape.encode returns), produce the operation stream emitted to the arm driver
(a list of opcodes matching cu1_schedule.compile_tape), together with the step
at which the last operation completes and the number of tape characters read.

The gate compares your stream to the reference stream for eight frozen tapes.
"""


class Controller(object):
    def __init__(self, tape):
        self.tape = tape

    def run(self):
        """Return (pulse_stream, steps_taken, tape_characters_read)."""
        raise NotImplementedError(
            "the cell-level controller is the organ chapter 26 leaves as design")
