"""Langton's ant, as chapter 7 states the rule.

A cell is white or black. The ant reads the colour of the cell it is on, turns right
if the cell is white and left if it is black, flips the cell, and steps forward one
cell in its new heading. That is the whole rule, and this module is the whole of it.

Headings are N=0, E=1, S=2, W=3, with y increasing downward, so N is y-1 and S is y+1.
The parity invariant of chapter 9 is a consequence of two facts about that rule: a
turn changes the heading by +-1 mod 4, so the heading's parity flips; and a step
changes x+y by exactly one, so the parity of x+y flips. Both flip together, so
(x+y) - heading (mod 2) is constant along any run. Its value is fixed by the start.

Nothing here is the project's: the project's ant lives in its own packages. This is a
faithful transcription of the printed rule, written here so the parity claim can be
checked against the rule rather than against a restatement of it.
"""

DX = (0, 1, 0, -1)
DY = (-1, 0, 1, 0)
N, E, S, W = 0, 1, 2, 3


def run(black, start, heading, steps, rule="langton"):
    """Run one ant and yield (t, x, y, heading) after each move.

    black is a set of black (or drawn) cells. rule selects the turning rule, so that a
    mutated rule can be run through exactly the same code as the real one; the mutation
    is the negative control for the parity invariant. rule="gate" is the gate lattice's
    own convention, drawn turns right, used for the chapter 9 offset rows.
    """
    black = set(black)
    x, y, d = start[0], start[1], heading
    for t in range(1, steps + 1):
        c = (x, y) in black
        if rule == "langton":
            d = (d + 1) % 4 if not c else (d + 3) % 4      # white right, black left
        elif rule == "no_turn":
            d = d                                        # steps without turning
        elif rule == "double_turn":
            d = (d + 2) % 4                              # turns twice, then steps
        elif rule == "gate":
            # the gate lattice's own convention: a drawn cell turns right, the empty
            # plane turns left (chapter 8), which is the assignment that reproduces the
            # 2002 paper's published step counts.
            d = (d + 1) % 4 if c else (d + 3) % 4
        elif rule == "flip_no_turn":
            d = d
        else:
            raise ValueError(rule)
        if c:
            black.discard((x, y))
        else:
            black.add((x, y))
        x += DX[d]
        y += DY[d]
        yield t, x, y, d


def parity_class(x, y, d):
    """The conserved quantity: (x + y) - heading, mod 2."""
    return (x + y - d) % 2


def legal_starts():
    """Four starts in the class the paper normalises to, (x+y) - heading = 0 mod 2."""
    return [(0, 0, N), (0, 0, S), (1, 1, N), (1, 1, S)]
