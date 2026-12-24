# Open items

Things the tree claims, or is named as checking, that it does not yet back. Each entry says what
the claim is, what the tree actually contains, and what would close it. Nothing here is a finding
about the paper's mathematics: an open item is a missing artifact, not a wrong number.

The defect that puts most items here: **a check that takes its expected value from the same source
as the value it is checking verifies nothing.** It is the third instance of this defect found in
this repository, after the Lean gate and the challenge suite. Where a check is supposed to read a
result, it must read the result, not the run that was supposed to produce it.

**A standing caution, from two withdrawals in one night.** A negative from one search is not a claim
about the object, and a result on one input is not a claim about four. Both sentences in this file
came from breaking that rule: "the AND writes nothing" generalised one input pair, and "the paper's
chain was never built" generalised one search's envelope. Before writing either form, run the object
or say which envelope the search covered.

## Closed

### 1. Chapter 14's two-write-copy count: closed

**The claim.** Chapter 14, lines 1707 to 1729 of `paper/where-von-neumann-stopped.md`: the search
enumerated 5,000,000 self-avoiding walks, and "on that criterion 8,050 of the 5,000,000 do write two
pairs"; with the exit fixed to the right edge and the copy test fixed to the left bit, the count is
zero, "zero on the two pure inputs and zero on both mixed ones". `[bound]`

**What backs it.** `repro/search_two_write_copy.c` with `repro/out/item3_body_search.txt` gives the
8,050 and the zero for the two pure inputs. The mixed inputs are backed by
`repro/copytable/item04_search_farside_copytable.c` with `copytable/results/item04_farside.txt`,
committed at `dde4847` and printing zero for all three counts, and by
`repro/copytable/item04_search_two_write_copy_copytable.c`, which prints 8,050 with the 01-to-00 copy
table added.

**What was wrong here, and what fixed it.** The file named `repro/verify_item3_clean_copy.py`
verified nothing: thirteen lines, an import, and a question in a docstring, with no assertion. It is
now `repro/scratch_item3_clean_copy_note.py` and says so in its first line.

This entry first said the mixed-input program was only in the emailed package. That was wrong: it
was committed at `dde4847`. The claim in `docs/paper-artifact-audit-20261220.md` that neither
program is in the tree is stale for this tree and should be read against `repro/copytable/`.

**What was added.** `repro/search_two_write_copy_four_inputs.c` with
`repro/out/item3_body_search_four_inputs.txt` is an independent implementation that simulates all
four input pairs, `(0,0)`, `(0,1)`, `(1,0)` and `(1,1)`, under both exit criteria. It first
reproduces the tree's two numbers and exits non-zero if it cannot: 8,050 on the any-wall exit, 0 on
the right edge with the left-bit copy test. On the four-input left-bit test, where a pair must read
`(0,0)` under `(0,0)` and `(0,1)` and `(1,1)` under `(1,0)` and `(1,1)`, the count is 0 under both
exit criteria. So the zero does not depend on the exit fix: the copy test alone removes every walk.

## Absolute paths left in the tree, deliberately

Seven lines in the tree contain an absolute home path, and they stay:

- one comment, `scripts/build_logos.py:21`, naming where the reference logo dimensions came from;
- one sentence in `docs/vn29-build-record-20261222.md:37`, a dated record of what was removed;
- five lines inside two recorded probe results,
  `tests/vn29-constructor/11-arm46-and-crossing42a-probes/repro/probe01_tier3.txt` and
  `probe02_results.txt`.

The first two are prose about paths. The other five are inside recorded output: a result file is a
historical artifact, and rewriting a path in it would be falsifying the record. Code paths are all
built from the file's own location, which is what the 152-path fix did, and that count is unchanged.

## Figures 8 and 9: eight cells of the digitisation are corrected, by a run

**What is backed.** `scripts/figures/gate_grids.py` draws both gates from `antlib.GATES` in the
committed palette, checks its own PNG cell for cell, and compares every cell with the committed
digitisation, which is kept at
`tests/vn29-constructor/01-stage2-figure-fidelity/gate_transcriptions/`. The direction colouring is
reproducible and checked. The hatched breaks and the 600 dpi remain provenance with no artifact in the
tree, and the captions keep that claim on the author's word.

**The eight cells.** Four per gate, and they are the output register's cells. In the AND, rows 20 and
21 at columns 9 and 10: the digitisation has blue above tan, the library tan above blue. In the NOT,
rows 11 and 12 at the same two columns, the same swap.

**What settles them, and it is a run, not a preference.** `gate_grids.py` builds each gate from the
digitisation's reading, flipping those four cells, and runs every input under `antlib` beside the
library's body:

    AND, library:       124, 124, 132, 224 steps, outputs (0,0), (0,0), (0,0), (1,1)
    AND, digitisation:  124, 124, 132, no exit on 11, 200,000 steps
    NOT, library:       76, 48 steps, outputs (1,1), (0,0)
    NOT, digitisation:  144, 48 steps, input 0 reads (0,0), which is the wrong answer

So the digitisation misread the output register in both gates, the same swap in each, and the
library's body is the corrected one. The script asserts both halves of that on every run: the
library's step counts are the paper's, and the digitisation's reading fails to compute.

**What is drawn.** The figure draws the corrected body. The reference copies keep the digitisation as
it was, so the correction is visible rather than silent. What is still open is a clause in the
captions: their phrase "coloured by the arrow direction the digitiser recorded" is now true of the
drawing except at those eight cells, and the author's wording for that is what closes it.

## A caption number that a run does not reproduce

### 5. Figure 13's swept width: measured, 10 at all 104 phases

**The claim.** Figure 13's caption: "the swept width is 10.000000 cells at every phase (chapter 20)",
and chapter 21's statement that the swept set is a band 7.071068 cells wide perpendicular to the
drift.

