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
