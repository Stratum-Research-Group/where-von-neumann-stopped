# Provenance ledger

One row per organ. This is the file the paper cites for which parts are von Neumann's
drawings and which are ours. Columns:

- **figures**: where in Burks (1966) the organ is specified
- **class**: fixed / parametric / schematic, from the counted inventory
- **seen**: whether I have looked at the page image myself, and at what resolution
- **params**: for a parametric organ, the k and u actually chosen, because the figure
  does not fix them
- **status**: transcribed / validated / design
- **provenance**: HIS (transcribed from a drawing) or OURS (designed from prose)

| organ | figures | class | seen | params | status | provenance |
|---|---|---|---|---|---|---|
| constructing arm head | 44(b), 44(c) | fixed | yes, 600 dpi | - | transcribed; quiescent 40 steps, no drift | HIS |
| constructing arm head | 44(a) | fixed | yes, 600 dpi, **unread** | - | not transcribed: label overlaps the cell | HIS |
| constructing arm horizontal advance | 45(a), 45(b) + p. 274 prose | fixed frames + printed sequence | yes, 600 dpi | sequence 11101101110000 | VALIDATED: driving the book's own sequence into s reproduces every effect the prose names. My reading of the 45(b) drawing was wrong and the prose is right | HIS |
| constructing arm vertical advance | 46(a),(b),(c) | fixed frames | yes, 600 & 1200 dpi | decode confirmed; 44(c) stem | transcribed and driven: as printed at cropped 3 ports matches 2/5 on (b) and 2/5 on (c); (b) reached 5/5 by 1,142/7,770 two-port feeds and (c) 5/5 from out-of-crop (-1,0)/(0,-1) (`probe01_arm46_schedule.py`); on continuous 44(c) vertical stem with explicit A2 kill+special-up (`1100011001101011100` into o, `1101111011` into s) reaches 6/6 (`14-retreats-and-arm-closure/verify_retreats.py`) | HIS (frames) / OURS (schedule repair) |
| constructing arm retreat with gamma-delta | 47, 48 | fixed frames + p. 275/277 prose | yes, 600 & 1200 dpi | all 10x10=100 (gamma,delta) pairs | VALIDATED on full 6-cell 44(b) horizontal tip for Fig. 47 (`11110`, `11101110001`, `110000110101+d`, `110111+g`, p. 275 `1101111111` exact, 6/6 all stages, 100/100 quiescent pairs); VALIDATED with 600-dpi single->double arrow adjudication on 44(c) vertical tip for Fig. 48 (`110011101011011`, `11100111011+g`, `1100011+d`, `11011`; base 38 bits, 47 bits for 4+5-bit pair matching p. 277, 100/100 pairs; `verify_retreats.py`) | HIS (Fig. 47) / HIS+OURS arrow adjudication (Fig. 48) |
| arm starting stimulus, operation | 49, 50 | fixed frames + p. 285/370 prose | yes, 600 dpi | ordinary & special exit e | Fig. 49 transcribed and driven: literal mixed-class 600-dpi reading fails (tip left T120); class-consistent triple (`110001` o, `1` o, `11011` s for ordinary e; `11100` o, `1` s, `11011` o for special e) fires e into (x1+1/2,y1+1/2) and restores tip (`verify_retreats.py`). Fig. 50 is not-to-scale schematic | HIS+OURS class adjudication (Fig. 49) / OURS (Fig. 50) |
| crossing organ | 42(a) | fixed | yes, 600 dpi | - | transcribed as 8x8, 64 cells, ports a1 b2 a2 b_j; not yet run | HIS |
| crossing organ clock | 42(b) | fixed | yes, 600 dpi | - | VALIDATED: oscillates unaided from the printed initial state, every cell period 2, two trains in antiphase, exactly the 101010 / 010101 the book states | HIS |
| state organ SO | 43 | hybrid, not fixed | yes, 600 dpi | PP(1) parameters | periphery drawn, interior is two Alternate PP(1) blocks; class corrected | HIS |
| direct-process configuration | 12 | fixed | yes, 600 dpi | - | transcribed and validated, 8 frames for 8 | HIS |
| pulser | 15, 16 | parametric | yes, 600 dpi | k, u not yet chosen | pending | HIS |
| periodic pulsers | 17-20 | parametric | no | - | pending | HIS |
| decoder D | 21, 22 | parametric | no | - | pending | HIS |
| triple-return counter | 23, 24 | parametric | no | - | pending | HIS |
| 1 vs 10101 discriminator | 25 | parametric | no | - | pending | HIS |
| recognizer R | 26 | parametric | no | - | pending | HIS |
| coded channel | 27-30 | parametric | no | - | pending | HIS |
| static-dynamic converter | 53 | schematic | yes, 600 dpi | - | blocks Stop_i Start_i D_i PP Delay; class settled | HIS |
| tape unit MC + L | 31-37 | schematic | no | - | design | OURS |
| RWE | 39 | schematic | yes | - | design | OURS |
| control organ CO | 40 | schematic | no | - | design | OURS |
| RWEC | 41 | schematic | yes | - | design | OURS |
| construction unit CU | 50, 54-56 + Sec. 5.2 prose | block diagram | yes | - | design | OURS |

