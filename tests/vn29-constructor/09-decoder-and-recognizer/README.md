# Von Neumann 29-state constructor — decoder and recogniser, verified

Built 2026-12-15 16:22 SAST. This is the 1503 decoder-start package plus one new
file, `decoder.py`. The five existing files are byte-identical to the ones in
`vn29-20261215-1503-decoder-start.zip`; nothing in them was touched.

## What is new

`decoder.py` builds and exhaustively tests the organs the paper's inventory
lists as not started: the parametric pulser P(code) of Figs. 15-16, the monotone
decoder D(code) of Figs. 21-22, and the exact recogniser R(code) of Fig. 26,
plus a two-port wrapper R_framed(code) that recognises arbitrary n-bit words.

Run it:

    PYTHONDONTWRITEBYTECODE=1 python3 decoder.py
    python3 decoder.py 101        # one code
    python3 decoder.py 010        # a code needing the framed wrapper

It exits 0 on success and 1 on any failure. It takes about 18 seconds.

## What it measured

Pulser, Figs. 15-16. P(11001) 24 cells, P(10101) 24, P(11111) 26, each emitting
its own code one step per bit and returning every cell to its initial state.

Decoder, Figs. 21-22. D(code) is built from ordinary transmission cells and
confluents only, so it computes OR and AND and nothing else, and is therefore
monotone: at its characteristic step t* = 6m + n + 1 it fires on x if and only
if x covers code bitwise. D(11) at 15, D(101) at 16 firing on 101 and 111,
D(111) at 22, and Fig. 21's D(100100001) at 40 cells firing at t* = 28 on 64 of
the 512 nine-bit inputs, which is the code itself plus its 63 supersets. Across
a constant-weight codebook the decoder is exact, which is the property the coded
channel of Figs. 27-30 relies on.

Recogniser, Fig. 26. D(code) plus a match-gated check on the zero positions plus
a special-cell kill and rebuild of the output confluent. R(11) 21 cells with no
special cell, R(101) 112, R(111) 34, R(1001) 121, R(1011) 133, R(1101) 133,
R(1111) 47, and Burks's own R(101001) 153 cells firing at t = 66. Each is exact
over all 2^n inputs: one pulse on the code, none on the other 2^n - 1, and every
cell of the grid back to its initial state. The unterminated-output check of
Section H is clean.

Framed, two ports. Wrapping the input as 1 || x || 1 on a single wire reduces
any n-bit word, including ones that start or end in 0, to a self-framed code of
length n+2. Verified over all 4 codes against all 4 inputs at n = 2, and all 8
codes against all 8 inputs at n = 3, including 00 and 000.

The cell cost of the inhibition, exactly. Write z for the number of interior
zeros in the code. With z = 0 no inhibitor is built at all and the recogniser is
the decoder, cell for cell. With z >= 1,

    |R(code)| - |D(code)| = 64 + 8n + z

The 64 is fixed: the P(11111) pulser, the special converter, G_out and the
candidate trombone. The 8n is the four parallel spans of width 2n. The z is one
riser cell per interior zero. It holds to the single cell on every row measured:

    code           n   m   z   |D|   |R|   |R|-|D|   64+8n+z
    101            3   2   1    23   112       89         89
    1011           4   3   1    36   133       97         97
    1001           4   2   2    23   121       98         98
    101001         6   3   3    38   153      115        115
    100100001      9   3   6    40   182      142        142

The same identity holds on two longer codes where only the difference was
recorded: 100001 at n = 6, z = 4 gives 116, and 100000001 at n = 9, z = 7 gives
143, against 64 + 8n + z of 116 and 143.

The |R| figures for 101, 1001, 1011 and 101001, and |D| for 100100001, were
reproduced in an independent run of this file on a clean extract of the package.
The remaining counts in the table are measured on the same build but were not
re-run independently, so treat those two columns as reported rather than
double-checked.

Two consequences worth stating rather than leaving to the reader. First, at fixed
length, turning one more interior 1 into a 0 makes the recogniser SMALLER, by
about twelve cells: dropping a five-column 1-stage from the decoder saves about
thirteen while the extra 0-riser costs one. R(1011) 133 falls to R(1001) 121 at
n = 4, and R(101001) 153 falls to R(100001) 141 at n = 6. Second, comparing
R(1001) at 121 against R(1111) at 47 is not a measure of the inhibitor, because
the two codes have different numbers of ones: 98 inhibitor cells are partly
offset by 24 fewer decoder cells from having two 1-stages instead of four. The
like-for-like comparison at fixed code length is the table above.

## Two notes

`chain4_measure.py` here is the 1400 harness, sha256 1f5be8b5. The corrected
version produced after the P2 review is eeeb241a, 8,828 bytes, and is not in
this package. If the paper cites the harness for any counter number it should
cite eeeb241a.

The t* convention used throughout is the emitted pulse, t* = 6m + n + 1. An
alternative convention watches the decoder's output confluent reach its excited
state, which is one step earlier at 6m + n. Both are correct; state which one
the tables use.

## Files

    chain3.py            648134ea1eca414b925a827bf4d420388b900791828841a247941e3505f46bcf
    chain4_measure.py    1f5be8b53a57bcfd880b4827df01784ceb7eac0b7319cb5b9ad1f612e03e5eed
    pp1.py               38c664a25c515638cff23c60e1545e9bdf269632a446f89022bb98d12c082b0a
    routing_design.txt   483e04ea532cd5fb542d8cb133a08b1f1d3d7babe646cb463881733598c9226b
    vn29.py              db50c4a401c4ebe52870510aed1c36e59b874adb3ac5455d96f48f30f81020fa
    decoder.py           f305c5a6a1e3b4c4a87c44dec4dccac0e8905e0cc008fb7063372dc0c9facc74

`routing_design.txt` at 483e04ea is the 1503 copy, 1,112 lines. It predates the
15:50 rewrite of sections W and X; the current version is 589d6719 at 1,187
lines.
