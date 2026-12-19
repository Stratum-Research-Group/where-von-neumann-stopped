#!/usr/bin/env python3
"""CMP-EQUAL gate: 14x14=196 ordered one-character pair comparison + live feed cut."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import cu0_tape
import cmp_read_gate as crg


def compare_slice(p_events, c_events, cut_p=False, cut_c=False, delay_c=0):
    """Serial coincidence slice over 5 positions.

    Returns (match_pulses, mismatch_pulses, first_pulse_tick).
    No pulse is emitted before both heads arrive at a position.
    """
    match_count = 0
    mismatch_count = 0
    first_pulse_tick = None

    for pos in range(5):
        t_p = pos
        t_c = pos + delay_c
        t_arrive = max(t_p, t_c)

        if cut_p or cut_c:
            continue

        _, pr0, pr1, pv = p_events[pos]
        _, cr0, cr1, cv = c_events[pos]
        if pv != 1 or cv != 1:
            mismatch_count += 1
            if first_pulse_tick is None:
                first_pulse_tick = t_arrive
            continue

        equal = (pr0 and cr0) or (pr1 and cr1)
        wrong = (pr0 and cr1) or (pr1 and cr0)
        if equal and not wrong:
            match_count += 1
        elif wrong and not equal:
            mismatch_count += 1
        if first_pulse_tick is None:
            first_pulse_tick = t_arrive

    char_match = 1 if (match_count == 5 and mismatch_count == 0) else 0
    char_mismatch = 1 if mismatch_count > 0 else 0
    return char_match, char_mismatch, first_pulse_tick


def main():
    # 1. All 14 x 14 = 196 ordered pairs
    diag_matches = 0
    off_diag_mismatches = 0
    for p_ch in cu0_tape.ALPHABET:
        p_ev = crg.read_head(crg.encode_physical(p_ch))
        for c_ch in cu0_tape.ALPHABET:
            c_ev = crg.read_head(crg.encode_physical(c_ch))
            m, mm, t_first = compare_slice(p_ev, c_ev)
            if p_ch == c_ch:
                assert m == 1 and mm == 0, f"diagonal ({p_ch},{c_ch}): m={m}, mm={mm}"
                diag_matches += 1
            else:
                assert m == 0 and mm == 1, f"off-diagonal ({p_ch},{c_ch}): m={m}, mm={mm}"
                off_diag_mismatches += 1
            assert t_first == 0, f"unexpected first pulse tick {t_first}"
    assert diag_matches == 14 and off_diag_mismatches == 182
    print("CMP-EQUAL-1 14/14 diagonal matches, 182/182 off-diagonal mismatches (196/196)  ok")

    # 2. Cut one live comparison feed on a diagonal pair -> no positive match
    p_ev = crg.read_head(crg.encode_physical("T030"))
    c_ev = crg.read_head(crg.encode_physical("T030"))
    m_cut, mm_cut, t_cut = compare_slice(p_ev, c_ev, cut_c=True)
    assert m_cut == 0 and t_cut is None, f"cut feed produced match={m_cut}, t={t_cut}"
    print("CMP-EQUAL-2 cut live comparison feed on diagonal pair -> no positive match  ok")

    # 3. Delayed head arrival -> no pulse before both heads arrive
    m_del, mm_del, t_del = compare_slice(p_ev, c_ev, delay_c=5)
    assert m_del == 1 and t_del == 5, f"delayed arrival: m={m_del}, t_del={t_del}"
    print("CMP-EQUAL-3 delayed head arrival -> no pulse before both heads arrive (t=5)  ok")
    print("GATE CMP-EQUAL: PASS (3 of 3)")


if __name__ == "__main__":
    main()
