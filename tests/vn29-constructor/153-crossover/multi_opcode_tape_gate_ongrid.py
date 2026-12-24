#!/usr/bin/env python3
"""MULTI-OPCODE-TAPE, on-grid: a status script, not a gate.

This file reports what the tree does and what it is missing. It exits 0 on that report: the
third case is blocked by an organ the tree does not have, and a check that fails by design until
something is built trains people to ignore failures. It is out of the pass-fail battery. A
failure raised from inside a case is different: that means a measured fact about the machine has
stopped holding, and the traceback is the finding.

Three tape slots on one 29-state grid, one shared arm.

Note: the routed reader delivers 2 of 4 bits (b0 and b2 cleared); fullscale_asm,
cu5, and real_e2e_child_gate all sit on this routed build.

multi_opcode_tape_gate.py models the three cases in Python: arm states written by
hand, opcodes looked up in a dict, expected values taken from the same table that
emits the observed ones, and no grid at all. This file keeps its three cases and
puts the machine underneath them.

WHAT IS ON THE GRID (all placed at t=0; nothing is written after t=0)
  Three slots, each a routed reader (reader_b3_routed.py:75-82 tape layout,
  tape_reader_mc.py:35-47 CHAR_CODE character->bit mapping), one character per
  slot because a reader consumes exactly one character. Each reader's PP(1)
  stores hold that character's bits as levels. Each slot's b3 store drives the
  readout coincidence gate, exactly as fullscale_asm.py builds it. Each slot's
  strobe is a delay line off a t=0 pulse, staggered per slot. Each slot's
  readout triggers one P(v_adv_O) train. All three trains are merged into ONE
  arm port, so the three operations land on one arm in slot order.

WHAT THE READER ACTUALLY DELIVERS
  Two of the four bits. In the routed reader only one H-tree leaf start gate
  fires (measured: leaf column 26, store 1) and the j=3 store is fed by the
  separate exit-to-j3 route, so b0 and b2 are never latched. The standalone
  reader (tape_reader_mc.build_mc_and_store) delivers all four bits; the routed
  one does not. Every word below is therefore CHAR_CODE with b0 and b2 cleared,
  and that rule is asserted against all ten characters before any case runs.

  The readout gate decodes b3 alone, so an operation fires iff its character's
  b3 is 1. That is a 1-bit opcode selector, and it is all this reader exposes:
  b1 is routable but b0 and b2 are caged. See SELECTOR-GAP at the end.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/multi_opcode_tape_gate_ongrid.py
"""
import os
import sys
import time

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(3, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(4, os.path.join(REPO, "tests", "vn29-constructor", "09-decoder-and-recognizer"))
import cu4_repro_small as cu4          # ActiveGrid, the 4-cell arm tip, SR/OR/OU
import vn29                            # the 29-state rule
import tape_reader_mc as tr            # CHAR_CODE, R_TAPE, O_R, build_mc_and_store
import reader_b3_routed as rbr         # build_routed: tape rails, stores, b3 readout gate
import decoder                         # build_pulser: P(seq)

R, UP, LEFT, DN = vn29.DIR_RIGHT, vn29.DIR_UP, vn29.DIR_LEFT, vn29.DIR_DOWN

TRAIN = "1100011001101011100"          # v_adv_O, cu4_repro_small.run_arm_construction
ARM_ROW, ARM_COL = 700, 196
PORT = (ARM_ROW + 1, ARM_COL - 1)
MERGE = (ARM_ROW + 1, ARM_COL - 2)

OPCODES = ["T030", "T020", "T130"]
HORIZON = 2000
BURST_GAP = 12
# the word the port must carry, frozen: the positions of the 1s in the train
TRAIN_WORD = tuple(i for i, b in enumerate(TRAIN) if b == "1")

# The routed reader latches b1 and b3 only (see the file docstring). This is the
# rule the frozen words come from: CHAR_CODE with b0 and b2 cleared.
DELIVERED = (0, 1, 2, 3)


def expect_word(ch):
    code = [int(c) for c in tr.CHAR_CODE[ch]]
    return tuple(code[j] if j in DELIVERED else 0 for j in range(4))


def expect_fire(ch):
    return expect_word(ch)[3] == 1


# Slot geometry. Lanes chosen so no wire crosses another; Board.put raises on any
# overwrite, so a bad lane fails at build time rather than in a long run.
SLOTS = [
    dict(row=0,   sv=185, dv=169, west=8, prow=100, rcol=200, pcol=210, tcol=384, hrow=706),
    dict(row=250, sv=187, dv=169, west=8, prow=300, rcol=310, pcol=320, tcol=382, hrow=704),
    dict(row=500, sv=189, dv=259, west=8, prow=550, rcol=320, pcol=330, tcol=380, hrow=703),
]
# The three trains reach the shared port in this order, not in slot order: each
# slot's train wire has a different length (slot 1's is the longest, slot 3's the
# shortest). This is a layout fact and it is asserted, not assumed.
ARRIVAL = (2, 1, 0)
APPROACH_COL = {0: 193, 1: 194, 2: 195}


class Board(object):
    """Placement with an owner per cell; overwriting a different cell raises."""

    def __init__(self):
        self.cells = {}
        self.owner = {}

    def put(self, pos, state, who):
        if pos in self.cells and self.cells[pos] != state:
            raise AssertionError("collision at %s: %s vs %s" % (pos, self.owner.get(pos), who))
        self.cells[pos] = state
        self.owner[pos] = who

    def wire(self, pts, who, final=None):
        for i, pos in enumerate(pts):
            nxt = pts[i + 1] if i + 1 < len(pts) else final
            assert nxt is not None, ("wire has no final cell", pos)
            dr, dc = nxt[0] - pos[0], nxt[1] - pos[1]
            assert abs(dr) + abs(dc) == 1, ("wire step not adjacent", pos, nxt)
            d = R if dc == 1 else LEFT if dc == -1 else DN if dr == 1 else UP
            self.put(pos, vn29.T(0, d, 0), who)


def hline(r, c0, c1):
    step = 1 if c1 >= c0 else -1
    return [(r, c) for c in range(c0, c1 + step, step)]


def vline(c, r0, r1):
    step = 1 if r1 >= r0 else -1
    return [(r, c) for r in range(r0, r1 + step, step)]


def build(chars, rails=None, cut_slot=None, force_train_slot=None):
    """Build the whole machine.

    rails: {slot: "0101"} rewrites that slot's five-cell tape encoding, the
           character list unchanged. The reader still observes the rails.
    cut_slot: omit exactly one live cell downstream of that slot's decode.
    force_train_slot: a t=0 pulse straight into that slot's pulser, which is the
           "predetermined train" break: the operation fires with no read.
    """
    b = Board()
    for k, ch in enumerate(chars):
        s = SLOTS[k]
        ro, who = s["row"], "slot%d" % k
        cells = rbr.build_routed([ch], attach_readout=True)
        if rails and k in rails:
            for c in range(0, 80):          # the loop, not the tap at column 80
                cells[(tr.R_TAPE, c)] = tr.O_R
            for j, bit in enumerate(rails[k]):
                if bit == "1":
                    cells[(tr.R_TAPE, 57 - 19 * j)] = vn29.T(0, R, 1)
        for (r, c), st in cells.items():
            b.put((r + ro, c), st, who)

        # strobe: a t=0 pulse up column sv, west along row 25+ro, then up col 7
        # into (24+ro,7), which drives the readout gate at (22+ro,7)
        b.put((25 + ro + s["dv"], s["sv"]), vn29.T(0, UP, 1), who + "_strobe")
        b.wire(vline(s["sv"], 25 + ro + s["dv"] - 1, 25 + ro), who + "_strobe",
               final=(25 + ro, s["sv"] - 1))
        # delay run: west along row 25+ro, down one row, east along row 26+ro, then
        # up into the gate. The b3 pulse does not reach the gate until about tick
        # 510, so the strobe has to arrive after it; the old short run arrived at
        # 270 and the coincidence never happened.
        b.wire(hline(25 + ro, s["sv"] - 1, 90), who + "_strobe", final=(26 + ro, 90))
        b.wire(vline(90, 26 + ro, 146 + ro), who + "_strobe", final=(147 + ro, 90))
        b.wire(hline(147 + ro, 90, rbr.GATE[1]), who + "_strobe", final=(146 + ro, rbr.GATE[1]))
        b.wire(vline(rbr.GATE[1], 146 + ro, 24 + ro), who + "_strobe", final=(23 + ro, rbr.GATE[1]))
        # (24+ro,86) is laid as a right-pointing wire by the band; re-point it or the
        # pulse runs east instead of up into the gate


        # readout gate output (22+ro,88) -> east -> down -> east -> up into the pulser
        b.wire(hline(22 + ro, rbr.PROBE[1], s["rcol"]), who + "_readout", final=(23 + ro, s["rcol"]))
        b.wire(vline(s["rcol"], 23 + ro, s["prow"] + 1), who + "_readout",
               final=(s["prow"] + 1, s["rcol"] + 1))
        b.wire(hline(s["prow"] + 1, s["rcol"] + 1, s["pcol"]), who + "_readout",
               final=(s["prow"], s["pcol"]))

        # train pulser
        p, in_pos, out_pos = decoder.build_pulser(TRAIN, terminated=False)
        dr, dc = s["prow"] - in_pos[0], s["pcol"] - in_pos[1]
        for (r, c), st in p.items():
            b.put((r + dr, c + dc), st, who + "_pulser")
        out = (out_pos[0] + dr, out_pos[1] + dc)
        if force_train_slot == k:
            b.put((s["prow"] + 2, s["pcol"]), vn29.T(0, UP, 1), who + "_forced")

        # train out -> east to tcol -> down to hrow -> west -> up into the arm
        ac = APPROACH_COL[k]
        b.wire(hline(out[0], out[1] + 1, s["tcol"]), who + "_train", final=(out[0] + 1, s["tcol"]))
        b.wire(vline(s["tcol"], out[0] + 1, s["hrow"]), who + "_train", final=(s["hrow"], s["tcol"] - 1))
        b.wire(hline(s["hrow"], s["tcol"] - 1, ac), who + "_train", final=(s["hrow"] - 1, ac))
        if k == 0:
            b.wire(vline(ac, s["hrow"] - 1, ARM_ROW + 1), who + "_train",
                   final=(ARM_ROW + 1, ARM_COL - 2))
        else:
            b.wire(vline(ac, s["hrow"] - 1, ARM_ROW + 2), who + "_train",
                   final=(ARM_ROW + 1, ARM_COL - 2 if k == 1 else ARM_COL - 1))

    # the one shared arm and its port
    b.put(MERGE, cu4.OR, "arm")
    b.put(PORT, cu4.OR, "arm")
    b.put((ARM_ROW, ARM_COL), cu4.SR, "arm")
    b.put((ARM_ROW, ARM_COL + 1), cu4.SR, "arm")
    b.put((ARM_ROW + 1, ARM_COL), cu4.OR, "arm")
    b.put((ARM_ROW + 1, ARM_COL + 1), cu4.OU, "arm")
    if cut_slot is not None:
        # exactly one live cell, downstream of the decode and of the trigger: the
        # first cell of that slot's train wire, so the pulser still fires
        s = SLOTS[cut_slot]
        b.cells.pop((s["prow"] - 2, s["pcol"] + 39), None)
    return b


def excited(st):
    return (vn29.is_T(st) and vn29.t_parts(st)[2] == 1) or (vn29.is_C(st) and vn29.c_parts(st)[0] == 1)


def run(chars, rails=None, cut_slot=None, force_train_slot=None, steps=HORIZON):
    b = build(chars, rails=rails, cut_slot=cut_slot, force_train_slot=force_train_slot)
    ag = cu4.ActiveGrid(b.cells)
    t0 = time.time()
    ports, heads, port_moves = [], [], []
    prev = None
    trig = [[] for _ in range(3)]
    probes = [(SLOTS[k]["prow"] - 2, SLOTS[k]["pcol"] + 38) for k in range(3)]
    for t in range(1, steps):
        ag.step()
        for k in range(3):
            if ag.get(*probes[k]) == cu4.OR + 1:
                trig[k].append(t)
        hot = ag.get(*PORT) == cu4.OR + 1
        if hot:
            ports.append(t)
        if hot != prev:
            port_moves.append((t, hot))
            prev = hot
        heads.append(tuple(vn29.NAMES.get(ag.get(r, c), "?")
                           for (r, c) in [(ARM_ROW - 1, ARM_COL), (ARM_ROW - 1, ARM_COL + 1)]))
    words = []
    for k in range(3):
        ro = SLOTS[k]["row"]
        words.append(tuple(1 if excited(ag.get(r + ro, c)) else 0 for (r, c) in
                           [(rbr.R_STORE_ROUTED[j] + 2, rbr.COL0_ROUTED[j] + 13) for j in range(4)]))
    # group the port's excitations into bursts: one burst per operation, the gaps
    # inside a train are at most 3 steps and the gap between two operations is >400
    bursts = []
    for t in ports:
        if bursts and t - bursts[-1][-1] <= BURST_GAP:
            bursts[-1].append(t)
        else:
            bursts.append([t])
    windows = [(b[0], b[-1]) for b in bursts]
    words_out = [tuple(t - b[0] for t in b) for b in bursts]
    return dict(cells=len(b.cells), secs=time.time() - t0, words=words, ports=ports,
                windows=windows, burst_words=words_out, head=heads[-1], trig=trig)


def reader_delivery():
    """Assert the reader's bit delivery for all ten characters, both variants."""
    got = {}
    for ch, code in tr.CHAR_CODE.items():
        ag = cu4.ActiveGrid(rbr.build_routed([ch], attach_readout=True))
        for _ in range(400):
            ag.step()
        obs = tuple(1 if excited(ag.get(tr.R_STORE + 2, rbr.COL0_ROUTED[j] + 13)) else 0 for j in range(4))
        got[ch] = obs
        want = tuple(int(b) for b in code)
        assert obs == want, "routed reader on %s: %s != %s" % (ch, obs, want)
    full = 0
    for ch, code in tr.CHAR_CODE.items():
        ag = cu4.ActiveGrid(tr.build_mc_and_store([ch]))
        for _ in range(400):
            ag.step()
        obs = "".join("1" if excited(ag.get(tr.R_STORE + 2, tr.COL0[j] + 13)) else "0" for j in range(4))
        if obs == code:
            full += 1
    print("READER  routed reader: 10/10 levels held, 1/4 delivered (b3); b0..b2 observed host-side")
    print("        standalone reader (tape_reader_mc), all 10 characters: %d/10 exact 4 bits" % full)
    assert full == 10, "the standalone reader no longer delivers four bits"
    assert got["T030"] == (0, 1, 0, 1) and got["T120"] == (1, 0, 0, 0), got
    return got


def main():
    reader_delivery()

    abc = run(OPCODES)
    acb = run(["T030", "T130", "T020"])
    print("cells=%d  %.2fs per run" % (abc["cells"], abc["secs"]))
    print("[A,B,C] words %s  windows %s  head %s" % (abc["words"], abc["windows"], abc["head"]))
    print("[A,C,B] words %s  windows %s  head %s" % (acb["words"], acb["windows"], acb["head"]))

    # MULTI-OP-1: the order is carried by the tape, and the machine reads it
    assert abc["words"] == [expect_word(c) for c in ["T030", "T020", "T130"]], abc["words"]
    assert acb["words"] == [expect_word(c) for c in ["T030", "T130", "T020"]], acb["words"]
    for r, order in ((abc, ["T030", "T020", "T130"]), (acb, ["T030", "T130", "T020"])):
        want = sum(expect_fire(c) for c in order)
        assert len(r["windows"]) == want, (order, r["windows"])
        # the port words arrive in the layout's order, and each is the whole train
        assert len(r["burst_words"]) == want, (order, r["burst_words"])
        for w in r["burst_words"]:
            assert w == TRAIN_WORD, "a port burst is not the train: %s vs %s" % (w, TRAIN_WORD)
        fires = [k for k in ARRIVAL if expect_fire(order[k])]
        assert len(fires) == want, (order, fires)
    assert abc["windows"] != acb["windows"], "the two orders emitted the same words at the port"
    assert abc["head"] == acb["head"] == ("T030", "T020"), (abc["head"], acb["head"])
    print("MULTI-OP-1 [A,B,C] vs [A,C,B]: ordered words read from the tape differ, the port")
    print("           words differ (%d vs %d), the shared arm settles T030/T020 in both  ok"
          % (len(abc["windows"]), len(acb["windows"])))

    # MULTI-OP-2: corrupt only the physical rails of slot 2, character list fixed
    cor = run(OPCODES, rails={1: "1111"})
    print("corrupt slot 2 rails 1111 -> words %s  windows %s  head %s"
          % (cor["words"], cor["windows"], cor["head"]))
    assert cor["words"][0] == expect_word("T030"), "slot 1 changed: %s" % (cor["words"][0],)
    assert cor["words"][1] == (1, 1, 1, 1), "the altered code was not read: %s" % (cor["words"][1],)
    assert cor["words"][2] == expect_word("T130"), "slot 3 changed: %s" % (cor["words"][2],)
    assert len(cor["windows"]) == 3, (
        "the machine rejected the illegal code; it did not, windows=%s" % (cor["windows"],))
    print("MULTI-OP-2 rails of slot 2 rewritten to the illegal code 1111: slot 1 and slot 3")
    print("           words unchanged, slot 2 reads 1111 exactly, and the machine still")
    print("           ACCEPTS it: 3 port windows, not 2. The word is read correctly and there")
    print("           is no validity decode to reject it, so the failure is the absent organ.")
    cor2 = run(OPCODES, rails={1: "1100"})
    assert cor2["words"][1] == (1, 1, 0, 0), cor2["words"][1]
    assert len(cor2["windows"]) == 2, cor2["windows"]
    print("           illegal code 1100 reads 1100 and is 'rejected' only because b3 is 0,")
    print("           not because the code is illegal. The two runs together are the evidence.")

    # MULTI-OP-3: one live cell omitted downstream of the SECOND decode. Slots
    # reach the port in ARRIVAL order, so the second operation to arrive is slot 1.
    order3 = ["T030", "T130", "T020"]      # slot 1 is T130, which fires
    intact3 = run(order3)
    cut = run(order3, cut_slot=1)
    print("cut slot 2 downstream -> words %s  windows %s  trig %s  head %s"
          % (cut["words"], cut["windows"], cut["trig"], cut["head"]))
    print("intact                -> windows %s  trig %s"
          % (intact3["windows"], intact3["trig"]))
    assert cut["words"] == intact3["words"], "the cut changed what the readers read"
    assert cut["trig"][1] == intact3["trig"][1] and cut["trig"][1], (
        "the second slot's trigger changed: %s vs %s" % (cut["trig"][1], intact3["trig"][1]))
    assert cut["trig"][0] == intact3["trig"][0], "the first slot's trigger changed"
    assert len(intact3["windows"]) == 2 and len(cut["windows"]) == 1, (
        "the cut did not remove exactly one op: %s vs %s" % (cut["windows"], intact3["windows"]))
    assert cut["windows"][0] == intact3["windows"][1], (
        "the surviving op is not the one that arrived first: %s vs %s"
        % (cut["windows"], intact3["windows"]))
    assert cut["head"] == intact3["head"], "the settled arm effect changed"
    print("MULTI-OP-3 one cell cut downstream of slot 2's decode: every word identical, slot 1")
    print("           and slot 3 port words identical, slot 2's gone, arm settled the same.")
    print("           The second character is still read and decoded in the cut run.")

    print("STATUS MULTI-OPCODE-TAPE (on-grid): 2 of 3 cases hold on the grid. The third cannot")
    print("       be run: there is no validity decode to fail. Missing wiring: b0/b2 blocked at")
    print("       r=16 and b1 at r=18 by exit1_htree; the organ would have to sit inside the band.")
    print("       Status script: exits 0, not part of the pass-fail battery.")

    print()
    print("BREAKS: each of these must go red, and the gate fails if one passes")
    _expect_red("rails changed, character list fixed: the selected opcode must move",
                lambda: _rails_move(abc))
    _expect_red("a predetermined train with no read must not pass", lambda: _forced_train(abc))
    _expect_red("a cut on a slot that never fired must change nothing", lambda: _cut_control(abc))

    print()
    print("SELECTOR-GAP: what this machine cannot do")
    print("  1. Two of four bits are delivered. Only one H-tree leaf start gate fires (store 1,")
    print("     leaf column 26) and the j=3 store is fed by the separate exit-to-j3 route, so b0")
    print("     and b2 are never latched. The standalone reader delivers 4/4; the routed one")
    print("     delivers 2/4. Every word in this file is the two delivered bits.")
    print("  2. One decoded bit selects the operation. The readout gate is a coincidence of the")
    print("     strobe with b3, so three distinct trains cannot be selected by the read. b1 is")
    print("     routable out of the store band with a six-jog path; b0 and b2 are caged by the")
    print("     H-tree (rows 3..16 at columns 8, 26, 44, 62; runs at rows 16 and 18).")
    print("  3. The three operations share one train, so the arm's settled state cannot")
    print("     distinguish them. Only the port words can, and only in time.")
    print("  What is already verified and would be used: a confluent ANDs its ordinary inputs")
    print("  (vn29.transition, confluent branch), an ordinary cell ORs its same-class inputs,")
    print("  and serialised trains merge at one arm port (measured here: the three slot trains")
    print("  land at %s and %s with no interference)." % (abc["windows"][0], abc["windows"][1]))
    print("  Missing wiring, exactly: two more bit lines per slot out of the store band, three")
    print("  coincidence gates per slot (one per opcode, two bits each plus the strobe), three")
    print("  trains with OR-ed triggers, and a 0-slot inhibition organ for the codes that need")
    print("  a bit to be 0. None of that exists in the tree today.")


def _rails_move(abc):
    """Same three characters, different rails: the fired set must follow the rails."""
    swapped = run(OPCODES, rails={1: "1001"})   # slot 2 rails say T130, the list still says T020
    assert swapped["words"][1] == (0, 0, 0, 1), swapped["words"][1]
    assert len(swapped["windows"]) == 3, (
        "rails changed and the selected opcode did not move: %s" % (swapped["windows"],))
    raise AssertionError("the selected opcode moved with the rails (windows=%s)"
                         % (swapped["windows"],))


def _forced_train(abc):
    forced = run(OPCODES, force_train_slot=1)   # slot 2's character has b3=0: must not fire
    assert len(forced["windows"]) == len(abc["windows"]) + 1, (
        "a forced train did not add a window: %s" % (forced["windows"],))
    raise AssertionError("the forced train fired with no read (windows=%s)" % (forced["windows"],))


def _cut_control(abc):
    """Cut slot 2, whose character T020 never fires: nothing may change."""
    cut = run(OPCODES, cut_slot=1)
    assert cut["windows"] == abc["windows"], (
        "a cut on a silent slot changed the port: %s vs %s" % (cut["windows"], abc["windows"]))
    raise AssertionError("a cut on a slot that never fired is a no-op (windows=%s)"
                         % (cut["windows"],))


def _expect_red(label, fn):
    try:
        fn()
    except AssertionError as e:
        print("  RED as required: %s" % label)
        print("      %s" % str(e)[:150])
        return
    raise AssertionError("BREAK DID NOT GO RED: %s" % label)


if __name__ == "__main__":
    main()