## Count, after opening three of the caption-only rows

| class | organs | verified by page image |
|---|---|---|
| cell-level, fixed, transcribable as printed | 3 | 3 |
| cell-level, parametric with ellipses | 7 | 1 (Fig. 16) |
| hybrid: cell periphery, sub-blocks inside | 2 | 2 (Figs 43, 53) |
| organ-level schematic, no cells | 4 | 2 (Figs 39, 41) |
| block diagram of the whole machine | 1 | 1 |

Two rows moved when opened, both downwards. The state organ (Fig. 43) was filed as fixed
on the caption and is not: its periphery is cells but its interior is two Alternate PP(1)
blocks. The static-dynamic converter (Fig. 53) was unclassified and is a schematic of four
channels built from Stop, Start, a decoder, a PP and a Delay block.

Of eighteen organs, three transcribe as printed. That number went down, not up, and it is
the one the paper should use.

## Two rows deserve their own note because they are the ones a reader will query.

**44(a) is recorded as unread, not transcribed.** In the scan the label `s'/o` and the
stroke that marks the special element overlap the cell itself, so the cell's state cannot
be read with confidence at 600 dpi. It is the same head as (c) cut short, and it is
tempting to fill it in from (c). It is not filled in. A parts bin with a guessed cell in
it is worse than a parts bin with a gap in it, because the gap is visible and the guess is
not.

**The five schematic organs are marked OURS, not HIS.** That is not a claim of originality
for its own sake: it is the consequence of the inventory. Figures 37-41 give sub-blocks and
delays, not cells, so any cell-level version of them is a design decision that has to be
recorded and defended as such. The same goes for CU.

## Decoding the symbol strings: hypothesis, not result

Figures 45 to 50 write a pulse sequence as the string of quiescent states it produces. Page
275 gives the sequence for each single state, so a symbol string decodes by substituting:

| symbol | sequence | | symbol | sequence |
|---|---|---|---|---|
| ordinary right | 10000 | | special right | 1011 |
| ordinary up | 10001 | | special up | 1100 |
| ordinary left | 1001 | | special left | 1101 |
| ordinary down | 1010 | | special down | 1110 |
| confluent | 1111 | | U (kill) | 1 |

Figure 45's string decodes to 11101101110000 under this table, and that is exactly the
sequence printed in the prose on p. 274, so the substitution is confirmed for those five
symbols at least.

**Confirmed for U too.** The prose says "1 changes cell B2 from special-up to U",
which gives U = 1, but that has not been tested against a printed sequence containing a U.
Figure 46(b) and the retreat figures both contain U, so the vertical advance and the retreats
are not driven until that is settled. Decoding them now and reporting a negative would
confuse a wrong decode with a wrong organ, and the difference matters.

Figure 46's strings, transcribed but not driven: (b) U, up, left, down, up into o or o';
(c) U, special-right, U, special-right into s or s'.

## Where tonight ended

Two organ behaviours reproduced from the book: the constructing arm's horizontal advance,
driven with von Neumann's own printed sequence 11101101110000, and the crossing organ's
clock, which needs no driving at all.

Two stopped with named causes: the arm's vertical advance (each sub-sequence changes one
cell in the printed order, which confirms the strings are schedules, but the states produced
are not the named ones, so the drive is not yet right) and the retreat (C1 cannot be
destroyed by the head as transcribed, because the only cell pointing at it is special and
special cannot kill special).

One flaw in my own method caught and recorded: scoring an organ drive by how many cells match
the target frame gives a high score to a drive that changes nothing. From here, score the cell
that is supposed to change.
