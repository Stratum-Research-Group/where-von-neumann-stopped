#!/usr/bin/env python3
"""Independent child body definition: reproduces 2x2, 3x2, 4x4 bodies and cites 6,329."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import cu4_repro_small as cu4

# Citation: paper/where-von-neumann-stopped.md:3703, 3811 —
# "6,329 is Nobili and Pesavento's published body" (32-state), whereas the
# assembled vn29 constructor at cf77519 is 1,528 cells.
NOBILI_PESAVENTO_BODY_CELLS = 6329


def expected_body(x1, y1, alpha, beta, xs):
    """Return exact {(r, c): state_name} dict for an alpha x beta body."""
    assert len(xs) == alpha * beta
    return {
        (x1 + i, y1 + j): xs[i * beta + j]
        for i in range(alpha)
        for j in range(beta)
    }


def main():
    # Verify exact reproduction of 2x2, 3x2, and 4x4 bodies
    cases = [
        (2, 2, ["T030", "T020", "T000", "T010"]),
        (3, 2, ["T030", "T020", "T000", "T010", "C00", "T000"]),
        (4, 4, ["T030", "T020", "T000", "T010"] * 4),
    ]
    for alpha, beta, xs in cases:
        body = expected_body(0, 0, alpha, beta, xs)
        assert len(body) == alpha * beta
        tape = cu0_tape.encode(0, 0, alpha, beta, xs)
        dec_x1, dec_y1, dec_a, dec_b, dec_xs = cu0_tape.decode(cu4.read_physical_tape(tape))
        assert (dec_x1, dec_y1, dec_a, dec_b, dec_xs) == (0, 0, alpha, beta, xs)
        assert expected_body(dec_x1, dec_y1, dec_a, dec_b, dec_xs) == body
        print(f"CHILD-DEF {alpha}x{beta} ({len(body)} cells): exact coordinate & state match  ok")

    print(f"CHILD-DEF 6,329 citation: Nobili & Pesavento 32-state body (paper:3703,3811); vn29 body=1,528")
    print("GATE CHILD-DEFINITION: PASS (3 of 3)")


if __name__ == "__main__":
    main()
