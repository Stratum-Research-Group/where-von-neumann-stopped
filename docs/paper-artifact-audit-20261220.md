# Paper artifact audit, 20 December 2026

Audit of three items raised against `paper/where-von-neumann-stopped.md` after the edits at
`ceb3fb6`, and a sweep of every `[measured]` tag in chapter 15 that the third item touched.

Checked at `ceb3fb6` (origin/main, 19 Dec 2026 10:29 +0200) and re-checked line by line at
`00088bb` (20 Dec 2026). The paper files are unchanged between the two commits, so every line
number below holds at both. Nothing was edited by the audit; the two programs named were compiled
and run.

Line numbers are for `paper/where-von-neumann-stopped.md`. The illustrated file carries the same
text at roughly +62 and +63.

Verdicts are one of: **verified**, **still claims more than its evidence**, **missing artifact**.

**Closed at `8e50536`.** All three items were closed by committing the artifacts rather than
softening the claims: the six-size divisibility run with its two script hashes, the two left-bit Copy
searches, and the multi-ant, stray-ant and carry-census packages. All four chapter 15 tags turned out
to be backed. Chapter 38 now carries the divisibility as `[measured]` and keeps what the run cannot
say. The findings below stand as the record of the state at `00088bb`.

---

## 1. Chapter 23 and chapter 34, counter divisibility. Missing artifact.

Chapter 23, lines 3139 to 3147, now reads that the divisibility is "measured at six loop sizes: at
P = 5, 15 and 35 the counter reads three responses at d, three returns at c and one pulse at b, and
every cell returns to its initial state; at P = 9, 11 and 13 a single cycle still counts but leaves
each loop's C00 wrong, and a second cycle gives four to six responses for six and never returns the
grid to its initial state", tagged `[measured]`.

Chapter 34, lines 4942 to 4945, restates it: "five must divide P (measured at P = 5, 15, 35 vs 9, 11
and 13; non-multiples fail on a second cycle and never restore the grid). `[measured]`"

**No script or output in the tree produces those numbers.**

- The only builder of this counter,
  `tests/vn29-constructor/10-parametric-organs-channel-disc-fig23/counter_fig23_ordinary.py`,
  asserts divisibility rather than testing it. Line 94 is
  `assert P % 5 == 0, f"Loop period P={P} must be a multiple of 5"`. It builds only 2x2 (P = 5)
  and 15x4 (P = 35), at calls on lines 241, 260, 289, 312 and 333. P = 15 is never built, and
  P = 9, 11 and 13 are never built.