**What the run says.** `scripts/figures/ant_highway_readset.py` projects each phase's read set on the
drift-normal axis, x+y in the library's coordinates where the drift is (-2,+2), and takes the extent
as the difference between the largest and smallest projection. It is 10 at every one of the 104
phases, and 10 / root 2 = 7.071068 is the band width chapter 21 gives. Both are printed and the extent
is asserted.

**What went wrong first, recorded.** The first measurement here was the read set's bounding box in x
and in y, which gives 8, 7 and 6 across the phases, and it was written up as the caption being
unbacked. That was the wrong quantity: the caption names the extent normal to the drift, and chapter
20 defines it three lines above the caption. The lesson is at the top of this file.

## Blocked on an artifact the tree does not have

### 2. Figure 12, the tree against the merge: blocked on the colour and merge packages

**The claim.** Chapter 18's two reusable tapes, drawn as cells against bits: the 2^N tree at 3, 12,
37, 102, 263 and 648 cells, the merged corridor at 11, 22, 33, 44, 55 and 66, with the merge cheaper
from three bits up. The caption's source line names the colour and merge packages of messages
`1a275aa51df3fefb` and `1a275ae59dce5a61`.

**What the tree contains.** The caption's numbers, and nothing that produces them. No builder for
either tape, no measured table, and neither package among the retrievable attachments.

**Why there is no generator.** A script here could only plot six constants. It would pass its own
check for ever and verify nothing, which is the defect this file exists to record.

**What would close it.** Commit the two packages, or a table of the measured cell counts with the
run that produced it, then write the generator against that.

### 3. Figure 10, the NAND chain: closed on the paper's own route

**What was claimed.** The chain of AND, NOT and Copy at 292, 292, 300 and 364 steps, with AND at
124, 124, 132, 224, NOT at 76 and 48, and Copy at 108 and 144.

**What closed it.** The paper's own route, run in the tree. `chain_verify.py` in
`tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/repro/antmachine_pkg/antmachine.zip`
assembles the drawn AND at (0,0) and the drawn NOT at (0,21) on one grid, routes the corridor by
breadth-first search over ant-legal turn-only paths, and runs one continuous ant from (0,5) east. It
prints a 48 to-right-cell, 93-path-cell corridor, which is 92 steps, and NAND at 292, 292, 300 and
364 with the output correct on all four rows: chapter 9's table exactly. `scripts/figures/nand_chain.py`
calls that package's `place`, `bfs_corridor` and `run_circuit` rather than restating them, prints the
four rows, asserts them against chapter 9, and draws the circuit. Figure 10 is that drawing.

The corridor is 48 cells and 92 steps and it is not an outside-only path: it wraps the left side and
threads the empty cells around the second gate, which is why a search confined to the outside route
finds nothing while the route itself runs.

**The second circuit, kept as a comparison.** The drawn AND with a 23-cell, 44-step descent at zero
columns of horizontal wrap and the redrawn 29-column right-to-left NOT computes at 553, 553, 561 and
441 (`results/verified_open_items_2_to_7.json` item 3; chapter 9's own paragraph). It is cheaper in
the corridor, 44 steps against 92 and no horizontal wrap at all, and dearer overall, because the
redrawn NOT takes 385, 385, 73 and 173 against 76, 76, 76 and 48. Figure 10 draws the paper's route
and its caption carries both, with the comparison in the text rather than in the drawing.

**A withdrawn claim, recorded.** An earlier version of this entry, and the caption committed with the
first version of Figure 10, said the paper's 292 route "was never built" and that its numbers
belonged to a construction that does not exist here. That was wrong, and the run above is what
settles it. The claim generalised from a search that had failed inside one envelope, and the same
mistake is recorded twice in this file (see the standing caution at the top).

### 4. Where a gate writes its answer: answered by measurement

**The question.** Whether a gate writes its answer into the register pair the paper names, or
whether the answer lives in the ant's timing and path alone.

**The answer.** It writes it into the pair. Diffing each gate's final lattice against its initial
state, four inputs each:

- AND, output pair (9,21),(10,21): final values (0,0), (0,0), (0,0), (1,1) for 00, 01, 10, 11. On
  the 11 case the ant writes both cells, at steps 160 and 161. On the other three it never reaches
  them and leaves them at their initial 0, which is also the answer.
- Copy, same pair: (0,0), (0,0), (1,1), (1,1), the left bit carried to both cells.
- NOT, output cells (9,12),(10,12): written at 51 and 52 for input 0, left at 0 for input 1.

**A withdrawn claim, recorded.** An earlier entry here said the AND writes nothing into that pair.
That was drawn from the 00 case alone and it was wrong; the four-input diff above is what settled
it.

**What is still not known: the corridor.** The paper's described route is a connected path of 72
cells: (29,5) down to (29,35), west along row 35 from x 28 to -2, up column -2 to row 27, then
(-1,27) and (0,27). A beam search over the ant's own turn rule, 4,000 states wide and 140 steps
deep, with the gates' cells fixed and the search confined to that route plus every cell within one
of it (222 cells), finds no corridor that delivers the ant to (0,27) heading east. Outside that
envelope it finds one in two seconds: 38 cells, 80 steps, over the top of the second gate. Run as
one machine that corridor leaves the NOT's output at (0,0) on all four cases, so arriving at the
entry heading east is necessary and not sufficient for that body. The paper's corridor is a separate
matter and it is built: `chain_verify.py` walks a 48-cell, 92-step route and reads NAND on all four
rows (item 3), and Figure 10 draws it. What this search establishes is the narrower thing it tested:
no corridor inside that outside-only envelope reaches the entry for the mirrored body.
