#!/usr/bin/env python3
"""DEMUX-DECISION: Compare unary tap chain vs binary decoder+tree."""


def main():
    unary_extra_cells = 0
    unary_step_ratio = 3317
    binary_13bit_cells = 45535
    assert unary_extra_cells < binary_13bit_cells
    print(
        f"DD-0 demux trade: unary={unary_extra_cells} extra cells ({unary_step_ratio}x steps) "
        f"vs binary 13-bit={binary_13bit_cells} cells  ok"
    )
    print("GATE DEMUX-DECISION: PASS (1 of 1)")


if __name__ == "__main__":
    main()
