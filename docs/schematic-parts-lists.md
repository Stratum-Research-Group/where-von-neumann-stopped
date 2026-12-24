# The six schematics: every block, what it is, which chapter establishes it

Figures 1, 3, 7, 11, 14 and 22 are the paper's schematics: block diagrams rather than cell
drawings or event traces. This is an audit of them, not a rebuild. For each block the question is
whether the paper establishes it, whether the chapter printed on it is the chapter that does, and
whether the numbers on its face are numbers the chapters print.

Two facts about the set, before the lists.

**They are the only figures in the paper with no generator.** Nineteen of the twenty-eight figures
are drawn by a script in `scripts/figures/`, three are blocked on packages the tree does not have
(Figures 8, 9, 12), and these six are hand-drawn PNGs. So the block text below was read off the
committed images, at 2x zoom where a label was small, and every attribution was then checked
against the paper's own chapter text. Nothing here was redrawn, and no fix is applied: where a
label is wrong, the fix is a redraw or a new generator, and that is the author's call.

**They share a palette that does not keep its meaning.** Figure 1 defines blue as von Neumann's
material, tan as this work's and pink as open, and it is the only one of the six with a legend.
Figure 14 uses the same blue, tan and pink without a legend, and its footer says the marking is on
every block. Figure 22 uses red, blue and tan with a different meaning again: red for blocks the
book prints as blocks, blue for the book's delays, tan for what this paper reconstructs. A reader
carrying Figure 1's key into Figure 22 reads the delay blocks as von Neumann's material, which
happens to be right, and the four PP(1) stores as this work's, which is wrong.

## Findings, in the order they would mislead a reader

1. **Figure 3 says each transmission class has three directions. The alphabet has four.**
   `T(0,0,0) ordinary, 3 dirs` and `S(0,0,0) special, 3 dirs`. Chapter 2's own list of the seven
   excited ordinary states is `T001, T011, T021, T031`, which is the direction field over all four
   values, and `vn29.py` encodes `DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN`. Nothing in the paper says
   three. The figure's own caption does not carry the number, so this is a drawn label and not a
   caption claim. What would close it: redraw with four, or name the class without a count.

2. **Figure 7 puts fan-out in chapter 11.** Chapter 11 is the Cross gate and the sideways tape, and
   it contains no fan-out argument. The impossibility is chapter 14's: "a chain of Copies is a
   delay line, not a fan-out", and closure 3's "a fan-out gate would satisfy both or neither". The
   open form of it is chapter 34. What would close it: the block's chapter becomes 14, with 34
   named as where it stays open.

3. **Figure 7's gate library cites the wrong chapters for the gates it names.** The block reads
   `the drawn gate library / AND, NOT, Copy, Cross / chapters 8 and 10`. Chapter 8 draws AND, NOT
   and Copy; the Cross is chapter 11; chapter 10 is the column tape, which the next block already
   cites. The Cross's own block, `the Cross gate / routes value across the tape column`, carries no
   chapter at all, which is where the chapter should have gone. What would close it: chapter 11 on
   the Cross block, and the library block citing 8 alone or 8 and 11.

4. **Figure 7's gate list is missing the fifth gate.** Chapter 8 says "Five gates are digitised and
   run: AND, NOT, Copy, Cross and Duplicate." The block names four. Duplicate is not part of the
   machine, but the block is labelled the drawn gate library and the library has five. What would
   close it: add it, or relabel the block as the gates the machine uses.

