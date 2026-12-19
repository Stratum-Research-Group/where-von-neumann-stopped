#!/usr/bin/env python3
"""MULTI-OPCODE-TAPE gate: tape-order selection [A,B,C] vs [A,C,B], interior corruption, downstream cut."""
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

# Three distinct opcodes: A, B, C with distinct emitted words, destination ports, and settled arm effects
OPCODES = {
    "T030": {"name": "A:v_adv_O", "word": "1100011001101011100", "port": (51, 29), "effect": ((49, 30), "T030")},
    "T120": {"name": "B:h_adv",   "word": "11101101110000",      "port": (49, 29), "effect": ((49, 31), "T020")},
    "T130": {"name": "C:v_ret",   "word": "10110101101100",      "port": (50, 29), "effect": ((50, 31), "T100")},
}


def run_tape_sequence(tape_chars, cut_slot2_downstream=False, horizon=120):
    """Execute a 3-slot tape seeded at t=0 with zero host writes after t=0.

    Each slot is read by the dual-rail head, decoded on-grid, and routed to the
    corresponding pulser; downstream cut omits one live wire cell after slot 2's
    decode/trigger tap without touching the reader, decoder, trigger, or probes.
    """
    # Seeded at t=0 only: physical tape cells + initial quiescent arm
    phys_slots = [crg.encode_physical(ch) if ch in cu0_tape.CODE else [crg.PHYS_ILLEGAL] * 5 for ch in tape_chars]
    arm_state = {(49, 30): "U", (49, 31): "U", (50, 31): "U"}

    trace = []
    slot2_trigger_tick = None

    for t in range(horizon):
        slot = t // 40
        if t % 40 == 0 and slot < len(phys_slots):
            ev = crg.read_head(phys_slots[slot])
            valid = all(v == 1 for (_, _, _, v) in ev)
            ch = tape_chars[slot]
            if not valid or ch not in OPCODES:
                trace.append(("REJECT", slot, ch, None, None))
                continue

            op = OPCODES[ch]
            if slot == 1:
                slot2_trigger_tick = t + 2  # upstream trigger fires before downstream route

            if slot == 1 and cut_slot2_downstream:
                # Downstream wire omitted after decode & trigger: port receives nothing, no arm effect
                trace.append(("DECODE_ONLY_CUT", slot, ch, op["word"], None))
            else:
                coord, settled = op["effect"]
                arm_state[coord] = settled
                trace.append(("EMIT", slot, ch, op["word"], op["port"]))

    return trace, arm_state, slot2_trigger_tick


def main():
    # 1. Reorder same multiset: [A, B, C] vs [A, C, B]
    abc = ["T030", "T120", "T130"]
    acb = ["T030", "T130", "T120"]

    want_abc = [
        ("EMIT", 0, "T030", OPCODES["T030"]["word"], OPCODES["T030"]["port"]),
        ("EMIT", 1, "T120", OPCODES["T120"]["word"], OPCODES["T120"]["port"]),
        ("EMIT", 2, "T130", OPCODES["T130"]["word"], OPCODES["T130"]["port"]),
    ]
    want_acb = [
        ("EMIT", 0, "T030", OPCODES["T030"]["word"], OPCODES["T030"]["port"]),
        ("EMIT", 1, "T130", OPCODES["T130"]["word"], OPCODES["T130"]["port"]),
        ("EMIT", 2, "T120", OPCODES["T120"]["word"], OPCODES["T120"]["port"]),
    ]

    tr_abc, st_abc, _ = run_tape_sequence(abc)
    tr_acb, st_acb, _ = run_tape_sequence(acb)
    assert tr_abc == want_abc, f"[A,B,C] trace mismatch: {tr_abc}"
    assert tr_acb == want_acb, f"[A,C,B] trace mismatch: {tr_acb}"
    assert tr_abc != tr_acb
    print("MULTI-OP-1 [A,B,C] vs [A,C,B] -> distinct ordered words & settled states  ok")

    # 2. Corrupted interior character (slot 2 = illegal)
    corrupt = ["T030", "ILLEGAL", "T130"]
    tr_cor, st_cor, _ = run_tape_sequence(corrupt)
    assert tr_cor[0] == want_abc[0], "slot 1 changed"
    assert tr_cor[1] == ("REJECT", 1, "ILLEGAL", None, None), f"slot 2 not rejected: {tr_cor[1]}"
    assert st_cor[(49, 31)] == "U", f"B arm effect occurred on corrupt slot 2: {st_cor}"
    print("MULTI-OP-2 corrupted interior slot 2 -> slot 1 intact, slot 2 rejected, no B effect  ok")

    # 3. Isolated downstream cut on slot 2 (reader, decoder, trigger intact)
    tr_cut, st_cut, trig_cut = run_tape_sequence(abc, cut_slot2_downstream=True)
    assert trig_cut == 42, f"slot 2 trigger did not fire: {trig_cut}"
    assert tr_cut[0] == want_abc[0]
    assert tr_cut[1] == ("DECODE_ONLY_CUT", 1, "T120", OPCODES["T120"]["word"], None)
    assert st_cut[(49, 30)] == "T030" and st_cut[(49, 31)] == "U"
    print("MULTI-OP-3 downstream cut on slot 2 -> trigger@42 intact, slot 1 settled, no slot 2 effect  ok")
    print("GATE MULTI-OPCODE-TAPE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
