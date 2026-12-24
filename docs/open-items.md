# Open items

Things the tree claims, or is named as checking, that it does not yet back. Each entry says what
the claim is, what the tree actually contains, and what would close it. Nothing here is a finding
about the paper's mathematics: an open item is a missing artifact, not a wrong number.

## 1. Chapter 14's two-write-copy count: the mixed-input search is not in the tree

**The claim.** Chapter 14, lines 1707 to 1719 of `paper/where-von-neumann-stopped.md`: the search
enumerated 5,000,000 self-avoiding walks, and "on that criterion 8,050 of the 5,000,000 do write two
pairs"; with the exit fixed to the right edge and the copy test fixed to the left bit, the count is
zero. `[bound]`

**What the tree contains.** `tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/repro/
search_two_write_copy.c`, which simulates two inputs only, `(0,0)` and `(1,1)`, and accepts pairs
reading `(0,0)` for `00` and `(1,1)` for `11`. Its recorded output, `repro/out/item3_body_search.txt`,
gives 5,000,000 walks, 8,050 on any exit, 0 on right-edge-east, and it reproduces at `ceb3fb6` in 24
seconds. It never simulates a mixed input, `(0,1)` or `(1,0)`, so the left-bit rule the paragraph
states for mixed pairs is not exercised by it.

**What is missing.** The program that does test both mixed inputs under the right-edge exit,
`item04_search_farside_copytable.c` with `results/item04_farside.txt`, exists only in the emailed
package. The full account is in `docs/paper-artifact-audit-20261220.md`, item 2.

**What would close it.** Commit the mixed-input search and its result file to the tree, or write an
equivalent that simulates `(0,1)` and `(1,0)` as well as `(0,0)` and `(1,1)` and prints the three
counts, then record its output next to the existing one.

**What is not the check.** `repro/scratch_item3_clean_copy_note.py` used to be named
`verify_item3_clean_copy.py`. It is a thirteen-line note of the question with no assertion in it. It
was renamed so that nothing counts it as item 3's check.