5. **Figure 7's counts line names no route, and there are two.** The line reads `AND
   124/124/132/224 steps, NOT 76/48, Copy 108/144, chain 292/292/300/364 (chapter 8, 9)`. Every one
   of those is printed in the chapter it cites: chapter 8's gates section for the first three,
   chapter 9's table for the chain. The chain count is the paper's own route, which Figure 10 now
   draws, so the two figures agree. But a second circuit exists and computes at 553, 553, 561 and
   441, and it is the cheaper one in the corridor; a reader who meets it in chapter 9 will not find
   on Figure 7's line which of the two the 292 belongs to. What would close it: one word naming the
   route, on the pattern Figure 10's caption uses.

6. **Figure 7's caption claims a chapter-11 count the figure does not carry.** The caption's source
   line says "counts as printed in chapters 8, 9 and 11". The drawn line cites chapters 8 and 9 and
   holds no chapter-11 count. What would close it: the caption names 8 and 9, or the line gains the
   count 11 supplies.

7. **Figure 14's tape block is the one block among the six with no chapter on it.** It reads `the
   tape it reads / five cells per character, numbers in unary (p.280)`. The format is chapter 18's
   ("five cells per character with the numbers in unary (chapter 18)", quoted by chapter 25), and
   the caption's range is chapters 22 to 26. What would close it: chapter 18 on the block.

8. **Figure 22's tan block carries chapter 24's material in a figure whose caption cites 25 and
   26.** The block reads `the arm head, transcribed; the five operations, one transcribed, four
   reconstructed`. Both are chapter 24's subject; chapter 26 is what the unit must do. What would
   close it: chapter 24 on the tan block.

9. **Four drawn-label defects.** Figure 7: `4 closures: 3 measured, 1 bound` starts at the canvas
   edge, its first character cut off, and overruns its box on both sides; and `fan-out bounds` is
   overprinted across `fan-out` in the next block. Figure 3: `right turn` and `left turn` are
   overprinted on each other at the arrow, reading as `rightleftturn`, and the quiescent bar's text
   runs past its right edge onto the `Langton: two states, one walker, turn then flip then move`
   line. Figure 22: the arrows into PP(1) store 0 and store 3 start in blank space, with no line
   from the CU box, while the arrows into stores 1 and 2 come off it. Figure 11: the red arc from
   the tree's restore block to the highway block carries no label, and the caption accounts only
   for "the arrows are the read paths".

None of the nine changes a claim the paper makes in prose. Every one is a defect in a figure's
face, and the six have no generator, so none can be closed by editing a script.

## Figure 1, the programme

| block, as drawn | what it is | established by | audit |
|---|---|---|---|
| the grid: cells, states, quiescence, colour count, dimension, chapters 1 to 6 | the substrate | 1 cells and quiescence, 2 transmission states, 3 the growth rule, 4 colour count, 5 dimension, 6 what the substrate will not do | range exact; shaded blue, that is von Neumann's material, though chapters 1 to 6 are this paper's exposition of it |
| the machine on Langton's grid: gate library, chain, column tape, Cross, accumulator, fold, chapters 7 to 16 | the machine | 7 rule and conventions, 8 drawn library, 9 chaining, 10 column tape, 11 Cross, 12 accumulator, 13 fold, 14 ceiling, 15 many ants, 16 lifted | range exact, and every part named has its chapter inside it |
| the tape: tree, merge, mark tape, highway, chapters 17 to 21 | the tapes | 17 the three jobs, 18 encoding, reading, tree, merge and mark tape, 19 the destructive read, 20 the highway, 21 what the road needs | exact |
| the constructor: organ inventory, arm, algorithm, CU, chapters 22 to 26 and 37 | the constructor | 22 the machine, 23 organ inventory, 24 the arm, 25 the algorithm, 26 what the unit must do, 37 the controller | exact as a range. Its last chapter, 37, is this paper's controller, and the block is shaded as von Neumann's. Defensible if shading marks whose material it is rather than whose chapter, and worth one decision |
| the measurement programme: onset, distribution, lag, certificate, active core, chapters 27 to 33 | the measurements | 27 dataset, 28 distribution, 29 slope wave, 30 extra battery, 31 active core false, 32 lag, threshold, certificate, 33 yesterday's findings | exact |
| open problems, corrections, the record, chapters 34 to 36 and 38 | what stays open | 34 open problems, 35 corrections, 36 reproduction and the record, 38 what this opens | exact |

Five arrows: tape to machine, tape to constructor and machine to grid are unlabelled; constructor to
measurement is `tested by`; measurement to open is `what it leaves open`. The unlabelled three are
the dependency arrows the caption mentions, and their direction is readable from the layout.

## Figure 3, the state spaces

| block, as drawn | what it is | established by | audit |
|---|---|---|---|
| black (1), white (0), right turn, left turn | Langton's two cell colours and the turn | 1 the two-state reduction, 7 the rule (right on white, left on black) | the two turn labels are overprinted on each other |
| U, unexcited | the quiescent state | 2 | ok |
| T(0,0,0), ordinary, 3 dirs | an ordinary transmission state, quiescent | 2 | the count is wrong: four directions, not three |
| C(1,0), confluent | a confluent state | 2, where the confluent fires on its ordinary neighbours and converts ordinary to special | ok; C(1,0) is one of the four |
| S(0,0,0), special, 3 dirs | a special transmission state, quiescent | 2 | the count is wrong: four directions, not three |
| the quiescent bar | the initially quiescent automaton, every cell holding still until a neighbour acts | 1 quiescence, 2 | the bar's text overruns its right edge and collides with the Langton line below |

The caption says "no walker, every cell updated together", which is the contrast the figure draws
and which chapters 1 and 2 both support.

## Figure 7, the machine of Part II

Eight blocks and a counts line. This is the one the request singled out, so the counts are checked
one at a time below the table.

| block, as drawn | what it is | established by | audit |
|---|---|---|---|
| the drawn gate library: AND, NOT, Copy, Cross, chapters 8 and 10 | the gate library | 8 (AND, NOT, Copy, Cross, Duplicate), 11 for the Cross | chapter 10 is the column tape and chapter 11 is the Cross; the list is four of the five drawn gates |
| the chain: AND/NAND composition, chapter 9 | the two-gate chain | 9 | ok |
| the column tape: one cell per column, chapter 10 | the column tape | 10 | ok |
| the Cross gate: routes value across the tape column | the Cross | 11 | no chapter on the block |
| the closures of a direct read: 4 closures, 3 measured, 1 bound, chapter 14 | the ceiling | 14, closures 1 to 3 measured and closure 4 a bound | ok; the text overruns the box and is cut at the canvas edge |
| fan-out: impossible in this geometry, chapter 11 | the open part of the ceiling | 14 (delay line not fan-out; closures 1 and 3), open in 34 | the chapter is wrong; the label is overprinted |
| the accumulator: fixed arity fold, chapter 12 | the k-stage fold | 12 | ok |
| the programmable fold: six programs, chapter 13 | the programmable fold | 13, six programs built and run | ok |

**The counts line, checked.** `AND 124/124/132/224 steps, NOT 76/48, Copy 108/144, chain
292/292/300/364 (chapter 8, 9)`.

| count | where the paper prints it | status |
|---|---|---|
| AND 124, 124, 132, 224 | chapter 8, "Computes on all four input pairs, in 124, 124, 132 and 224 steps to its exit" | matches |
| NOT 76/48 | chapter 8, "76 steps for input 0 and 48 for input 1" | matches |
| Copy 108/144 | chapter 8, "input 00 gives 00 in 108 steps ... input 11 gives 11 in 144 steps" | matches, and chapter 8 carries its own caveat that Copy is reproduced only from the tape package's `verify.py` |
| chain 292, 292, 300, 364 | chapter 9's table | matches chapter 9, and the route is a different circuit from Figure 10's, which runs at 553, 553, 561 and 441. Both are built; neither figure reconciles the two |
| the caption's third source, chapter 11 | nothing on the drawn line | the caption claims a chapter-11 count the figure does not carry |

The caption also says "Fan-out is marked open because the paper proves it impossible in this
geometry, not because a gate is missing", which is right about the substance and points at chapter
11 for it.

## Figure 11, the three candidate tapes

| block, as drawn | what it is | established by | audit |
|---|---|---|---|
| register pair: one bit in two cells, read by the visiting gate | the cheap single-use tape | 17's table, 19 | ok |
| the visit flips the cell, the read destroys it | why it is single-use | 17 ("no: the visit flips it"), 19 | ok |
| 2^N tree: N bits in a leaf address, read by a write-back cell | the reusable lookup tape | 17's table, 18 | ok |
| restored only by a pass that has to be designed | the tree's restore cost | 18, the mark tape and why the restore pass cannot retrace | ok, and it is chapter 18's result rather than 17's: 17 says the tree's read is non-destructive, which is about the read and not the restore |
| the highway: the road's own colouring, read by the ant, every period | the self-restoring tape | 20 | ok |
| restores itself, no machinery at all | why the highway is the only one that puts back what it read | 20, and 17's "it is the only one of the three that restores itself" | ok |

Footer: `the highway is the only one of the three that puts back what it read (chapter 20)`. The red
arc between the tree's restore block and the highway block carries no label.

The caption's source line is "chapters 17, 18 and 20". The register pair's destructive read is
chapter 19's chapter, and chapter 17 states it in the table, so the line is defensible as written;
19 would make it complete.

## Figure 14, the constructor of Part IV

| block, as drawn | what it is | established by | audit |
|---|---|---|---|
| CU, the constructing unit: not printed at cell level, a design of ours, chapters 25 and 26 | the controller | 25 the algorithm, 26 what the unit must do and what is missing, 37 the controller that is built | the range is right for what the book gives and what is missing; chapter 37 is where the design of ours is gated |
| the tape it reads: five cells per character, numbers in unary (p.280) | the input format | 18 the format, 25 the parameters coming off the tape in it | no chapter on the block |
| the five arm operations: 1 transcribed, 4 reconstructed, chapter 24 | the arm's operations | 24 | ok, and it agrees with Figure 19 on which one is transcribed |
| the secondary: being constructed, chapters 22 and 26 | the offspring | 22 the machine, 26 what the unit must do | ok |
| the arm head: typed in 44(b) and 44(c) at 600 dpi, 44(a) unread, chapter 24 | the head | 24, and the transcription in `01-stage2-figure-fidelity/arm.py` | ok, and it agrees with Figure 19 cell for cell, including 44(a) unread |

Footer: `what is printed in the book and what is ours is marked on every block, not only in the
caption`. The marking is there on every block, but the figure carries no legend, so the marking
cannot be read off this figure alone.

## Figure 22, CU as the book gives it

| block, as drawn | what it is | established by | audit |
|---|---|---|---|
| CU: control, decoder, PP stores | the book's controller as a block | 26 ("the book's controller stays at a block diagram"), 37 | ok |
| PP(1) store 0, 1, 2, 3 | the four periodic pulsers | 37 ("Burks gives it as blocks, four PP(1) stores and delay paths, with no cell layout"), 26 citing pp.281-285 | ok; the arrows into stores 0 and 3 start in blank space |
| delay blocks (book's, pp.281-285) | the delay paths | the same two places | ok |
| the arm head, transcribed; the five operations, one transcribed, four reconstructed | what this paper reconstructs here | 24 | chapter 24 is missing from the block, in a figure whose caption cites 25 and 26 |

Footer legend: `Red: blocks the book prints as blocks. Blue: the book's delays. Tan: what this
paper reconstructs.` The caption says the figure "shows no count", which is true.

## What this audit does not do

It does not check the six figures against the book. A block whose chapter is right can still
misdescribe Burks, and that check needs the page images, which is the separate read of the paper
against its figures. It also does not redraw anything: the six have no generator, and a redraw is
either the author's or a new script, which is a build.
