#!/usr/bin/env python3
"""CU-4  reproduction, small: 2x2 secondary automaton built from a physical 29-state tape L.

Assembles the three 29-state subsystems verified in suites 13 and 14:
  1. Physical 29-state linear tape L (5 cells/char on row -8, T010=1, U=0; OURS
     behavioural reconstruction of Figs. 31-37) read character-by-character by
     the self-marking C00+T000 scanner on row 0;
  2. Reconstructed CU controller (cu/controller.py, CU-3);
  3. Full 4-step 29-state constructing arm (reconstructed micro-sequences from
     14-retreats-and-arm-closure/verify_retreats.py; only H_ADV stage 1 and
     H_RET gamma=C00 appear verbatim in Burks) building a 2x2 secondary automaton
     at (x1, y1, alpha, beta) = (0, 0, 2, 2), injecting its starting stimulus,
     and withdrawing cleanly to the 4-cell origin tip.
  4. Offspring tape derived from the actual 2x2 cells built on the grid, written
     as a fresh physical 29-state tape, and read back through the scanner (with
     a 1-cell mutation negative control).

Run:  python3 cu/cu4_repro_small.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, HERE)

import gate
import cu0_tape
import controller
from vn29 import (C, Grid, T, U, transition,
                  DIR_RIGHT as R, DIR_UP as UP, DIR_LEFT as L, DIR_DOWN as DN)

OR, OU, OL, OD = T(0, R, 0), T(0, UP, 0), T(0, L, 0), T(0, DN, 0)
SR, SU, SL, SD = T(1, R, 0), T(1, UP, 0), T(1, L, 0), T(1, DN, 0)
QUIESCENT_SET = frozenset([U, C(0, 0)] + [T(u, a, 0) for u in (0, 1) for a in range(4)])

TRANS_MEMO = {}


def fast_trans(key):
    res = TRANS_MEMO.get(key)
    if res is None:
        res = transition(key[0], (key[1], key[2], key[3], key[4]))
        TRANS_MEMO[key] = res
    return res


class ActiveGrid(object):
    """Exact active-front stepper on vn29.transition (100% cell-exact vs Grid)."""

    def __init__(self, cells):
        self.cells = {k: s for k, s in cells.items() if s != U}
        self.active = {k for k, s in self.cells.items() if s not in QUIESCENT_SET}

    def get(self, r, c):
        return self.cells.get((r, c), U)

    def set(self, r, c, s):
        if s == U:
            self.cells.pop((r, c), None)
            self.active.discard((r, c))
        else:
            self.cells[(r, c)] = s
            if s not in QUIESCENT_SET:
                self.active.add((r, c))
            else:
                self.active.discard((r, c))

    def step(self):
        if not self.active:
            return
        cand = set(self.active)
        for (r, c) in self.active:
            cand.add((r, c + 1))
            cand.add((r - 1, c))
            cand.add((r, c - 1))
            cand.add((r + 1, c))
        cells = self.cells
        qset = QUIESCENT_SET
        updates = []
        new_active = set(self.active)
        for (r, c) in cand:
            old = cells.get((r, c), U)
            nxt = fast_trans((old, cells.get((r, c + 1), U), cells.get((r - 1, c), U),
                              cells.get((r, c - 1), U), cells.get((r + 1, c), U)))
            if nxt != old:
                updates.append(((r, c), nxt))
            if nxt not in qset:
                new_active.add((r, c))
            else:
                new_active.discard((r, c))
        for pos, nxt in updates:
            if nxt == U:
                cells.pop(pos, None)
            else:
                cells[pos] = nxt
        self.active = new_active


def build_physical_tape_reader(tape):
    """Build the 29-state physical linear tape L (5 cells/char on row -8) + scanner."""
    c = {}
    pitch = 22
    for k, ch in enumerate(tape):
        x0 = k * pitch
        if k == 0:
            c[(0, -4)] = OR
            c[(0, -3)] = OD
            c[(1, -3)] = OR
            c[(1, -2)] = OR
            c[(1, -1)] = OU
            c[(0, -1)] = OR
        c[(0, x0)] = C(0, 0)
        for col in range(x0 + 2, x0 + pitch - 3):
            c[(0, col)] = OR
        c[(0, x0 + pitch - 3)] = OD
        c[(1, x0 + pitch - 3)] = OR
        c[(1, x0 + pitch - 2)] = OR
        c[(1, x0 + pitch - 1)] = OU
        c[(0, x0 + pitch - 1)] = OR

        c[(-1, x0)] = OU
        c[(-2, x0)] = OU
        c[(-3, x0)] = C(0, 0)
        c[(-4, x0)] = OU
        c[(-3, x0 - 1)] = OL
        c[(-3, x0 - 2)] = OD
        c[(-2, x0 - 2)] = OD
        c[(-1, x0 - 2)] = C(0, 0)
        c[(-1, x0 - 1)] = SR
        c[(-3, x0 + 1)] = OD
        c[(-2, x0 + 1)] = OD
        c[(-1, x0 + 1)] = OD

        for col in range(x0, x0 + 13):
            c[(-5, col)] = OR
        c[(-5, x0 + 13)] = OU
        c[(-6, x0 + 13)] = OU
        c[(-7, x0 + 13)] = OL

        cells5 = cu0_tape.encode_char(ch)
        for j, bit in enumerate(cells5 + [1]):
            col = x0 + 12 - 2 * j
            c[(-7, col)] = C(0, 0)
            c[(-7, col - 1)] = OL
            if bit == 1:
                c[(-8, col)] = OU
        c[(-7, x0)] = C(0, 0)

    max_col = (len(tape) - 1) * pitch + 14
    for col in range(-5, max_col + 1):
        c[(-9, col)] = OL
    c[(-9, -6)] = C(0, 0)
    return c


def read_physical_tape(tape, cells=None):
    """Interrogate the 29-state physical tape L one character at a time."""
    ag = ActiveGrid(build_physical_tape_reader(tape) if cells is None else cells)
    out_chars = []
    for k in range(len(tape)):
        ag.set(0, -4, T(0, R, 1))
        fires = []
        window = 70 + 50 * k
        for t in range(window):
            if ag.get(-9, -5) == T(0, L, 1):
                fires.append(t)
            ag.step()
            if t == 0:
                ag.set(0, -4, OR)
        t0 = fires[0]
        word6 = [1 if (t0 + j) in fires else 0 for j in range(6)]
        try:
            out_chars.append(cu0_tape.decode_char(word6[:5]))
        except ValueError:
            out_chars.append("ERR")
    return out_chars


GROW_CODE = {
    "U": "", "T000": "10000", "T010": "10001", "T020": "1001", "T030": "1010",
    "T100": "1011", "T110": "1100", "T120": "1101", "T130": "1110", "C00": "1111",
}
NAME_OF = {
    U: "U", C(0, 0): "C00", OR: "T000", OU: "T010", OL: "T020", OD: "T030",
    SR: "T100", SU: "T110", SL: "T120", SD: "T130",
}
S_PORT = (0, -1)
O_PORT = (1, -1)


def drive_arm(ag, port, on_s, off_s, seq, settle=32):
    had = port in ag.cells
    orig = ag.get(*port)
    for bit in seq:
        ag.set(port[0], port[1], on_s if bit == "1" else off_s)
        ag.step()
    for _ in range(settle):
        ag.set(port[0], port[1], off_s)
        ag.step()
    ag.set(port[0], port[1], orig if had else U)


def run_arm_construction(x1, y1, alpha, beta, xs_from_tape, return_grid=False):
    """Execute the 4-step Burks construction at cell level from the 4-cell origin tip,
    taking gamma/delta states directly from `xs_from_tape` (read off physical tape L)."""
    assert len(xs_from_tape) == alpha * beta
    origin_tip = {(0, 0): SR, (0, 1): SR, (1, 0): OR, (1, 1): OU}
    ag = ActiveGrid(dict(origin_tip))

    def h_adv():
        drive_arm(ag, S_PORT, SR + 1, SR, "11101101110000")
        drive_arm(ag, O_PORT, OR + 1, OR, "11000111011")

    def v_adv():
        drive_arm(ag, O_PORT, OR + 1, OR, "1100011001101011100")
        drive_arm(ag, S_PORT, SR + 1, SR, "1101111011")

    def h_ret(g_name, d_name):
        drive_arm(ag, O_PORT, OR + 1, OR, "11110")
        drive_arm(ag, S_PORT, SR + 1, SR, "11101110001")
        drive_arm(ag, O_PORT, OR + 1, OR, "110000110101" + GROW_CODE[d_name])
        drive_arm(ag, S_PORT, SR + 1, SR, "110111" + GROW_CODE[g_name])

    def v_ret(g_name, d_name):
        drive_arm(ag, O_PORT, OR + 1, OR, "110011101011011")
        drive_arm(ag, S_PORT, SR + 1, SR, "11100111011" + GROW_CODE[g_name])
        drive_arm(ag, O_PORT, OR + 1, OR, "1100011" + GROW_CODE[d_name])
        drive_arm(ag, S_PORT, SR + 1, SR, "11011")

    # Step 1
    for _ in range(x1 + 2):
        h_adv()
    for _ in range(y1 + beta):
        v_adv()

    # Step 2: consume xs_from_tape directly in pass order (top-down, right-to-left)
    coords = []
    idx = 0
    for p in range(beta // 2):
        r_top = -(y1 + beta) + 2 * p
        r_bot = r_top + 1
        for _ in range(alpha - 2):
            h_adv()
        for col in range(x1 + 2 + alpha - 1, x1 + 3, -1):
            g_name = xs_from_tape[idx]
            d_name = xs_from_tape[idx + 1]
            idx += 2
            coords.extend([(r_top, col), (r_bot, col)])
            h_ret(g_name, d_name)
        v_ret(xs_from_tape[idx], xs_from_tape[idx + 1])
        coords.extend([(r_top, x1 + 2), (r_top, x1 + 3)])
        idx += 2
        v_ret(xs_from_tape[idx], xs_from_tape[idx + 1])
        coords.extend([(r_bot, x1 + 2), (r_bot, x1 + 3)])
        idx += 2

    built_xs = [NAME_OF[ag.get(*k)] for k in coords]
    built_ok = (built_xs == list(xs_from_tape))

    # Step 3: inject starting stimulus (Fig. 49)
    drive_arm(ag, O_PORT, OR + 1, OR, "110001")
    drive_arm(ag, O_PORT, OR + 1, OR, "1")
    drive_arm(ag, S_PORT, SR + 1, SR, "11011")

    # Step 4: withdraw arm completely
    for _ in range(y1):
        v_ret("U", "U")
    for _ in range(x1 + 2):
        h_ret("U", "U")

    origin_ok = all(ag.get(*k) == v for k, v in origin_tip.items())
    allowed = set(coords) | set(origin_tip.keys())
    debris = [k for k, v in ag.cells.items() if v != U and k not in allowed]
    if return_grid:
        return built_ok, origin_ok, len(debris), built_xs, ag
    return built_ok, origin_ok, len(debris), built_xs


def main():
    gate.header("CU-4", "reproduction, small (one 2x2 secondary automaton)",
                "chapter 26, lines 3657-3661: physical 29-state tape L -> CU-3 -> 4-step arm")
    xs = ["T030", "T020", "T000", "T010"]
    parent_tape = cu0_tape.encode(0, 0, 2, 2, xs)

    # 1. Read physical 29-state tape L
    read_chars = read_physical_tape(parent_tape)
    tape_ok = (read_chars == parent_tape)

    # 2. Controller compiles opcode stream
    import cu1_schedule
    want_stream = cu1_schedule.compile_tape(parent_tape)
    stream, steps, chars_read = controller.Controller(read_chars).run()
    ctrl_ok = (chars_read == len(parent_tape) and stream == want_stream)

    # 3. 29-state arm builds the 2x2 secondary automaton directly from decoded tape xs
    x1, y1, alpha, beta, xs_from_tape = cu0_tape.decode(read_chars)
    built_ok, origin_ok, debris, built_xs = run_arm_construction(x1, y1, alpha, beta, xs_from_tape)

    # 3b. Sensitivity check: changing X[3] from T010 to T120 changes the built cell on the grid
    alt_tape = cu0_tape.encode(0, 0, 2, 2, ["T030", "T020", "T000", "T120"])
    ax1, ay1, aa, ab, alt_xs = cu0_tape.decode(read_physical_tape(alt_tape))
    _, _, _, alt_built_xs = run_arm_construction(ax1, ay1, aa, ab, alt_xs)
    xs_wired_ok = (alt_built_xs != built_xs and alt_built_xs == alt_xs)

    # 3c. Non-2x2 decoded dimensions: 3x2 and 4x4 (even beta)
    xs_3x2 = ["T030", "T020", "T000", "T010", "C00", "T000"]
    t32 = read_physical_tape(cu0_tape.encode(0, 0, 3, 2, xs_3x2))
    d32 = cu0_tape.decode(t32)
    b32, o32, deb32, _ = run_arm_construction(*d32)
    dim32_ok = (d32[2] == 3 and d32[3] == 2 and b32 and o32 and deb32 == 0)

    xs_4x4 = ["T030", "T020", "T000", "T010"] * 4
    t44 = read_physical_tape(cu0_tape.encode(0, 0, 4, 4, xs_4x4))
    d44 = cu0_tape.decode(t44)
    b44, o44, deb44, _ = run_arm_construction(*d44)
    dim44_ok = (d44[2] == 4 and d44[3] == 4 and b44 and o44 and deb44 == 0)

    # 4. Derive offspring tape from the actual built grid cells, write a fresh
    #    physical 29-state tape L_offspring, and read it back through the scanner
    offspring_tape = cu0_tape.encode(0, 0, 2, 2, built_xs)
    offspring_read = read_physical_tape(offspring_tape)
    offspring_ok = (offspring_read == parent_tape)

    # 5. 1-cell mutation negative control via the SAME read_physical_tape function
    mut_cells = build_physical_tape_reader(offspring_tape)
    mut_pos = next(k for k, v in sorted(mut_cells.items()) if k[0] == -8 and 4 <= k[1] <= 10 and v == OU)
    mut_cells[mut_pos] = U
    mut_chars = read_physical_tape(offspring_tape, cells=mut_cells)
    diff_count = sum(1 for a, b in zip(mut_chars, parent_tape) if a != b)
    mut_detected = (diff_count == 1)

    checks = [
        ("physical 29-state tape L read (chars)", len(parent_tape), len(read_chars), tape_ok),
        ("CU-3 controller stream from physical L", len(want_stream), len(stream), ctrl_ok),
        ("2x2 secondary cells built from tape xs", True, built_ok, built_ok),
        ("X-char change (T010->T120) changes grid", True, xs_wired_ok, xs_wired_ok),
        ("decoded 3x2 and 4x4 bodies built, 0 debris", True, dim32_ok and dim44_ok, dim32_ok and dim44_ok),
        ("arm withdrawn to origin, 0 debris", 0, debris + (0 if origin_ok else 1), origin_ok and debris == 0),
        ("offspring physical tape read-back == parent", True, offspring_ok, offspring_ok),
        ("1-cell mutation differs at 1 of 18 chars", 1, diff_count, mut_detected),
    ]
    return gate.run("CU-4", checks)


if __name__ == "__main__":
    sys.exit(main())