- The one period sweep in the tree,
  `tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/src/counter_periods.py`, varies a
  different counter (the machine's own three-stage one) at P = 141 to 157 and prints the
  opposite-sounding result at script line 47 and in `src/results/item02_counter_periods.txt` lines
  18 to 19: "reads 0,1,2,3,0 at every period that is not a multiple of five: True". `README.md`
  line 128 repeats it. A reader who runs the nearest thing in the tree will think the new paragraph
  is contradicted.
- Nothing in the tree mentions P = 9, 11 or 13, or a six-size table. `git log -S` finds only
  `ceb3fb6` and the initial import for that text. Lines 3149 to 3150 say the numbers are "reported
  with the script hashes of the run that produced it", and no such hash appears in chapter 23.

**The run exists and the claim is true.** It is outside the repo, in the 18 December eleven-items
email (message `1a2885739f50ca63`, attachment `wvns-eleven-20261218.zip`), which carries
`scripts/item02_counter_period_test.py`, `scripts/item02_counter_fig23_noassert.py` (the same
builder with the assert removed), `results/item02_cycles1.json` and `results/item02_cycles2_full.txt`.
Re-running the driver at delay 20 over two cycles reproduces it: 2x2, 5x4 and 15x4 count clean
(6/6/2) and 3x3, 3x4 and 4x4 do not (d = 4/5/5, dirty 8/10/12).

**The paper also now contradicts itself.** Chapter 38, lines 5472 to 5475, still carries it as open:
"Why five divides the counter's loop period. ... Whether that divisibility is why the rectangle was
chosen, or a coincidence it never needed, is untested; the test is a loop whose period is not a
multiple of five, and it has not been run (chapter 34). `[open]`" `ceb3fb6` flipped chapters 23 and
34 and left this one stale.

To close: commit the driver and its two result files, and flip chapter 38.

---

## 2. Chapter 14, the two-register Copy. Missing artifact for the named criterion; the bound itself verifies.

The paragraph at lines 1707 to 1719 says the search enumerated 5,000,000 self-avoiding walks and
that "Its first version took a crossing of any of the four walls as an exit, and on that criterion
8,050 of the 5,000,000 do write two pairs; it also required the gate to reproduce the two mixed
2-cell states, (0,1) and (1,0), which no Copy can satisfy ... With the exit fixed to the right edge
and the copy test fixed to the left bit, the count is zero. `[bound]`"

The committed program,
`tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/repro/search_two_write_copy.c`, states
in its header at lines 15 to 32 that the copy test is "the left bit, carried to both cells of each
output pair". The code does not do that. It simulates two inputs only, `(0,0)` and `(1,1)`, at lines
88 and 89, and accepts pairs reading (0,0) for 00 and (1,1) for 11 at lines 91 to 107. The exit test
at lines 126 to 129 is right edge, heading east, same row, as stated. No mixed input, (0,1) or
(1,0), is ever simulated, so the left-bit rule for mixed pairs is never exercised.

Its output, `repro/out/item3_body_search.txt` lines 3 to 6, records 5,000,000 walks, 4,999,976
visiting the input pair, 8,050 on any exit, 0 on right-edge-east. Compiled and run at `ceb3fb6`, the
result is identical, in 24 seconds.

The paragraph's account of its own first version is accurate: at `fdf760e~1` the committed file
printed `wrote_two_pairs_sep22_v01: 8050` and `wrote_two_pairs_sep22_all4: 0` under the any-wall
exit.

The left-bit test exists only in the emailed package: `item04_search_two_write_copy_copytable.c`
adds the 01-to-00 check (8,050) and `item04_search_farside_copytable.c` tests both mixed inputs under
the right-edge exit, with `results/item04_farside.txt` showing 0 for all three counts. Neither is in
the tree.

**So the stated criterion is half of the one the committed program tests.** Exit matches. Copy: the
committed file tests Copy's (v,v) rule on the two pure inputs only. Because the pure-input test is a
restriction of the left-bit condition, the zero stands and the bound is not overstated. The gap is
the artifact, not the conclusion.

To close: commit the two copy-table programs and their result files, or narrow the sentence to the
pure-input test the committed file performs.

---

## 3. Chapter 15, `[measured]` tags. Missing artifact for four of eleven.

The equalising item is resolved. At HEAD the paragraph at lines 1895 to 1901 is `[open]`, not
`[measured]`: "The second cause sets a requirement, and no run yet meets it. ... The claim that
equalising the corridors fixes the bank has not been run and is not made here. `[open]`" It was
rewritten at `fdf760e` (18 Dec 17:42 +0200) from an earlier `[measured]` text. The eleven-items
email went at 18 Dec 10:49 SAST, before that commit, so the tag was there when the item was
written. The reply that said the material was "not present at HEAD" is right about the tag and wrong
as a description: the paragraph is present and softened. Either way the item is answered.

The sweep does not stop there. Eleven `[measured]` tags are in the chapter at HEAD:

| line | claim | backing |
|---|---|---|
| 1818 | five interleavings, eight rows, 2.00x speed-up | **no artifact in the tree** |
| 1823 | twelve of twelve probes | **no artifact** |
| 1828 | 11 of 22 visit sequences | **no artifact** |
| 1836 | 494 cells, about 500 steps against 124 to exit | backed: `repro/pairbank_pkg/report.txt` 274-275, `report2.txt` 35-36 |
| 1840 | census of 40 pairs, 0 both / 28 one / 12 dead ends | **partly**: `report.txt` 263 has "0 of 40 register-arrival pairs"; the 28 and 12 split is nowhere |
| 1856 | 1.9:1 and 6.2:1, 942 and 3,106 | backed: `report.txt` 274-275 |
| 1865 | 18 of 18 | backed: `report.txt` 55 and 107, `pairread.log` 122 |
| 1870 | 0 of 36, 0 of 512 | backed: `report.txt` 56 and 216 |
| 1883 | 0 of 10 | backed: `report2.txt` 84, `dualbank.log` 22 |
| 1893 | 153 of 171, 162 of 295, 23 ticks | backed: `report.txt` 194, `report2.txt` 173 |
| 1913 | 14 used-corridor trials, 104-step highway in the last 416 steps of 50,000 | **no artifact**: `report.txt` 145's "14 trials: 0 arrived" is a different experiment |

The chapter's own Reproduction at line 1924 names "multiant.zip with multiant.py, rules.py,
rules3.py, interfere.py, rendezvous.py, carry.py, carry_geo.py, design_rules.py and their logs". The
tree holds only `multiant.py`, 204 lines, a library with no driver, at
`repro/pairbank_pkg/multiant.py`. No logs and no zip.

So four of the eleven tags rest on material that is not in the repository, and a fifth on a partial.

To close: commit the zip and the logs, or soften the four.

---

## Summary

| item | verdict |
|---|---|
| 1. Ch 23 and Ch 34 divisibility | missing artifact; run exists in the 18 Dec package; Ch 38 still says `[open]` |
| 2. Ch 14 Copy bound | missing artifact for the named copy criterion; bound verified by an independent run |
| 3. Ch 15 tags | missing artifact for four of eleven, partial for a fifth; the equalising item is resolved |

The two that a reader can catch without leaving the repository are the chapter 38 contradiction and
the four chapter 15 tags. Everything else here needs the artifact committed rather than the claim
withdrawn.
