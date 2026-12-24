# Open items

Things the tree claims, or is named as checking, that it does not yet back. Each entry says what
the claim is, what the tree actually contains, and what would close it. Nothing here is a finding
about the paper's mathematics: an open item is a missing artifact, not a wrong number.

The defect that puts most items here: **a check that takes its expected value from the same source
as the value it is checking verifies nothing.** It is the third instance of this defect found in
this repository, after the Lean gate and the challenge suite. Where a check is supposed to read a
result, it must read the result, not the run that was supposed to produce it.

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

### 3. Figure 10, the NAND chain: the composed counts are unbacked

**The claim.** The chain of AND, NOT and Copy at 292, 292, 300 and 364 steps for its four input
cases, with AND at 124, 124, 132, 224, NOT at 76 and 48, and Copy at 108 and 144.

**What the tree contains.** AND and Copy re-derive exactly from `gmj.pdf` through
`gatekit.transcribe` and `gatekit.run`, at the boxes `gate_harness.py` records. NOT does not: the
same harness gives 144 and 48 where the caption and `results/gate_sweeps.txt` say 76 and 48, so
either the recorded 76 was measured under another stop condition or the transcription disagrees
with it. The composed chain is not in the tree at all.

**Why there is no generator yet.** The chain builder would compose a gate whose own count it cannot
reproduce. Until NOT's 76 is settled, a chain figure would be drawing numbers it did not earn.

**What would close it.** The stop condition NOT's 76 was measured under, or a decision to let the
caption take the run's numbers (144 and 48). Then the composition, then the figure.

### 4. Figure 10's chain: where does a gate write its answer?

**What is blocked.** Composing AND, NOT and Copy into the chain the caption's four numbers describe
(292, 292, 300 and 364). The parts re-derive: AND at 124, 124, 132, 224, Copy at 108, 108, 144, 144,
and NOT at 76, 76, 76, 48 for the two inputs the chain feeds it, and 124 + 92 + 76 = 292,
132 + 92 + 76 = 300, 224 + 92 + 48 = 364, so the caption's arithmetic is the tree's parts plus a
92-step corridor.

**What stops the composition.** The AND's output register, (9,21) and (10,21), is never visited by
the AND's own ant: on every input the ant exits at (28,5) after 124, 124, 132 or 224 steps, never
goes below row 18, and leaves both register cells at 0. A NOT reading that pair therefore always
reads 0 0 and always computes 1, and the chain cannot produce 1, 1, 1, 0 however the corridor is
built. The harness has only ever measured steps to exit, so the tree has a validated way to time a
gate and no validated statement of where a gate writes its answer.

**Two readings, and what settles each.** If the output pair is (9,21),(10,21), the drawn AND does
not write it and the chain needs a different AND or a different convention: settle it by reading
the AND's drawn output port off the page. If the output is read where the ant actually passes, most
likely the exit row, then the caption's "the AND's register (9,21) and (10,21)" names where the
NOT's input sits rather than where the AND's answer is, and the chain is built by reading the exit
pair: settle it by finding the output port in the drawn AND and running the NOT against that.

**A second finding while routing.** A beam search over the ant's own turn rule, with the gates'
cells fixed, finds a corridor from the AND's exit to the NOT's entry at (0,27) heading east: 38
cells, 80 steps. It goes over the top of the second gate, not under it. Constrained to the paper's
route, down the right at x 28 to 29, west at rows 35 to 36, up at x -1 and -2, the search finds no
path at all, so the 48-cell 92-step corridor the chapter describes may not be reachable as a single
ant corridor. That needs checking against the paper's own drawing before it is called a divergence.
