<p align="center">
  <img src="../assets/logo.jpg" alt="Where Von Neumann Stopped, A Visit Flips the Cell — Stratum Research Group" width="720" />
</p>

## Contents

- 1 Cells, quiescence, update
- 2 Transmission states, ordinary and special, and why they exist
- 3 The growth rule: nine cases, confirmed twice
- 4 Colour count, and what a read costs
- 5 Dimension
- 6 What the substrate will not do
- 7 The rule, the ant, and the conventions
- 8 The drawn library
- 9 Chaining: the parity invariant, and the chain that computes
- 10 The column tape
- 11 The Cross gate, and the sideways tape that does not exist in this library
- 12 The accumulator
- 13 The programmable fold
- 14 The ceiling
- 15 Many ants
- 16 The machine lifted: three dimensions
- 17 What a tape has to do
- 18 Encoding and reading
- 19 The destructive read, in tape terms
- 20 The highway as the one self-restoring tape
- 21 What the road needs, and what a visit costs it
- 22 The 29-state machine
- 23 The organ inventory, and the layer table
- 24 The arm, as printed and as reproduced
- 25 The construction algorithm, printed in full
- 26 What the construction unit must do, and what is missing
- 27 The dataset and its family
- 28 The distribution, and the prelude that is real and useless
- 29 The slope wave, and the infinite cloud
- 30 The extra battery, and what broke
- 31 The bounded active core is false
- 32 The lag, the threshold sweep, and the certificate's rate
- 33 Yesterday's findings under today's conditions
- 34 Open problems
- 35 Corrections
- 36 Reproduction, and the record
- 37 The controller, and the chain that runs
- 38 What this opens, and what it does not

## Figures

1. The programme in one page, and where each part sits.
2. The first eight steps, one panel per step, with both directions of the flip marked.
3. The two state spaces side by side.
4. The ladder's maxima.
5. The first forty steps, sampled.
6. The transient and the road, at step 9,900 and at step 12,000.
7. The machine of this part, block by block.
8. AND as drawn, cell for cell.
9. NOT as drawn, cell for cell.
10. The chain as three gates, with its counts.
11. The three tapes and how each is read.
12. Tree against merge, in cells.
13. The highway with one period's read set outlined.
14. The constructor, block by block.
15. The three-stage counter: one clock, three blocks, three gates, one clear bus.
16. The clock organ, four cells.
17. The crossing organ, transcribed.
18. The horizontal advance as an event trace.
19. The arm head in both transcribed forms.
20. The retreat on the same plan: clock, bit strip, one row per effect.
21. The vertical retreat, reconstructed to the 47 bits of p.277.
22. CU as the book prints it.
23. The onset distribution at every box size.
24. One exit from the material, and the spiral after it.
25. The emitter: the opcode carried in a pulser.
26. The phase ring as a staircase, one row per cell.
27. The handshake, and the done lane as a tap.
28. The halt, and the tail that does not depend on the stop.



## What this is

This paper is about a square grid of cells with a finite alphabet, and about automata that
move on it by reading a cell, writing it and stepping. Two instances are used throughout.
Langton's ant has two cell states and a single walker that carries its own state. von
Neumann's 29-state automaton has no walker: state travels as pulses through cells built to
pass them.

The paper has five parts.

Part I treats the grid as a substrate in its own right: what states a cell can hold, why
ordinary and special transmission states both exist, what a colour count buys and what it
cannot, and what happens to a rule when the grid gains dimensions.

Part II builds a machine on Langton's grid: the gates drawn in the 2002 circuit construction,
the chain that computes, the tape, the accumulator, the programmable fold, and the closures
that bound what a direct read can do.

Part III is about the tape itself, including the one tape in this work that can be read twice,
which is the highway.

Part IV is von Neumann's constructor, transcribed as far as the book allows and completed with a
cell-carried controller in Chapter 37, closing with the coda of Chapter 38.

Part V is the measurement programme on the onset of the highway, which is the evidence the
tape chapters rest on.

The title's claim is narrow and it is a result of this work. A visit flips the cell, so a direct
read destroys what it read. That one fact gives the closures of Part II, the price of the tape in
Part III, and the reason the highway is the one structure here that restores what it read.
It is not a verdict on the machine, and an earlier version of this paper treated it as one: von
Neumann's CU answers the read-once question with a static-to-dynamic conversion, reading a character
once and holding it in a pulser (chapter 14). What the visit really costs is travel, linear in tape
index, and that is the cost this paper measures.

This paper's own figures are numbered Figures 1 upwards and are listed in the contents. Figures
from von Neumann as edited by Burks are cited as Figs with the book's own number, so that Fig. 42(a)
and Figure 12 can never be mistaken for each other.

## How to read it

Every claim carries one of four labels.

- **[measured]**: produced by running the automaton on the lattice. The number can be
  regenerated from the archive named in the chapter's reproduction block.
- **[proven]**: an argument from the rule, or from counting. No run is needed to check it.
- **[bound]**: a negative limited by a stated cap, sample, box or search length. A bound is
  never read as a proof, and the limit is always quoted with it.
- **[open]**: unresolved, with what would settle it named.

Every number that depends on a cap, a sample or a box carries that cap or sample beside it. A
number with no qualifier is either exact or a count over everything in its stated class.

Chapters are written so that each can be checked on its own. Thirty-five of the thirty-eight end with a
reproduction block: the message ids that carried the work, the archive, the scripts, the command, and the
section of the package report where the number appears. The three that do not are the open-problems list,
the record and the coda. The archives are the emails named in that block, sent from nick-gmail to nick-gmail on 13 and
14 December 2026, or, where a chapter cites `tests/langton-ant/open-problems/`, that directory in
the repository, added 15 December 2026.

## The record

The paper rests on the cellular-automata record of three days. On 15 December it is the
open-problems suite that closed seven of them, in `tests/langton-ant/open-problems/`. On 13 December
that is the
highway programme: seventeen emails carrying the conjecture attack, the onset distribution,
the size study, the clearance measurement and its proof, the lag and the certificate, and the
paper versions rebuilt as each battery broke something. On 14 December it is the machine and
the constructor: the drawn gates and their digitisation, the chain, the tape, the Cross gate,
the accumulator, the fold, the closures, the multi-ant lattice, the colour count, the dimension
work, and von Neumann's 29-state transcription.

Nothing outside cellular automata is cited, counted or compared against. Work of the same two
days on other subjects is not part of this paper and is not alluded to.

Two sources are not ours. The circuit construction and its gate drawings are Gajardo, Moreira
and Goles (2002), read from the arXiv vector preprint so that cell boundaries come off the
drawn grid lines. The 29-state rule and its figures are von Neumann's, as edited by Burks
(1966), read from page images. One external dataset is used once, in Part V, and is flagged
there as unreviewed.

## What the two days confirmed, and what they pushed

A paper that reports two days of testing should say plainly which of its sentences are other
people's, which are ours, and which are ours only in the sense that we tested someone else's.
Both halves are short enough to name here.

**What was confirmed.** Four bodies of other people's work were reproduced here, not assumed.
Gajardo, Moreira and Goles (2002) supply the circuit construction and the drawn gates; those
drawings were digitised cell by cell and run, the gates compute, and two errors in the
reconstruction were found and corrected on the way (chapters 8 and 35). Von Neumann, as edited by
Burks (1966), supplies the 29-state rule and its growth table; the nine growth cases were
reproduced twice over, once from Fig. 10 and once from the table on p.275, and the arm's
horizontal advance was reproduced cell for cell from his own printed `11101101110000`
(chapters 3, 22 and 24). His tape specification was rebuilt to p.280 and round-trips over 25,600 tapes
with none wrong: fourteen characters of five cells each, the four numbers in unary (chapter 18). Langton's ant supplies the rule and the highway, and the highway's
unboundedness is already proved in the literature and is cited here rather than claimed
(chapters 1 and 7). The external enumeration of two-colour onsets for k = 1 to 5 supplies the
small end of the size relation, and it reproduced byte for byte, on SHA-256, from two
implementations written to different designs, so that maximum is now this work's own number and the
agreement confirms it rather than supplying it (chapters 27 and 33).

**What was pushed.** Seven directions came out of the two days that were not in any of those
sources. Dimension: the sweep is complete over its whole range, d = 3 to d = 100, all 98 dimensions
and 19,600 rules, with the mechanism correction exact over all of them (chapter 5). Colour count: the ladder runs to five colours, exhaustively to k = 3 and now exhaustively at k = 5 as well, where thirty of the thirty-two
rules never settle at all, and the cyclic negative is proved for every k (chapters 4 and 33). What a direct read costs, and the four closures that bound it, three by counting and one by a bounded
search, together with the book's own answer to the read-once question, the static-to-dynamic converter
that reads a character once and holds it in a pulser (chapters 14, 19 and 23). The clearance bound, and what it actually measures as against what it
was taken to mean (chapters 21 and 32). The onset distribution and the prelude test, at 10,000
runs and then again at the population level (chapters 28 and 33). The constructor transcription, with the layer table that says which organs are cell-level and which
are not, the four classes of obstacle counted, and the arm's five operations sorted into one transcribed
and four reconstructed (chapters 23 to 26).
And the tape taxonomy, whose end point is that the highway is the one self-restoring tape in this
work (chapters 17 to 20).

Read that way the paper is not a list of results. It is a confirmation of four external bodies of
work, a set of seven directions pushed past them, and, in chapter 33, the test of which of the
pushed results are properties of the ant and which were properties of a box on one afternoon.

## Conventions

Headings are written N=0, E=1, S=2, W=3, so that heading parity is the parity of that integer.

A value in the machine lives in a two-cell register pair. The left cell of the pair holds the
value; the right cell is the one the ant reads on its way out. A drawn gate reads on its top
row and writes on its bottom row, which is why consecutive rows alternate direction.

Coordinates are lattice coordinates, x increasing east and y increasing north, and a cell is
written (x,y). Steps are ant steps counted from the entry to the lattice unless the text says
otherwise.

Three conventions decide results and are named wherever they matter: the turn convention of
the drawn gates, the register convention just given, and the onset detector of Part V. Each
one moved a number when it changed, and the chapter where it moved says so.


<figure><img src="figs/fig-arch-programme.png" alt="figs/fig-arch-programme.png">
<figcaption><strong>Figure 1.</strong> The programme in one page. Blocks are the parts of the paper, with their chapter ranges; arrows are the dependencies the text states. Shading marks von Neumann's material, this work's, and what stays open. <span class="src">Source: structure of this paper; no measurement.</span></figcaption></figure>


# 1 Cells, quiescence, update

<p align="center">
  <img src="../assets/chapters/ch01.jpg" alt="Chapter 1: Cells, quiescence, update — Stratum Research Group" width="720" />
</p>

This chapter fixes the substrate and the vocabulary the rest of the paper uses. It establishes
one thing later chapters rely on: a grid with a quiescent state can be described finitely and
checked cheaply, and the two automata here use that in different ways.

## The lattice

The lattice is the square grid, cells indexed by integer coordinates. Each cell holds one
symbol from a finite alphabet of size k. The automaton reads the symbol in the cell it stands
on, writes a symbol there, and moves; in the two-state case that is the whole rule.

The two automata differ in how time is defined, and the difference matters for every step
count in the paper.

Langton's ant is a single walker. Its step count is the walker's own count, one cell per step,
and there is no other clock. The lattice holds two symbols, called colours, and the walker
carries the heading. Nothing else in the lattice carries state.

von Neumann's 29-state automaton is synchronous. Every cell updates at each time step from its
own state and its neighbours' states, and there is no walker at all. State moves because a cell
that has been excited passes the excitation on, and the direction it passes it in is part of
the cell's own state. Time is shared, and a step is one update of the whole lattice.

Both are cellular automata. A count of ant steps and a count of lattice updates are not
interchangeable, so the paper says which one it means wherever a number is quoted.

## Quiescence

A quiescent state is a resting state: a cell in it stays in it unless a neighbour acts. Burks
defines an initially quiescent automaton as one in which every cell starts in a quiescent
state, and von Neumann's design is built to that definition.

Three things follow, and all three are used later.

A configuration is described finitely. The lattice is infinite, but "all cells quiescent
except these" is a finite description, so a machine can be written down as the list of cells
that are not quiescent. (As proved in chapter 22, the ten quiescent states are closed under the rule: no configuration built only from them ever produces an excitation, so a clock line is required.)

Growth is visible. A construction is the boundary of the non-quiescent region, so whether the
machine grew is a question about a boundary rather than about a total.

A transcription can be checked cheaply. Put the transcribed cells on the lattice, run it with
no stimulus, and a correct organ sits still. The check is that every cell is in one of the ten
quiescent states and stays there. [measured] The constructing arm head, typed in cell for cell
from two forms of the book's Fig. 44, was run for forty steps with no drift, which is the
check Burks' definition demands and the first thing a wrong transcription breaks (chapter 24).

Ten of the 29 states are quiescent, the universal state U among them: a cell in one of those ten
rests, and the check above is that every transcribed cell is in one of them. The other nineteen
do work: excited transmission states, sensitized states, the confluent and the unexcitable state.

## The two-state reduction, and what it costs

Langton's rule is the same substrate with the alphabet cut to two symbols and the transmission
states removed. There is no cell that passes a pulse, so there is no way for state to move
except by the walker carrying it. Everything a cell can say is one bit, and that bit changes
only when the walker visits it.

That single change is the origin of the result the title names. In the 29-state automaton a
cell can be read by a pulse that leaves it quiescent behind itself, because passing a pulse is
what a transmission state does. In the two-state automaton there is no such cell: the walker
that reads a cell has already written it, because writing is what visiting is. Part II turns
that into a theorem about the machine, and Part III turns it into the price of the tape.

## What this chapter does not establish

It does not describe any particular rule, and it does not claim that either automaton is the
more expressive of the two. Chapter 2 gives the state alphabet and the reason for its two
classes; chapter 7 gives Langton's rule and the conventions that decide its behaviour.



<figure><img src="figs/vn-ant-step-frames.png" alt="figs/vn-ant-step-frames.png">
<figcaption><strong>Figure 2.</strong> The first eight steps of Langton's ant from an empty plane, one panel per step, consecutive. Red is the cell flipped in that step: filled where the flip turns it black, ringed where the flip turns it white, so every step's flip is marked in both directions. Black is a cell flipped earlier, and the blue square and arrow are the ant and its heading. The panels share one window of five cells square and one scale. <span class="src">Source: own run of the rule as stated in chapter 7 (right on white, left on black), from checker/lib/ant.py; script scripts/figures/ant_step_frames.py, which reads its own PNG back and compares all eight panels with the run.</span></figcaption></figure>

## Reproduction

Message ids: 1a275789f2fc752d (stage-one simulator and validations), 1a275da7e9c9d2bb (arm head
transcribed and checked quiescent).
Archives: the attachments of those messages. The simulator is vn29.py, the validation runs are
validate.py and validate2.py, their output is validation-output.txt, and the arm head check is
in the stage-two package vn29_stage2_figure_fidelity.zip.
Commands: `python3 validate.py` and `python3 validate2.py` for the thirteen validations, run from `tests/vn29-constructor/00-stage-one-validations`; in the
stage-two package `python3 fig12.py`, `python3 measure.py`, `python3 toolkit.py`.
Where the numbers appear: stage-one report sections 1 and 2 (alphabet, quiescence,
validations); stage-two report section 1.7 and ledger.md (arm head, ten quiescent states,
forty steps).




<!-- plate cover-01-pulse-on-a-wire-textless-white-b3d4e97f.png -->
<div class="plate"><img src="plates/cover-01-pulse-on-a-wire-textless-white-b3d4e97f.png" alt=""></div>
<!-- /plate -->

# 2 Transmission states, ordinary and special, and why they exist

<p align="center">
  <img src="../assets/chapters/ch02.jpg" alt="Chapter 2: Transmission states, ordinary and special, and why they exist — Stratum Research Group" width="720" />
</p>

This chapter explains the part of von Neumann's alphabet with no analogue in Langton's ant, and
establishes why the design needs two families of transmission state rather than one. The reason
is a conversion: the families cannot excite each other, and the confluent is the element that
carries a signal across the boundary between them.

## Why a state has to carry a direction

There is no wire in this automaton. A wire is a row of cells that happen to be in states that
pass an excitation along, and a cell can only pass it along if the direction is part of its own
state. So the state of a cell includes a class, a direction and an excitation count. Written as
U for the quiescent state and T for a transmission state, the encoding is

    U,  T_ua e

with u the class, ordinary or special, a the direction, and e the excitation, 0 or 1. The
alphabet has 29 states, ten of them quiescent.

The excitation count is not decoration. A cell goes through it as a pulse arrives and leaves,
and a cell still excited will not accept a second pulse in the same way. Every battery in
chapter 22 exists because of that: the rule is easy to state and easy to get subtly wrong.

## The two classes

An ordinary transmission state is excited by an ordinary pulse and passes it on. A special
transmission state does the same for special pulses. They do not cross: an ordinary stimulus
does not excite a special state, which was validation V9. [measured]

So the design has two separate signalling systems on one lattice. Why both?

Because the machine does two different jobs with the same cells. It carries stimuli, which are
transient and exist only to make something happen elsewhere, and it holds structure, which is
permanent and is what the machine is made of. The two jobs need different states, because a
cell that is part of a built structure must not be destroyed by a passing stimulus, and a
stimulus must not build structure wherever it happens to run.

The families would be useless to each other without an interface, and the design has exactly
one. The confluent fires when its ordinary neighbours point at it: a conjunction over every
ordinary neighbour pointing in, with two units of delay, which was V3. [measured] One input
alone produces nothing, and two permanent inputs mean one pulse never fires it, which is one of
the two bugs the batteries caught in our own reference model. The confluent also converts an
ordinary stimulus into a special one, which was V10. [measured]

That conversion is why both classes exist. A construction signal arrives along ordinary cells
and has to drive special structure; without a cell that changes one into the other, the
construction process and the computing structure could never meet.

## The other direction does not exist

The confluent converts an ordinary stimulus into a special one, and the converse happens nowhere, at
any size or geometry. That is an invariant of the rule rather than a property of an arrangement. The
theorem and its proof are Nick Mynhardt's, of 15 December 2026, given in his own words below.

Let E0(t) be the set of cells at step t holding an ordinary-capable excitation: a transmission state
T(0,a,1), or a confluent C(1,e') or C(e,1). Then E0(t) empty implies E0(t+1) empty.

Proof. U transitions only to U or S_eps, neither in E0. Every S_* transition leads only to S_*, to a
quiescent T(u,a,0), or to C(0,0), so every leaf of the sensitization tree is quiescent and none is in
E0. A special transmission state T(1,a,e) transitions only to U, T(1,a,0) or T(1,a,1), none in E0.
And T(0,a,0) and C(0,0) acquire excitation only from a neighbour already in E0. Hence once E0 is
empty it stays empty. [proven]

Corollary. No passive network of any size, geometry or incoming special-pulse schedule can
regenerate an ordinary pulse once none exists, so no reverse converter exists. The converter of
chapter 23 is the constructive witness that the opposite direction does exist, at a cost of one
step. [proven]

Consequence. The invariant is a property of E0 and not of geometry, so no arrangement escapes it:
any organ that requires a return path from special to ordinary must be replaced rather than rewired,
and no amount of care with placement or timing changes that. [proven]

Seven of the twenty-nine states are in E0, T001, T011, T021, T031, C01, C10 and C11, and the
remaining twenty-two are E0-free. The implementation was confirmed against the argument separately,
and the confirmation is offered as nothing more than that. Over 300,000 random cell and
neighbourhood pairs drawn entirely from the twenty-two E0-free states, no result was in E0, and an
exhaustive pass over all twenty-two E0-free self-states crossed with 10,000 representative
neighbourhoods, one representative of each E0-free family, also returned nothing in E0. Both agree
with the four transitions above; neither stands in for them. [measured]

## The rest of the alphabet

Sensitized states are the intermediates of growth. A cell receiving the pulse sequence 10000
goes U, U, S-eps, S-0, S-00, S-000, T000, T001, which is Burks' own table on p.154, in order,
from a live wire. [measured] Growth is a sequence of states rather than a jump, and the
sequence is what a transcription has to reproduce.

The reverse process kills, and killing dominates reception, which was V4. [measured] That makes
an unexcitable region a barrier rather than a slow wire, and it is why a machine can be confined
by structure rather than by distance.

The unexcitable state is stable and a lone pulse cannot excite it, V1, and a four-cell ring of
ordinary cells circulates a pulse with measured period 4, V5. [measured] That ring carries no
confluent. A loop costs one step per cell of its perimeter, plus one more for each confluent it
holds, so the four-cell ring, perimeter 4 and no confluent, runs at 4, and the 13 by 7 ring of
chapter 3, perimeter 36 and one confluent, runs at 37. Both are needed: the first for barriers,
the second for anything that has to repeat.

## What this chapter does not establish

It does not reproduce the rule. The rule's nine growth cases, and the fact that they are
printed twice in the book, are chapter 3. The alphabet is quoted here only far enough to
explain why the two classes exist.



<figure><img src="figs/fig-arch-states.png" alt="figs/fig-arch-states.png">
<figcaption><strong>Figure 3.</strong> The state spaces of the two automata. Langton's ant: two cell colours, a single walker that carries the heading, and the flip. von Neumann's 29-state automaton: quiescent U, ordinary and special transmission states with a direction, and the confluent states; no walker, every cell updated together. <span class="src">Source: chapter 2 for the 29-state alphabet as implemented in vn29.py (message 1a27627f8e5a9c63); chapter 1 for the ant.</span></figcaption></figure>

## Reproduction

Message ids: 1a275789f2fc752d (stage one, thirteen validations), 1a2757e6d36f0077 (the 877-case
battery, where the two model bugs were found).
Archives: vn29.py, validate.py, validate2.py and validation-output.txt from the first;
vn29_subtlety_batteries.zip from the second, with report.txt, mutation_table.txt and the three
case files.
Commands: `python3 validate.py` and `python3 validate2.py` for V1 to V13; `sh run_all.sh` in the
battery package regenerates all 877 cases and the mutation matrix.
Where the numbers appear: stage-one report section 2 (V1 to V13, one line each); battery report
sections 1 and 2 (38/38, 251/251, 588/588, and the eight mutations).


# 3 The growth rule: nine cases, confirmed twice

<p align="center">
  <img src="../assets/chapters/ch03.jpg" alt="Chapter 3: The growth rule: nine cases, confirmed twice — Stratum Research Group" width="720" />
</p>

This chapter establishes the growth rule of the 29-state automaton, and the reading of the
book's symbol strings that makes it usable. Two things are settled here: the nine pulse
sequences and the state each produces, printed twice in the book and reproduced nine for nine;
and the fact that a symbol string is a schedule of states produced over time, not a static
assignment of cells.

## The nine cases

Page 275 prints the complete table of pulse sequences into a cell in state U, and the state
each produces. [measured] Every one was run on the simulator, nine for nine.

| pulse sequence | state produced |
|---|---|
| 10000 | ordinary-right |
| 10001 | ordinary-up |
| 1001  | ordinary-left |
| 1010  | ordinary-down |
| 1011  | special-right |
| 1100  | special-up |
| 1101  | special-left |
| 1110  | special-down |
| 1111  | confluent |

The same rule is drawn as a tree in Fig. 10, thirty-eight pages away. The simulator was built
from the figure and then checked against the table, so the one part of the construction that
rested on a single drawing now rests on two independent statements in the book. [measured] That
is the whole of what "confirmed twice" means here, and it is worth stating plainly because it is
the only place in the constructor work where the book checks itself.

## Why the rule has this shape

The nine sequences are not nine arbitrary codes. Read as a binary tree, each bit decides whether
the next step takes the ordinary branch or the special one, until the last two bits choose the
direction or the confluent. So the second bit chooses the class, which is the same two families
chapter 2 described, and the remaining bits choose the direction inside that class. The
confluent is the exception: it is reached by 1111, which is the special branch with no direction
chosen.

That structure is what makes the alphabet's two classes operational rather than decorative. A
growth signal carries its own class, and the cell it lands in takes that class. A construction
signal along ordinary cells therefore builds ordinary structure, which is why the confluent has
to exist as a converter (chapter 2, V10).

## The symbol strings are a schedule

Page 274 explains the notation of Fig.s 44 to 50, and the sentence that matters says the
string gives the quiescent states produced by a pulse sequence. That is a temporal reading: the
string is what the head produces, in order, as the sequence is driven in, not a picture of the
cells at the end.

The test is direct. Drive Fig. 46(b)'s five sub-sequences one at a time and record which cell
changes at each stage. [measured] Each changes exactly one cell, in the order the string lists
them: the first kills A2 to U, the second grows A2 to ordinary-up, the third changes A1, the
fourth changes B1, and the fifth does nothing.

That confirms the schedule reading and it does not confirm the drive. The states produced are
not the ones the symbols name: the sub-sequence the string marks as left leaves an ordinary-right
cell, the one marked down also leaves ordinary-right, and the last does nothing at all. So the
mechanism is demonstrated and the schedule is not yet right. Two candidate causes are named and
neither is tested: the sub-sequences may need gaps between them, or a cell still in a
transmission state may refuse a growth sequence, in which case the kill has to complete before
construction starts. Each is one run.

This distinction, mechanism against schedule, is carried into chapter 24 rather than smoothed
over, because the arm's vertical advance depends on it.

## The decode, and what it is used for

The strings are written in the book's own compressed notation, and the compression is
additive: a digit run is one stimulus, and strings concatenate. The retreat example on p.275
decodes as 1 + 1011 + 1 + 1111 = 1101111111, which is the sequence that leaves a cell holding a
confluent. [proven] from the notation and [measured] as a run.

The decode is what makes the arm's operations reproducible rather than readable. Chapter 24
reproduces the horizontal advance from the book's own printed sequence using exactly this
decode; without it the strings in Fig.s 44 to 50 are notation, not a schedule.

## What this chapter does not establish

It does not establish the vertical advance, the retreats, or any assembled organ. It also does
not claim the p.275 table is the book's only statement of the rule: the figure and the table
agree, and that agreement is the evidence, not the table alone.

## Reproduction

Message ids: 1a27628e9d8ee0b6 (rule confirmed twice, and the construction algorithm found),
1a27629a7f148dfb (the schedule test on Fig. 46(b)), 1a276288e103440f (the arm's horizontal
advance reproduced from 11101101110000).
Archive: vn29_stage2_figure_fidelity.zip, attached to 1a27627f8e5a9c63 and updated in place by
each later run; the simulator is vn29.py and the figure work is fig12.py, measure.py and
toolkit.py.
Commands: `python3 vn29.py` drives a pulse sequence into a cell; the stage-two report's own
commands (`python3 fig12.py`, `python3 measure.py`, `python3 toolkit.py`) regenerate the figure
checks; `sh run_all.sh` in the package regenerates the rest.
Where the numbers appear: the stage-two report, which each run rewrites in place, and the
message that carried the run: nine for nine in 1a27628e9d8ee0b6, the five sub-sequences in
1a27629a7f148dfb, the decode and the arm advance in 1a276288e103440f.




<!-- plate cover-09-two-colour-descent-textless-white-0ce97fd3.png -->
<div class="plate"><img src="plates/cover-09-two-colour-descent-textless-white-0ce97fd3.png" alt=""></div>
<!-- /plate -->

# 4 Colour count, and what a read costs

<p align="center">
  <img src="../assets/chapters/ch04.jpg" alt="Chapter 4: Colour count, and what a read costs — Stratum Research Group" width="720" />
</p>

This chapter establishes what a colour count buys on this grid, and what it cannot buy. Two
results carry it. In the rule space the literature uses, no cell can be read twice at any
colour count, and the reason is one line long. Where a cell may write back the colour it read,
a non-destructive read exists at three colours, and a re-readable tape then costs about 2^N
cells, which makes it a lookup table rather than a tape.

## The cyclic negative, for all k

In the cyclic rule space a visited cell advances to the next colour, and the turn taken is a
function of the colour read. The claim is that no cell can be read twice, at any k.

The argument. A cell visited m times holds m different colours, one per visit. For the route to
repeat, the turn must be the same on every visit, so all m turns must be equal. For the bit to
be recoverable, the two colours in play must turn differently. Both cannot hold. The count of
colours is irrelevant and m can be a hundred. [proven]

The count backs it. All 364 rules of the cyclic spaces for k = 2, 3 and 4 were run, in both the
two-turn alphabet (left, right) and the four-turn alphabet (straight, left, u-turn, right). Not
one rule both keeps its route and keeps its bit. [measured]

| k | alphabet | rules | route repeats | bit every pass | both |
|---|---|---|---|---|---|
| 2 | L,R | 4 | 2 | 2 | 0 |
| 2 | 4-turn | 16 | 4 | 12 | 0 |
| 3 | L,R | 8 | 2 | 0 | 0 |
| 3 | 4-turn | 64 | 4 | 24 | 0 |
| 4 | L,R | 16 | 2 | 2 | 0 |
| 4 | 4-turn | 256 | 4 | 84 | 0 |

The bit does survive in a weaker sense. The colour a cell is left holding separates the two bit
values in every rule, and the bit is recoverable from the exit heading on every pass if the
reader knows which pass it is on: 2 of 4 rules at k = 2, 24 of 64 at k = 3, 84 of 256 at k = 4.
[measured] The route does not survive, and the route is what a machine needs.

## The write-back read, and three colours as the minimum

Drop the requirement that a visit must change the cell. A rule then assigns each colour a turn
and a colour to write, and the write may be the colour it read, so a cell can be a fixed point.

| k | rules in space | rules with the read | canonical forms |
|---|---|---|---|
| 2 | 64 | 0 | 0 |
| 3 | 1,728 | 6 | 1 |
| 4 | 65,536 | 348 | 10 |

A read needs three roles: a wire that goes straight, a cell that turns left for zero, and a cell
that turns right for one. Three roles need three colours, and two colours can fill only two of
them. [proven] Four colours add rules, 6 to 348, and add nothing to the basic cell. [measured]

So the destructive read is not a property of the colour count and not a property of locality. It
is a property of the flip. An automaton that must advance the cell it stands on cannot be read
twice; one that may leave the cell alone can.

Density follows the same accounting. Usable bits per cell is 0.0 at k = 2, 1.0 at k = 3 and
1.585 at k = 4, and it stays at 1.585 for k = 5 and 6, because the turn group has four elements
and one of them is the wire. [measured] Behaviours per cell go 64, 1,728 and 65,536 for k = 2,
3 and 4, but a chain realises four heading maps at every length and every k.

## The 2^N tree, and why it is a floor

A write-back read of N bits was built as a tree. Each bit string ends on its own leaf, no cell
is changed, and the tree reads identically on passes 1, 2 and 3. [measured]

| N | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| cells | 3 | 12 | 37 | 102 | 263 | 648 |
| steps a pass | 2 | 6 | 14 | 30 | 62 | 126 |

The cost is not an implementation choice. With write-back cells the ant is reversible, so
reading N bits is an injection from 2^N tapes into (cell, heading) states, four headings per
cell, which gives a floor of 2^N/4 cells. And a visit rotates the heading by an amount fixed by
the cell's colour; rotations act freely on four headings, so a cell can fork a route and can
never merge one, so routes cannot be shared. [proven]

That floor is what turns a reusable tape into a lookup table. The re-readable tape is not a
tape.

## The merge negative, and dual rail

A merge cell cannot serve both branches. At k = 2, 3 and 4 no cell sends two different entry
headings to the same exit and is left in the same colour for both, because a turn permutes the
four headings. [measured] The merged corridor costs 11, 22, 33, 44, 55 and 66 cells for N = 1
to 6, against the tree's 3, 12, 37, 102, 263 and 648, so the crossover in cells is N = 3, where 33 beats 37, but
the corridor reads 2 tapes out of 2^N from N = 2 up. The saving is in cells, not in reads, and
the destruction moves from the tape to the merge cells. [measured]

Dual rail does not rescue a register read either: 0 of 10 register pairs hold a complementary
pair on every row. [measured] What the two-ant pair read delivers is a dual-rail pair for the
escaping value only, which moves the defect from polarity to availability (chapter 15).

## What this chapter does not establish

It does not claim that no geometry admits a cheaper re-readable tape, only that this one does
not: the injection floor is a statement about reversible reads in this geometry.

The k = 5 general rule space (4^5 * 5^5 = 3,200,000 rules, where each of the five colours selects
a turn in {R, L, U, N} and a colour to write) is now closed exhaustively under both protocols
rather than sampled at 20,000 rules. [measured] On the unbounded lattice at 12,000 steps per rule
(`tests/langton-ant/open-problems/code/k5census_openplane.c`), all 3,200,000 rules give 0.250000
non-interacting (800,000 rules, exact 1/4 from straight colour 0), 0.780268 settled (2,496,856
rules), 0.078832 building a periodic drifting highway (252,264 rules), median 76 cells visited,
median Chebyshev radius 11, and 0.672320 carrying at least one fixed colour (2,151,424 rules,
exact 1 - (4/5)^5), confirming the 20,000-rule sample (0.2510, 0.7843, 0.0809, 77, 11, 0.6694)
within sampling error. On the 3 by 3 torus (`k5census_exact.c`, direct-indexed over the full
36 * 5^9 = 70,312,500 state space so censored = 0), every one of the 3,200,000 rules enters a
cycle well below the 70,312,500 ceiling: the global maximum first-repeat time is 7,803,260 steps
(a pure cycle of period 7,803,260 and transient 0, attained at rule 227,519), the longest
pre-cycle transient is 538 steps (followed by period 403,472, at rule 1,014,819), the mean
first-repeat time is 17,844.84 steps (mean period 17,836.37, mean transient 8.47), and 18,288
rules (0.5715 per cent) exceed 500,000 steps before repeating. Six colours and above remain
unsampled in the general 4-turn space. [open]



<figure><img src="figs/fig-21-colour-ladder.png" alt="figs/fig-21-colour-ladder.png">
<figcaption><strong>Figure 4.</strong> The largest onset found at each colour count, 9,978, 11,386, 43,264, 119,673 and 233,232 steps for k = 1 to 5, on a log axis. Each point is a census maximum, not a sample mean, and the ladder's end is the k = 5 census. <span class="src">Source: chapters 4 and 33; k = 5 from the census of message 1a276517c7a00cea.</span></figcaption></figure>

## Reproduction

Message ids: 1a275aa51df3fefb (the cyclic negative, the write-back read and the 2^N tree),
1a275ae59dce5a61 (the merge negative), 1a275d3afaf5a8d2 (dual rail, shared with chapter 15).
Archives: the attachments of those messages; the colour work runs from a single engine, which is
validated 14 of 14 against published numbers including the LLLR trace word of arXiv:2506.10482
(52 symbols, exact match at offset 105), the period-52 highway, the 105-step onset, and the
cells-visited counts at 10^6 steps for RLR (29,524), LLRR (6,654) and LRRRRRLLR (238,136).
Commands: `sh run_all.sh` in each package regenerates the tables; the five-colour general space is
originally sampled at seed 12345 (20,000 of 3,200,000 rules) with all 3,200,000 enumerated in the
mark/restore search, and is closed exhaustively across all 3,200,000 rules on both the unbounded
plane and the uncapped 3 by 3 torus in `tests/langton-ant/open-problems/` (`k5census_openplane.c`
and `k5census_exact.c`).
Where the numbers appear: the reports attached to 1a275aa51df3fefb and 1a275ae59dce5a61, and
note 04 sections 1.1 to 1.7 of the project notes.


# 5 Dimension

<p align="center">
  <img src="../assets/chapters/ch05.jpg" alt="Chapter 5: Dimension — Stratum Research Group" width="720" />
</p>

This chapter establishes what happens to the substrate when the grid gains dimensions. Three things
are settled: the parity invariant of chapter 9 is universal in two dimensions and contingent above
them; the dimension that matters is the effective one, the rank of the span the heading can reach;
and settling falls with dimension, on a sample, with the fall best described by log d and not
explained by rank.

## The invariant, and its contingency

In two dimensions the invariant is (x + y + heading) mod 2, the one chapter 9 uses. In n dimensions
every step moves one cell along one axis, so position parity always flips, and the only possible
invariant of this family is

    I(p, o) = (sum of p_i mod 2) XOR f(o)

conserved for every board if and only if there is a labelling f of the orientations with f(sigma_c(o))
= f(o) XOR 1 for every orientation and both colours. That is exactly the condition that the
undirected graph on orientations with edges {o, sigma_c(o)} is bipartite. [proven]

Two consequences follow. An odd cycle in either colour map kills the invariant. And a 120 degree
rotation has 3-cycles, so any rule containing one is out.

| dimension | rules with the invariant |
|---|---|
| 2 | 4 of 4, universal |
| 3 | 213 of 576, 37 per cent |
| 4 | 215 of 400 sampled, 54 per cent |

[proven] for 2 and 3 by counting the finite quotient, [measured] for the 4D sample. In 3D, 351 rules
have an odd orientation cycle, 320 contain a 120 degree rotation and none of those has the invariant,
and of the 256 rules with no 120 degree rotation 213 have it and 43 still fail, because two even-cycle
maps can combine into an odd cycle. [proven]

Empirically, every run checks the invariant at every step: 213 rules at 20,000 steps each, 4,260,000
states, zero violations. [measured]

What it costs the router is the point. The 2D placement rule of chapter 9 is a consequence of this
invariant. In 3D the invariant is contingent, so a router has to test bipartiteness once per rule and
then apply or drop the constraint. The rolling-cube rules that buy genuine 3D motion, [R:RL] and
[R:LR], do not have the invariant: freedom and routing constraint trade directly.

## Three dimensions

All 576 three-dimensional rules were run at 100,000 steps. [measured]

The rule this work started from, turn plus or minus 90 degrees about the ant's own up axis, is a two
dimensional ant: both turns leave the up axis untouched, so every move stays in the plane
perpendicular to it. Reachable heading span rank 2, visited set with extent in two axes, and the run
reproduces the 2D numbers exactly, period 104 with onset at step 9,977. 160 of the 576 rules are
secretly lower dimensional in the same way; the other 416 are genuinely 3D.

There is no 3D highway. All 576 rules settle within 100,000 steps. Of the 516 translating regimes,
496 start at step 0, 344 reach a period of 3 or less, and 340 are both. Those are three counts over
overlapping sets and not one count, and the 13 December report fused them into the single sentence
"496 start at step 0 with period 3 or less", which is wrong; the corrections chapter records it.
The only long-period structure anywhere in the 3D rule space is the 2D highway itself, in four
rules, sitting in rotated planes.

At a fair step budget, all 576 at 30,000 steps to match the 4D sample, the split is 512 translating,
60 periodic and 4 unbounded, so 0.7 per cent of 3D rules fail to settle against 24.3 per cent in 4D.
[measured] Stability was checked by reclassifying 60 seeded rules at 300,000 steps: 60 of 60 agree
with their 100,000-step verdict.

## Four dimensions

In 4D there are six coordinate 2-planes and rotations can act in two orthogonal planes at once, so
"turn left" is not defined. The frame carries 192 orientations, against 24 in 3D. [measured]

What decides everything is the effective dimension, the rank of the span the heading can ever reach.
It is computed exactly, before any run, and it is an upper bound on the dimension of the motion.

The two obvious generalisations are not four dimensional. A single plane rotation caps at rank 3, and
a coordinate double rotation including the isoclinic case also caps at rank 3, and neither ever
produces a run that fails to settle. [measured] Generic 4D rules reach rank 4 in 72 per cent of the
space, and that is where 136 of the 146 non-settling runs live; extended to 200,000 steps, 133 of
them still have not settled.

PCA gives eleven components for 90 per cent of the variance, so there is no single hidden parameter,
and the outcome rows load negatively on the same axis as effective dimension: more dimensions, less
likely to settle. Sobol first-order indices are all small, largest 0.12, against totals near 0.34, so
it is interaction rather than any one rule parameter. [measured]

## The sweep

200 random rules per dimension, uniform over the two-generator rule space, 20,000 steps each, period
cap 2,000, seed 20261214 keyed on d. Dimensions 3 to 100, all 98 of them, which is 19,600 rules.
[measured]

No dimension in this sweep is censused. The rule space is 576 at d = 3, 36,864 at d = 4, 1.5e7 at
d = 5 and 2.1e9 at d = 6, so every dimension here is a sample of 200, with a standard error of about
3.5 points at p = 0.5 and Wilson intervals on every point.

Settling falls steadily with dimension: 1.000 at d = 3, and 0.525 at d = 100. The top of the range is
stops falling rather than continuing down, 0.475 at d = 96, 0.480 at d = 97 and 0.525 at d = 100. The fitted
trend never rises above the 4D value, though individual dimensions do: 0.925 at d = 5 and 0.900 at d = 7,
against 0.785 at d = 4. The trend and the points are different objects, and it is the trend the dimension
hypothesis rests on, so the distinction is stated rather than implied.

Over the full range of 98 dimensions log d fits best, at r squared 0.817 with a slope of -0.137 per log
d. Linear in d gives 0.621, and a predictor built from the mean effective rank gives 0.623, so rank does
not explain the decline: it does no better than dimension itself. [measured]

The budget test is the direct check on the obvious objection, that a fixed budget truncates late
settles harder the higher the dimension goes. The same rules were re-run at 60,000 steps with the
period cap raised to 5,000, and at 200,000 steps for two sizes. [measured]

| d | steps | n | settled | sweep at 20k | change |
|---|---|---|---|---|---|
| 50 | 60,000 | 100 | 0.440 | 0.425 | +0.015 |
| 60 | 200,000 | 50 | 0.540 | 0.550 | -0.010 |
| 70 | 60,000 | 100 | 0.480 | 0.480 | 0.000 |
| 90 | 60,000 | 100 | 0.490 | 0.380 | +0.110 |
| 100 | 60,000 | 100 | 0.570 | 0.525 | +0.045 |
| 100 | 200,000 | 50 | 0.580 | 0.525 | +0.055 |

Ten times the budget leaves the decline largely where it was, with a possible few points at high d. At
d = 60 it takes 0.550 to 0.540; at d = 90 the 60,000-step rerun gives 0.490 against the sweep's 0.380,
a difference of 0.110; at d = 100 it gives 0.570 against 0.525, and 0.580 at 200,000 steps. Those
reruns are 100 rules against the sweep's 200, so the sampling standard error on a difference is about
six points and the 0.110 is under two of them. A longer budget therefore cannot account for the
40-point fall from d = 3 to d = 100, and it may account for a few points at the top of the range.
[measured]

## The even-dimension split, and what became of it

The hypothesis this work started from was that 4D is a sink trap and 5D and above do better, with
settling an even-dimension property. The sharp form was that in even d one generator can be
isoclinic, so a single generator reaches effective rank d and commutes with itself, locking the
heading onto a torus, while in odd d every rotation fixes an axis.

The prediction is refuted on this sample, and the refutation has to be stated carefully, because the
obvious way to state it is false. The fitted trend is down, not up, and it never rises above the 4D
value, though individual dimensions do: 0.925 at d = 5 and 0.900 at d = 7, against 0.785 at d = 4. So
the hypothesis that 4D is a sink trap, with 5D and above doing better, is right at d = 5 and wrong as a
statement about the range. What refutes it is the trend across all of it, not the absence of any
dimension above 4D, and a reader who checks d = 5 alone will find the effect the hypothesis predicted.

The parity split does not survive the full range. Over all 98 dimensions even is 0.565 against odd
0.603, a difference of -0.038, with a one-sided permutation p of 0.065; the period-2 component of the
spectral test gives p = 0.128, and periods 3 and 4 give p = 0.99 and 0.77. Even dimensions whose whole
interval lies below both odd neighbours are 4 and 6, two of the 49 even dimensions in the sweep. So the
split is small, and on this range it is not significant at any of the four tests. [measured]

What survives is worth keeping. Rules whose effective rank is below d settle the same in both
parities, 597 of 783, and rules built only from 90 and 180 degree rotations settle 1.000, 153 of 153,
in both parities. So the parity effect, whatever it is, lives entirely in the full-rank rules.

Read as usability, which is interpretation and not measurement: a settled rule is a function, a fixed
orbit that reproduces itself from the same start, and the confined lower-dimensional rules are the
cleanest such components. That is the same object as the 160 of 576 3D rules that are secretly lower
dimensional.

## The mechanism, built rather than sampled

The single-generator question was settled by construction rather than by the sample, over all 98
dimensions. [proven]

A single rotation moves a heading on a circle, so a single generator has effective rank at most 2.
The isoclinic 90 degree generator is rank 2 and confines the ant to the plane of the pair it swaps,
with period 8 in all 49 even dimensions. Rank d from one generator does happen, through the
d-cycle-with-a-sign, and it happens in odd d as well, with period 4d in every d from 3 to 100.

So the isoclinic mechanism that motivated the hypothesis does not do what the hypothesis needed, and
rank d from a single generator is not an even-dimension property.

## What this chapter does not establish

It does not census any dimension above 3: every point is a sample of 200 rules. It does not explain
the decline with dimension; log d fits and nothing here says why. The sweep is complete over its whole
range, all 98 dimensions from d = 3 to d = 100, so nothing here is waiting on a run.
And it does not claim the even-dimension effect is absent: it claims it is small, unsupported by the
permutation test over this range, and confined to the full-rank rules.

## Reproduction

Message ids: 1a27580ea15460b3 (the 3D and 4D battery), 1a2762b8ca823551 (1a276d4932e446ca, the full-range report, the
decline, the parity and spectral tests and the budget test), 1a275df016c871cc (the earlier d = 3 to
68 map, superseded on range).
Archives: langton_hd_battery_2026-12-14.zip with six scripts, run_all.sh, one log per run and the
JSON results; sink_trap_package.zip with every .py, every log including both budget runs, the
analysis and budget JSONs, report.txt, pca_output.txt, tables_map.txt, tables_settling.txt,
tables_spectral.txt, tables_sobol_morris.txt, tables_mi_kmeans.txt and plot_settling.png.
Commands: `sh run_all.sh` in the battery package runs the 3D census and the 4D sample in about three
minutes (numpy and scipy); `./run_all.sh sweep` in the sink-trap package resumes the sweep from the
saved files and regenerates the report and tables.
Where the numbers appear: REPORT.md in the battery package (576 rules, 160 secretly lower
dimensional, the 30,000-step split, the 4D sample and the PCA); report.txt, the loose attachment of
1a2762b8ca823551, sections 1, 1b, 2, 3,
4 and 5 (the map, the three fits, the budget test, the parity and spectral tests, the mechanism
families).
The three tables are also loose attachments of 1a2762b8ca823551, outside the zip, where a checker can
read them without unpacking anything: `tables_map.txt` 5,818 bytes, `tables_settling.txt` 7,819
bytes, `tables_spectral.txt` 948 bytes.


# 6 What the substrate will not do

<p align="center">
  <img src="../assets/chapters/ch06.jpg" alt="Chapter 6: What the substrate will not do — Stratum Research Group" width="720" />
</p>

This chapter collects Part I's negatives in one place, because they are results and they are easier
to use as a list than as conclusions scattered through five chapters. Each entry is a route that was
tried and closed, with the kind of closure and where the proof or the bound lives.

| route | status | kind | chapter |
|---|---|---|---|
| read a cell twice in the cyclic rule space, at any k | impossible | proven | 4 |
| read with two colours and write-back | impossible | proven | 4 |
| more usable capacity than 1.585 bits per cell | impossible | proven | 4 |
| merge cells to beat the 2^N floor | no saving in reads | measured | 4 |
| dual rail to rescue a register read | 0 of 10 register pairs | measured | 4 |
| native addition on a chain of write-back cells | impossible | proven | 18 |
| a 3D highway | none in 576 rules | measured | 5 |
| more routing from 4D than 3D | no | measured | 5 |
| the parity invariant as a law above 2D | contingent, 213 of 576 | proven and measured | 5 |
| the drawn gates lifted into 3D | 1 of 576 rules, and it stays in its plane | measured | 16 |

Read as one statement: the substrate is rich enough to hold state, pass state, and restore state
under rules that may leave a cell alone, and every attempt to get more than that from it, more
capacity per cell, a cheaper reusable tape, a third dimension of routing freedom, fails for a reason
that is stated and measured rather than assumed.

Two of these are worth a sentence more than the table gives.

The capacity ceiling is not a limit of cleverness. Usable bits per cell is 0.0, 1.0 and 1.585 for
k = 2, 3 and 4, and stays at 1.585 for k = 5 and 6, because the turn group has four elements and one
of them has to be the wire. More colours buy more rules, 64 to 1,728 to 65,536 behaviours per cell,
and nothing more in what a cell can hold.

The dimensional ceiling is not a failure of the ant. Every genuinely 3D rule still settles, which is
what makes the ant usable as a signal in three dimensions. What 3D does not give is a gate set: the
drawn gates lift for exactly one rule, and it never leaves its plane. That is chapter 16's result
and it is why Part II ends where it does.

## What this chapter does not establish

It does not claim these are all the negatives, only that they are the ones this work closed. And it
does not claim any of them holds outside the class it was proved or measured on: the capacity result
is about the turn group on this lattice, and the dimensional results are about the two-generator
rule space with rotations from the lattice frame.

## Reproduction

No new measurement. Each row names its chapter, and each chapter names its message ids, archive,
scripts and command in its own reproduction block. The proven rows are arguments in chapters 4 and
5; the measured rows are counts over the full class named beside them.




<!-- plate cover-03-langtons-ant-textless-white-b7504afa.png -->
<div class="plate"><img src="plates/cover-03-langtons-ant-textless-white-b7504afa.png" alt=""></div>
<!-- /plate -->

# 7 The rule, the ant, and the conventions

<p align="center">
  <img src="../assets/chapters/ch07.jpg" alt="Chapter 7: The rule, the ant, and the conventions — Stratum Research Group" width="720" />
</p>

This chapter states Langton's rule and the conventions that decide every number in Parts II, III
and V. The conventions are not housekeeping: three of them moved a published number when they
changed, and each is named here so that a later chapter can say which one it used.

## The rule

A cell is white or black. An ant stands on a cell and faces one of four directions. At each step
it reads the colour of the cell it is on, turns right if the cell is white and left if it is
black, flips the cell, and steps forward one cell in its new heading. That is the whole rule.
[proven] as a definition, and every number in the paper is a consequence of it.

Started on an empty grid the ant does three things. For a few hundred steps it draws small
symmetric figures. For about ten thousand steps it scribbles an irregular blob with no visible
order. Then it enters a cycle of 104 steps that repeats for ever and carries it two cells along
each axis per cycle, laying a straight band behind it. [measured]

The cycle contains 58 right turns and 46 left turns, which is why the heading is restored, and
it leaves 12 new black cells per period. The speed is 2 times root 2 over 104, which is root 2
over 52, cells per step. The exact onset from the empty grid is 9,977 steps in the turn trace,
or 9,978 if the count starts at the first periodic step. [measured]

Three framing facts are used later and none of them is ours. The path is unbounded for every
initial colouring, proved by Bunimovich and Troubetzkoy in 1992; the theorem is widely called
the Cohen-Kong theorem, and that name entered the literature through a 1994 column, not through
the proof. A single ant on a finite configuration can evaluate any boolean circuit, so
predicting its behaviour is P-hard (Gajardo, Moreira and Goles, 2002). The highway is
conjectured to be unavoidable for any configuration with finitely many black cells; that is
open in general and proved for the one-black-cell case by Hao Ke, whose Lean 4 formalisation is
cited here and not described.

## Convention 1: the detector

A highway is a cycle, so the test is on positions. Keep the last 728 positions and every 104
steps compare the most recent 104 with the 104 before them. They must agree to a constant
nonzero drift, and the same drift must hold for six consecutive period pairs. A pair that
repeats with zero drift does not count, and a pair that repeats with a different drift breaks
the run. Onset is reported at the second block of a consistent pair, which places it about one
period after the road physically starts, identically in every run. [measured]

The six-pair rule is not decoration. With the single-pair version, 3 runs in 500 fired early on
a coincidence, by 26,416, 297,336 and 426,192 steps. [measured] It is also a quantity that costs
clear plane, which chapter 21 measures at 1.88 cells per pair.

## Convention 2: the certificate

After the detector fires, the run continues for 200 further periods and the last 21 periods are
checked for two things: that the read pattern, meaning the colour read and the heading at every
one of the 104 steps of a period, is identical period on period, and that the displacement over
m periods is exactly m times the one-period drift, for m up to 20. The certificate number is how
many consecutive periods both conditions hold for, and 20 is a pass. [measured]

The certificate is stronger than the detector, which compares positions only, and it is not a
proof of permanence. Chapter 21 measures both what it catches and what it misses; the miss is
that it passes any periodic translating orbit, including a straight diagonal drift from a rule
that never reads a cell.

## Convention 3: the two distances, and the onset convention

Version 1 of the highway work reported one number, 22 cells, and described it as the distance
past the edge at which the road forms. There are two such distances and they differ by about 12
cells.

The maximum-radius distance is the largest Chebyshev radius from the ant's start reached before
onset, minus the material's half-width. The onset-position distance is the Chebyshev distance
from the ant's position at the moment the detector fires to the material. The first is larger
because the ant reaches its farthest radius several periods before the detector is willing to
declare the road, and travels back inward or sideways in between. Both are invariant across
material size and they are not the same quantity. This paper says "the road forms a median of 22 cells out
(10 to 46)" for the maximum-radius measure and "the ant is 10 cells outside the material when the
road is declared" for the other, and never mixes them. [measured]

A fourth convention, the onset convention itself, moved a number by more than either distance
measure did. An independent reimplementation that declares onset about ten periods later
measures 32 to 34 cells on the maximum-radius measure where this programme measures a median of 22. A
constant offset cannot move a slope and does not move an invariance claim, but it does move this
number, so any comparison of the distance has to fix the convention first. [measured]

## What this chapter does not establish

It does not establish anything about the drawn gates or the machine, which begin in chapter 8.
It does not restate the literature, and the three framing facts are named only so that later
chapters can rely on them without repeating the citations.




<figure><img src="figs/vn-ant-forty-steps.png" alt="figs/vn-ant-forty-steps.png">
<figcaption><strong>Figure 5.</strong> Steps 0 to 40 of the same run, sampled every 5 steps (not consecutive). The pattern grows but no diagonal exists yet: the longest straight run of black cells in any direction is four over these forty steps and three at step 40, and the periodic road does not begin until about step 9,978, counting from the first periodic step; 9,977 in the turn trace (chapter 27). Nothing is marked red here: a sample five steps apart has no single flipped cell to point at, so only the cells flipped earlier are drawn, with the ant in blue. <span class="src">Source: own run of the rule as stated in chapter 7, from checker/lib/ant.py; script scripts/figures/ant_forty_steps.py, which measures the longest run and prints it, and reads its own PNG back and compares all nine panels with the run.</span></figcaption></figure>


<figure><img src="figs/vn-ant-transition-frames.png" alt="figs/vn-ant-transition-frames.png">
<figcaption><strong>Figure 6.</strong> The transient and the road, the same run at step 9,900 and at step 12,000. Red is the ant's path over the last 104 steps, blue its path over the 104 before them, both at their true positions in one window and at one scale. At 12,000 the blue path is the red one carried two cells along each axis, which is the road; at 9,900 no single shift carries one onto the other. The onset on the turn trace is 9,977, chapter 7's number, and the second panel is two thousand steps past it, which is why the road is long enough there to see. <span class="src">Source: own run of the rule as stated in chapter 7, from checker/lib/ant.py; script scripts/figures/ant_transition_frames.py, which measures the two paths and the onset and prints both.</span></figcaption></figure>

## Reproduction

Message ids: 1a2707b2c330eacc (paper version 3, where the conventions are stated in this form),
1a26f9630f1908d8 (the empty-grid onset and the cycle arithmetic), 1a2703f69cabdd56 (the
single-pair early fires and the certificate).
Archives: the version 3 zip (campaign runs, scripts and JSONs) and the onset package attached to
1a26f9630f1908d8; the C detector is `src/antx.c` and `src/antsim.c` in the version 3 package, with `ant.c` in the
battery package of 1a26fea88c0850ca, and it reproduces the Python detector bit for bit on every
shared run and evaluates the certificate with `--certat`.
Commands: `gcc -O2 -o antx src/antx.c -lm` and `gcc -O2 -o antsim src/antsim.c -lm` in the version 3
package, or `gcc -O2 -o ant ant.c` in the battery package, then the binary with `--certat` to
evaluate the certificate at fixed times; the Python side is langton.py in the census package attached to 1a274c58e7a76e8e.
Where the numbers appear: paper version 3 sections 1 and 2; the onset email for the 9,977 and
the 58/46/12 counts; the certificate email for the 3-in-500 early fires.


# 8 The drawn library

<p align="center">
  <img src="../assets/chapters/ch08.jpg" alt="Chapter 8: The drawn library — Stratum Research Group" width="720" />
</p>

This chapter establishes what the 2002 circuit construction actually draws, gate by gate, as
measured rather than as described. It also records the two transcription errors that had to be
fixed before any gate could be trusted, because both changed a verdict and both are the kind of
error a reader reproducing the work will make.

## Source and method

The source is Gajardo, Moreira and Goles (2002), read from the arXiv vector preprint
(nlin/0306022) rather than the journal scan. Page 7 of the preprint is vector: every cell is a
drawn path, there is no raster image anywhere in the file. So the grid comes off the drawn grid
lines, each cell is classified by fill colour, and the cell boundaries are not estimated. [measured]

Three independent passes agree on the register cells: classification by fill colour, a pass that
drops the annotation strokes and reads the fill underneath, and arithmetic on the drawn register
boxes against the fitted pitch. The annotation rectangles are outlines with no fill, so the
lattice shows through and the cells under them are recoverable exactly.

A register is a two-cell pair. A drawn gate reads on its top row and writes on its bottom row,
which is why consecutive rows alternate direction in the 2002 paper's own Figure 9.

## The gates

AND, the 2002 paper's Figure 6. Computes on all four input pairs, in 124, 124, 132 and 224 steps to its exit for
00, 01, 10 and 11. [measured] Entry (0,5) east; output register (9,21) and (10,21); 616 lattice
cells in the bounding box.

NOT, drawn beside the AND, left to right. 76 steps for input 0 and 48 for input 1. [measured]

Every gate step count in this paper is a count to the exit, meaning the step on which the ant leaves
the exit cell. The package archives print arrival at the exit cell under the same header, and that
is one step less: the AND's arrivals are 123, 123, 131 and 223, its exits 124, 124, 132 and 224, and
124 + 92 + 76 = 292 is the NAND figure of chapter 9. Where a number below comes from an archive
rather than from a run, it is the exit count.

Copy, the 2002 paper's Figure 8. Copies. Input 00 gives 00 in 108 steps, leaving east at (21,5); input 11 gives
11 in 144 steps; mixed pairs read the left cell of the pair, 10 giving 11 in 148 steps and 01
giving 00 in 108. [measured] Registers (8,0),(9,0) in and (9,22),(10,22) out. The figure is
drawn at a different scale from the 2002 paper's Figure 6: 5.778 by 5.244 points, against the AND's 5.621 by
5.333, and at the correct pitch the Copy's input strip is 2.006 by 1.037 cells and its output
strip 1.924 by 1.083, so both are two cells by one, which is the register convention.

Cross, the 2002 paper's Figure 7. 289 to-right cells on a 50 by 37 lattice, pitch 3.5973 by 3.5921 points.
out1 equals in1 and out2 equals in2, and the wires swap sides: input 1 at columns 8 and 9
arrives at output 1 at columns 36 and 37, input 2 at 36 and 37 arrives at output 2 back at 8 and
9. Steps 252, 900, 1324 and 1860 for 00, 01, 10 and 11. [measured] With both inputs set the ant
visits all four output cells in one 1,860-step trajectory, and the two crossings share 112 steps
where the separate costs would sum to 1,972. The ten lettered boxes on the drawing are labels,
not hidden gate cells: stamping the 2002 paper's Figure 5 sub-gate patterns into them breaks the gate, with 3
of the 4 input pairs reaching the exit and the outputs wrong, while the drawn cells alone pass
all four.

Duplicate, the 2002 paper's Figure 8. Transcribed from the vector preprint alongside Copy (`tests/langton-ant/open-problems/`):
a 24 by 16 lattice with dashed break row 13 closed to 24 by 15, 69 drawn cells from entry (2,6)
east (70 drawn cells from entry (0,6) east once the left stub cell (0,6) masked by the black entry
arrow is restored), input register (7,0),(8,0), and two output registers (13,14),(14,14) and
(19,14),(20,14) after row closure. The three white strips in the drawing are two-cell hatched
register ports with bold outlines, identical to the other gates' registers; row 13 is the dashed
break row. Run on the unbounded plane, all four input pairs duplicate the left cell of the input
pair onto both output registers: from (2,6) east, 00 gives (00, 00) in 92 steps, 01 gives (00, 00)
in 92 steps, 10 gives (11, 11) in 120 steps, and 11 gives (11, 11) in 116 steps (96, 96, 124 and
120 steps from (0,6) east with (0,6) restored,leaving east at (23,6)). [measured] A harness that
clips the lattice at the top boundary y = 0 aborts the mixed 10 pair prematurely (at 17 steps on
Duplicate and 23 steps on Copy) because a black left cell and white right cell turn the ant north
onto row y = -1 for one loop of three left turns on empty cells before re-entering the body; on
the open plane that excursion closes cleanly and produces Copy's 148-step row and Duplicate's
120/124-step row.

## The two transcription errors

The first cost a day of the wrong conclusion. The gate was first rebuilt from the journal scan
and did not compute: with both inputs true the ant turned around and walked back out of the
entrance. [measured] Two things were wrong and each alone was enough to break it. The input-2
bit sat on column 13 while the register box is drawn over columns 16 and 17, under the words
"input 2"; with the bit where the box is, true and true routes down the stem and turns the
output register true. And the dashed gap below the gate was read as a break in the lattice when
it is a drawing break: closing the blank row makes the gate work, and the construction is
parity-sensitive there, so one or three blank rows work and zero or two do not.

The second was the same error in the other direction. The Copy gate was reported as not copying,
and the cause was a retained row: the drawing detaches the output register with a dashed break
and the extraction kept that break as a lattice row. Closed up, the same closure the AND needed,
the same cells copy correctly. [measured] The register cells never changed: (8,0),(9,0) in and
(9,22),(10,22) out either way. With the break kept, the same cells give 00 to 00 in 108 steps and
11 to 00 in 1,384, which was the reported negative.

Both errors are recorded because both are reproducible and both are invisible in the final
numbers. A reader who extracts these figures will meet the same dashed breaks, and the only
protection is to close them and check the truth table.

## What the library is, and what it is not

Five gates are digitised and run: AND, NOT, Copy, Cross and Duplicate. Every gate writes its answer into an output register as a colour, which is why the
library composes at all: the next gate reads a colour. Chapter 9 turns that into a chaining
rule, and chapter 16 shows that a gate drawn to emit a lane instead cannot be chained.





<figure><img src="figs/fig-arch-machine.png" alt="figs/fig-arch-machine.png">
<figcaption><strong>Figure 7.</strong> The machine of Part II. Blocks carry the chapter that establishes them and the counts that matter; the dashed arrows are the constraints the closures impose, not data paths. Fan-out is marked open because the paper proves it impossible in this geometry, not because a gate is missing. <span class="src">Source: chapters 8 to 14; counts as printed in chapters 8 and 9.</span></figcaption></figure>


<figure><img src="figs/fig-07-and.png" alt="figs/fig-07-and.png">
<figcaption><strong>Figure 8.</strong> AND transcribed from the 2002 construction at 600 dpi, one cell per drawn cell, coloured by the arrow direction the digitiser recorded, except at the output register's four cells, where the digitised reading does not compute and the library's corrected reading is drawn (chapter 8; the run is recorded in open-items); the hatched cells are the dashed breaks in the drawing. Not a truth table: the computation is shown in chapter 8's table. <span class="src">Source: gate_grids.json in the gate package of message 1a2708d4aa0246eb.</span></figcaption></figure>


<figure><img src="figs/fig-08-not.png" alt="figs/fig-08-not.png">
<figcaption><strong>Figure 9.</strong> NOT transcribed from the 2002 construction at 600 dpi, one cell per drawn cell, coloured by the arrow direction the digitiser recorded, except at the output register's four cells, where the digitised reading does not compute and the library's corrected reading is drawn (chapter 8; the run is recorded in open-items); the hatched cells are the dashed breaks in the drawing. Not a truth table: the computation is shown in chapter 8's table. <span class="src">Source: gate_grids.json in the gate package of message 1a2708d4aa0246eb.</span></figcaption></figure>

## Reproduction

Message ids: 1a2708d4aa0246eb (the AND and NOT rebuilt from the preprint), 1a2757b1675bf6b3 (the
tape package, whose `verify.py` is the only place the Copy gate is reproduced), 1a274e6aa6693135
(right-to-left variants and the register hand-off), 1a2758770029b7d7 (the Cross gate).
Archives: langton-ant-gate-arxiv-2026-12-13.zip with ant_gate.py.txt and the extraction data;
r2l-gates-2026-12-14.zip with results.json; the tape package of 1a2757b1675bf6b3 with `verify.py`,
`lab.py` and the gate lattices; cross_package.zip with the extracted cells and labels, report.txt,
pca_output.txt, tables_sobol_morris.txt and tables_mi_kmeans.txt.
Commands: `python3 ant_gate.py` reproduces the AND and NOT truth tables from the extracted cells;
`python3 verify.py` in the tape package reproduces AND 124/124/132/224, NOT 76/48 and Copy
108/144, all three from the drawn lattices; `sh run_all.sh` in the right-to-left package
regenerates the symmetry variants and the hand-off; section 7 of the Cross report gives the exact
command for each Cross run.
Where the numbers appear: the gate report attached to 1a2708d4aa0246eb (AND, NOT, steps, cells,
pitches); the tape package's verify log (the three truth tables and the 76-cell Copy body);
r2l-report.txt (the sixteen symmetry variants, the OR table); the Cross report for the 289 cells,
the truth table and the label test.
One caveat on the Copy gate. The 108 and 144 steps appear in the bodies of 1a274e9d69ae90f8 and
1a274f1398d92e78, the email that withdrew the Copy result and the one that restored it, and
neither message carries an attachment. Copy is reproduced only from the tape package's
`verify.py`, which is why that package and not those two messages is the citation for it here.


# 9 Chaining: the parity invariant, and the chain that computes

<p align="center">
  <img src="../assets/chapters/ch09.jpg" alt="Chapter 9: Chaining: the parity invariant, and the chain that computes — Stratum Research Group" width="720" />
</p>

This chapter establishes why two gates can or cannot be stacked, and gives the chain that
computes. Two results carry it. A state the construction was trying to reach is not an ant
state at all, which closes a class of routing attempts by proof rather than by search. And the
gate that satisfies the resulting rule is already in the drawn library, so the chain exists and
its truth table was run with one continuous ant.

## The invariant

Write the heading as N=0, E=1, S=2, W=3. A left or right turn changes the heading by plus or
minus one mod 4, so the parity of the heading flips. A step changes x+y by exactly one, so the
parity of x+y flips. Both flip together, so

    (x + y) mod 2  ==  heading mod 2

holds at every state the ant occupies, whatever the cell states are. [proven]

The state the two-row corridor was being asked to reach is the ant at (19,27) heading west.
19+27 = 46, even, and west is 3, odd. The invariant is violated, so no ant that starts legal can
ever be in that state, on any lattice. The corridor was not one gadget short: the target was
never an ant state. [proven]

Two checks. Over 1,200 runs on 300 random lattices from 4 legal starts, 481,200 path states, zero
violations and zero arrivals at (19,27) west. [measured] And over 11,727 corridor configurations
not one odd arrival: 386 four-segment parameter sets arrive only on rows 20, 22, 24, 26, 28, 30
and 32; 641 single-cell edits over x 18 to 38, y 0 to 34 arrive only on rows 12, 26, 28 and 34;
10,700 one-, two- and three-cell additions in the free box x 20 to 24, y 23 to 31 arrive on none.
[measured] The closest the construction comes is a 70-step arrival at (19,26).

## The chaining rule

For a gate entered at (xe, ye) with its input pair's left cell at (x1, r), a chain under a
register written at (9,R) and (10,R) needs

    (xe - x1) + (ye - r)  is odd

[proven] from the invariant plus the register alignment. The five drawn or derived gates sort
into two classes and the sort is not a matter of placement.

| gate | offset | value | chains |
|---|---|---|---|
| drawn AND (left to right) | (-8, +5) | -3 | yes |
| drawn NOT (left to right) | (-9, +6) | -3 | yes |
| mirrored NOT (right to left) | (+10, +6) | 16 | no |
| mirrored OR (right to left) | (+17, +5) | 22 | no |
| rotated 180 NOT (right to left) | (+10, -6) | 4 | no |

The mechanism is readable in the runs. A gate reads its pair-left cell with a vertical heading
exactly when its entry sits on the opposite checkerboard colour from that cell. The drawn NOT
visits (9,0) heading north; the mirrored NOT visits (7,0) heading west. Mirroring the lattice
flips every cell's colour, so it flips the class, and no placement restores it. [measured]

## The chain that computes

The gate the rule asks for is already drawn. It is the drawn left-to-right NOT, placed under the
AND at origin (0,21) and entered from the west at (0,27) heading east. Its input pair, local
(9,0) and (10,0), lands exactly on the AND's register (9,21) and (10,21); its entry satisfies the
rule, 0+27+1 = 28 even, the same class as the AND's run. One continuous ant from (0,5) east, no
hand-placed ant and no phase gadget. [measured]

| in1 in2 | output | steps |
|---|---|---|
| 0 0 | 1 | 292 |
| 0 1 | 1 | 292 |
| 1 0 | 1 | 300 |
| 1 1 | 0 | 364 |

That is NAND. The step counts decompose exactly: the AND to its exit 124, 124, 132, 224, the
corridor 92, the NOT 76, 76, 76, 48. The corridor is 48 to-right cells and 92 steps, east out of
the AND, a descending staircase at x 28 to 29, a west run below the second gate at rows 35 to 36,
a climb at x -1 to -2, and a final east run into the entry. [measured]

So the cost of the left-wrap chain is a 48-cell, 92-step corridor wrapping the left side, against
zero corridor for a gate fed from the right; the redrawn right-to-left body at the end of this
chapter replaces it with a 44-step descent.

## The entry is not ours to choose

A sweep of every entry one cell off the drawn one, on both right-to-left gates, all input cases:
fourteen entries. A gate computes exactly when xe+ye-x1 is even, where (xe, ye) is its entry and
x1 the left column of its input pair. [measured] The entry's sector is a property of the
lattice's own run, not a choice, so re-entering can never produce the odd value a chain under
the AND needs.

The design change that would satisfy the rule was tried. Read the mirrored NOT's input at local
columns 6 and 7 instead of 7 and 8, which would put its entry at (20,27), legal, and cost one
column of register and no corridor. Run at (17,6) west, it gives constant zero: 76 steps for
input 0 and 76 for input 1, both reading 0 0. [measured] The reason is visible in the drawing:
row 0 of the mirrored NOT is a solid strip, so moving the read one column left leaves the third
cell of that strip in its drawn state and the ant enters a different configuration than the
gate's zero case. The read cannot be relabelled; the body has to be redrawn around it.

## The design space, and where parity sits in it

A full factorial of 2,025 configurations, 3 gate chiralities by pair shift (-1, 0, +1) by entry
offset 5 by 5 by placement offset 3 by 3, each run to the furthest stage it reaches. [measured]

| outcome | configurations |
|---|---|
| body collision | 900 |
| register misaligned | 975 |
| entry unreachable | 146 |
| gate does not compute at that entry | 2 |
| chain computes | 2 |

The sensitivity analysis says parity is neither the only predictor nor the first constraint.
Sobol first-order and total indices on stage depth: gate 0.547 and 0.766, placement row 0.135 and
0.400, placement column 0.030 and 0.152, the rest at or below 0.020. Spearman with stage depth:
gate -0.794, placement row +0.257, everything else under 0.03. Mutual information with stage
depth, where the entropy of the outcome is 1.321 bits: gate 0.690, placement row 0.183,
placement column 0.135. k-means at k = 4 gives 0.400 bits against stage, and the only cluster with
any success is drawn chirality with the placement row aligned. PCA: PC1 is 25.0 per cent and
carries the gate at +0.68 against the stage at -0.71; the other five components sit at
eigenvalue 1.000, the noise floor of a standardised space, so there is one effective dimension.

The entry-cell map is the sharpest of these: 1,188 configurations, two gates by 27 by 22 entry
cells at register-aligned placement. [measured] The drawn NOT has 16 entries where the gate
computes, all 16 with odd (xe-x1)+(ye-r), of which 3 are reachable and 2 chain-compute, at (0,27)
and (1,28). The mirrored NOT has 24 computing entries, 21 of them in the even class the corridor
cannot reach, 0 reachable, 0 chain-computing.

## What this chapter does not establish

Two right-to-left NOT constructions were tested after the left-wrap chain (`tests/langton-ant/open-problems/`).
First, mirroring the drawn 18 by 14 NOT in x and inverting every cell's colour inside its box
produces a body that computes NOT standalone (when its output pair starts in its inverted resting
state 11) at 18 entries, 9 of them with odd (xe - x1) + (ye - r), all 9 on the right side (for
example (16,6) north in 45 and 73 steps for inputs 0 and 1, offset 15). None of those 18 entries,
however, is reachable by a continuous ant from the AND's exit (28,5) east: all 9 odd-offset
entries enter vertically (north or south, even heading) while all 9 horizontal entries (east or
west, odd heading) have even (xe - x1) + (ye - r), so under the +(2,21) shift aligning (7,0),(8,0)
with (9,21),(10,21) every one of the 18 entries violates the global invariant (X + Y) mod 2 ==
heading mod 2. [proven] Second, redrawing the gate from scratch as a 29-column body
(`results/r2l_not_wide29_body.txt`, 36 to-right cells on 29 by 14, input (9,0),(10,0), output
(9,12),(10,12) at resting 00, entered at (28,6) heading west) satisfies both the odd offset rule
((28 - 9) + (6 - 0) = 25, odd) and global heading parity at (28,27) west (28 + 27 = 55, odd,
matching west = 3), directly on the AND's exit column x = 28. It computes NOT standalone in 385,
385, 73 and 173 steps across 00, 01, 10 and 11, and chains under the AND with a pure vertical
23-cell, 44-step descent in columns 28 and 29 (eliminating all horizontal wrap and cutting the
92-step corridor to 44 steps; total NAND steps 553, 553, 561 and 441). [measured] Whether a
shorter right-to-left body or a zero-step direct exit-to-entry splice exists remains open, and
this chapter does not claim that the two-row chain is the only chain: chapter 12 stacks it.



<figure><img src="figs/fig-16-nand-chain.png" alt="figs/fig-16-nand-chain.png">
<figcaption><strong>Figure 10.</strong> The chain chapter 9 describes, drawn from the run: the drawn AND at the origin, a 48-cell, 92-step corridor routed by search from its exit at (28,5) east, wrapping the left side and threading the empty cells around the second gate, into the drawn NOT's entry at (0,27) from the west, with the NOT's output read at (9,33) and (10,33) and one continuous ant from (0,5) east. The four rows are the run: 00 reads 1,1 at 292 steps, 01 reads 1,1 at 292, 10 reads 1,1 at 300, and 11 reads 0,0 at 364, which is chapter 9's table. A second circuit is cheaper in the corridor and dearer overall: the drawn AND, a 23-cell 44-step descent at zero columns of horizontal wrap, and the redrawn 29-column right-to-left NOT, which computes at 553, 553, 561 and 441 (chapter 9's own paragraph, and the open-problems verifier's item 3). The figure draws the paper's route because that is the route chapter 9's table states; the second is a comparison and not a replacement. [measured] <span class="src">Source: chapters 8 and 9; `chain_verify.py` in the tree's `antmachine.zip`, whose `place`, `bfs_corridor` and `run_circuit` this figure's script calls.</span></figcaption></figure>

## Reproduction

Message ids: 1a275aac6eda6398 (the accumulator package, whose `chain_verify.py` is the only place
the chain is reproduced), 1a27527d48f4da59 (the invariant, the placement impossibility, the
corridor re-explanations), 1a27528ed06d0756 (the fourteen-entry sweep and the re-cut attempt),
1a2756c1dce341dc (the analysis behind the chain, the design space and the entry-cell map).
Archives: `antmachine.zip` in 1a275aac6eda6398, which carries `chain_verify.py`, `antlib.py`,
`machine.py`, `design.py`, `obstruction.py` and their logs; the attachments of 1a275aac6eda6398
also carry `machine_stats.txt`, `pca_output.txt`, `tables_sobol_morris.txt` and
`tables_mi_kmeans.txt` loose.
Commands: `python3 chain_verify.py` inside `antmachine.zip` reproduces 292/292/300/364 and the
step decomposition; `python3 design.py` and `python3 obstruction.py` regenerate the design-space
tables and the ceiling counts.
Where the numbers appear: `chain.log` in that package (the four NAND totals and the decomposition),
`machine_stats.txt` (the accumulator table), `design.log` (the 2,025-configuration design space),
`obstruction.log` (the ceiling), and note 01 sections 1.13 and 1.14 of the project notes.
Two notes on this block. The three analysis scripts and `chainlib.py` that earlier drafts of this
chapter named do not exist in any package; `chain_verify.py` in `antmachine.zip` is what runs.
And the script prints arrival counts, 123/123/131/223 and 75/75/75/47, under a header that says
steps to exit; the published 292 is the departure convention, 124 + 92 + 76.


# 10 The column tape

<p align="center">
  <img src="../assets/chapters/ch10.jpg" alt="Chapter 10: The column tape — Stratum Research Group" width="720" />
</p>

This chapter establishes the first machine that moves a value: four Copy gates stacked into a
column, five registers, one continuous ant. It also establishes what the machine costs, which is
the lattice itself. After one pass there is no wire left to walk back on.

## The machine

Five registers, four gates, three hops. A bit written into register one arrives at register five
in 834 steps if it is a 0 and 978 if it is a 1. [measured] That is 278 and 326 steps per hop. A
gate costs 108 steps for a 0 and 144 for a 1; a corridor costs about two steps per cell, 91, 182
and 130 for the three links.

The lattice is 513 drawn cells: 304 gate body, 199 corridor, 10 register, in a bounding box 55 by
95 positions. It is a column and not a row because Copy writes its copy 21 rows below the
register it reads, so each position stacks under the last. The paper's own Figure 9 runs its rows
sideways, but it carries each output down through Cross gates and vertical paths, and no Cross
gate had been extracted when this was built (chapter 11 extracts it and shows the sideways route
still does not exist in this library).

## The read is destructive, and not cleanly

After a pass, a position that held a 1 is left as (0,0) and a position that held a 0 is left as
(1,0). [measured] A mixed pair reads its left cell, so a 0 position reads back as a 1 on a later
pass. The tape moves the bit; it does not leave the tape clean behind it. That is the flip
theorem of chapter 14 seen from the tape's side, and it is why a second pass is not a re-read.

## The return pass, and why it cannot be made to work

One pass consumes the lattice. Of the 513 cells, 389 are left flipped after a 0, which is 75.8
per cent, and 411 after a 1, which is 80.1 per cent, including every corridor cell, 199 of 199,
and 184 of the 304 gate body cells. [measured]

So there is no wire left to walk back on and no intact gate to walk through. The cost of avoiding
that is re-initialising the full 513 cells, and a second lane for the return does not help,
because the gate bodies are consumed too. This is the same one-shot behaviour as the rest of the
construction: the ant's single trajectory is the computation. [measured]

## Four positions, not five

Five gates need four corridors. The search finds three and no route for the fourth inside the
region that avoids the gates and the corridors already placed, so four positions is what the
machine delivers. [bound] The bound is the search region and the placement rule, not a proof that
no fifth corridor exists anywhere.

## Provenance of the rebuild

The scripts for this run were rebuilt from the record, because the working directory was empty
when the run started. The gate numbers are the check that the rebuild is faithful: AND
124/124/132/224, NOT 76/48 and Copy 108/144 all reproduce the figures in chapter 8. [measured]
That is a weaker provenance than a continuous repository and it is stated here rather than buried:
the numbers are right, and the code that produced them was reconstructed from the emails that
quoted the earlier runs.

## What this chapter does not establish

It does not establish a tape that can be read twice. Chapter 20 shows the only structure in this
work that restores what it read, and it is not built from gates. It also does not establish the
cost of a longer tape: the measurement sweep runs from two to six positions and only four deliver
cleanly.

## Reproduction

Message ids: 1a2757b1675bf6b3 (the tape package), with the chain it rests on in 1a2756c1dce341dc.
Archive: the attachments of 1a2757b1675bf6b3, which carry lab.py, copygate.py, tape.py, measure.py,
verify.py, returns.py, dump.py, diag5.py, tests.py, run_all.sh, report.txt, analysis.txt,
layout.txt, lattice.json and the run logs.
Commands: `sh run_all.sh` regenerates every number, every log and the layout; no randomness is used
anywhere, so there are no seeds. `python3 tape.py` runs the machine for a given K, with K = 4 the log tape_K4.log and K = 5 the
failed five-position case, and `python3 returns.py` runs the return pass.
Where the numbers appear: report.txt (513 cells and their split, 834 and 978 steps, 278 and 326
per hop), analysis.txt (the measurement sweep from two to six positions), layout.txt (the ASCII
layout) and lattice.json (the drawn cells).




<!-- plate cover-13-impossible-crossing-textless-white-243a7f33.png -->
<div class="plate"><img src="plates/cover-13-impossible-crossing-textless-white-243a7f33.png" alt=""></div>
<!-- /plate -->

# 11 The Cross gate, and the sideways tape that does not exist in this library

<p align="center">
  <img src="../assets/chapters/ch11.jpg" alt="Chapter 11: The Cross gate, and the sideways tape that does not exist in this library — Stratum Research Group" width="720" />
</p>

This chapter establishes the last gate the paper draws, and closes the route it was extracted to
open. The Cross gate works and crosses cleanly. A sideways tape built from it does not exist in this library, and
the reason is geometry rather than implementation.

## The gate

Read from the vector content of page 8: 289 to-right cells on a 50 by 37 lattice, pitch 3.5973 by
3.5921 points fitted from the drawn grid lines. [measured]

| in1 in2 | out1 out2 | steps |
|---|---|---|
| 0 0 | 0 0 | 252 |
| 0 1 | 0 1 | 900 |
| 1 0 | 1 0 | 1,324 |
| 1 1 | 1 1 | 1,860 |

out1 equals in1 and out2 equals in2, and the wires swap sides: input 1 at columns 8 and 9 arrives
at output 1 at columns 36 and 37, input 2 at 36 and 37 arrives at output 2 back at 8 and 9.

There is no interference. Each output is delivered whichever way the other input is set, and with
both set the ant visits all four output cells in one 1,860-step trajectory. The two crossings share
112 steps of route, where the separate costs would sum to 1,972. [measured]

The ten lettered boxes on the drawing are labels, not hidden gate cells. Stamping the Figure 5
sub-gate patterns into them breaks the gate, with 3 of the 4 input pairs reaching the exit and the
outputs wrong, while the drawn cells alone pass all four. [measured]

## The sideways tape, and the three layouts that fail

Three layouts were built and measured. None carries a bit sideways. [measured]

Three Copy gates side by side on one row: 264 cells, the ant walks all three in 396 and 432 steps,
and gates two and three read their own empty registers because nothing writes them.

Copy into Cross into Copy: 549 cells, the gates and the Cross overlap in three cells, and the bit
never arrives, at 4,646 and 12,323 steps, with the second gate never written.

The reason is geometry. A Copy gate writes its copy 21 rows below its input and one column to the
right, so the only chain that exists is the column tape of chapter 10. The Cross is worse for
chaining, not better: its output port sits on row 31 of a 37-row body, so a gate placed on the port
collides with the Cross, and a gate placed clear of it is not on the port.

## What the Cross costs to use

The Cross is single use on the same terms as the Copy. After inputs 00, 82 of its 289 cells are
left flipped, which is 28.4 per cent; after 11, 194, which is 67.1 per cent. A second pass does not
reach the exit and delivers neither output. [measured]

## The analysis

Sixty-six layout variants, with consumption as the outcome. [measured] Consumption is set by
corridor length rather than by gate count: spacing has a first-order Sobol index of 0.935 with a
total effect of 0.050, gate count a total effect of 0.942 with a first order of 0.043, corridor row
a total effect of 0.993 with a first order of 0.007. Mutual information with the outcome puts
spacing at 1.482 bits of 2.581. k-means separates layout families and not the outcome, 0.068 bits.
PC3, at 12.7 per cent, is the only component carrying the outcome, loading -0.62 against spacing
at -0.59.

Read as a design instruction: the thing to shorten is the corridor, and the thing that cannot be
shortened is the port.

## What this closes, and what it leaves

The Cross was the named missing organ and it is now in hand. It does not unblock a sideways tape.
That needs a gate that writes its copy to the side, on the same row, with its output port on its
boundary, and no gate in the drawn library or in a five-million-walk search does that. [bound]
Two bounded negatives establish where it stands (`tests/langton-ant/open-problems/`). First, on
the drawn Copy, sweeping a two-cell horizontal output register across all 12 positions on row 0
from x = 10 to the right edge writes 0 positions on all four input pairs, because the read is a
one-way descent: the ant never revisits row 0 after step 26. [measured] Second, an exhaustive DFS
enumeration of 5,000,000 self-avoiding walks up to length 60 in a 24 by 48 box from entry (0,5)
east with input pair (8,0),(9,0) (chaining offset -3, odd) and output pair constrained to row 0
(`search_sideways_copy.c`) finds 0 bodies that exit the right boundary heading east in box mode,
0 that copy the left bit across all four pairs, and 0 on the open plane whose body stays clear of
the shifted next stage (`max_body_x < x_out - 8`). [bound] A sideways Copy beyond walk length 60
or outside that box is not excluded by proof; what was measured here says what such a gate has to
satisfy: entry on the opposite checkerboard colour from its pair-left cell, output port on the
boundary clear of the body's horizontal span, and a trajectory that climbs back to the input row
before exiting east. [open]

## Reproduction

Message ids: 1a2758770029b7d7 (the Cross gate, the three layouts, the consumption counts and the
66-variant analysis), with the Copy geometry it depends on in 1a2757b1675bf6b3.
Archive: cross_package.zip, attached to 1a2758770029b7d7, with every script, every log, the
extracted cells and labels, the layout map and the stage-one tape scripts; loose, report.txt,
pca_output.txt, tables_sobol_morris.txt and tables_mi_kmeans.txt.
Commands: section 7 of report.txt gives the exact command for each run; `sh run_all.sh` in the zip
regenerates the package. The only randomness is the analysis, seed 20261214.

The package does not run as shipped, and the repair is two lines. `cross.py` and `verify_cross.py`
hardcode the author's paths, `sys.path.insert(0, '/downloads/work/tape')` and the loads of
`/downloads/work/cross/fig7.json` and `gadgets.json`. Both directories are in the zip, so pointing
those paths at the package's own `tape/` and `cross/` directories is the whole fix, and nothing else
needs changing. With that repair `verify_cross.py` reproduces the truth table exactly: 252, 900,
1,324 and 1,860 steps for the four input pairs, both identity checks true, every case exits, and the
interference check reports the 1,972 the report predicts against the 1,860 measured. [measured]
Where the numbers appear: report.txt sections 2 to 6 (the truth table, the layouts, the
consumption, the analysis).


# 12 The accumulator

<p align="center">
  <img src="../assets/chapters/ch12.jpg" alt="Chapter 12: The accumulator — Stratum Research Group" width="720" />
</p>

This chapter establishes a machine that computes. A k-stage accumulator was built from the drawn
gates, stacked, routed and run with one continuous ant, and its whole truth table was executed on
the lattice rather than at gate level.

## The architecture

Each stage is the AND gate with a fresh input on its second register, followed by the NOT, stacked
so the running value flows down the chain. The machine computes

    v_i = NAND(v_(i-1), a_(i+1))

so the value that comes out of the last stage is a read-once NAND fold over the inputs. One
continuous ant enters the top gate and walks the whole machine in a single pass. [measured]

| k | inputs | gates | corridors | corridor cells | lattice cells | steps | rows correct |
|---|---|---|---|---|---|---|---|
| 2 | 3 | 4 | 3 | 261 | 583 | 942 | 8 of 8 |
| 3 | 4 | 6 | 5 | 620 | 1,103 | 1,876 | 16 of 16 |
| 4 | 5 | 8 | 7 | 1,127 | 1,771 | 3,106 | 32 of 32 |
| 5 | 6 | 10 | 9 | 1,782 | 2,587 | 4,632 | 64 of 64 |
| 6 | 7 | 12 | 11 | 2,585 | 3,551 | 6,454 | 128 of 128 |

That is 248 truth-table rows, every one a run of the real ant on the real lattice. [measured]
Nothing here is simulated at gate level: a row is correct when the ant's own exit state matches
the function.

The two-gate NAND chain of chapter 9 was rebuilt independently from the emailed gate files and
reproduces 292, 292, 300 and 364 exactly, which is the check that the rebuild is faithful.
[measured] That check matters because the machine is built from the chain, so an error in the
chain would be invisible in the accumulator's own totals.

## What the wiring costs

The design space was run as a full factorial over four wiring parameters, 60 configurations, each
built and run. [measured] Horizontal room for the corridors carries almost all of the outcome:
Sobol first-order index 0.974 on ant steps, corridor depth 0.021, reservations and vertical room
0.000. Morris on the same grid: room has a mean elementary effect of +8.0, a mean absolute effect
of 8.0 and a standard deviation of 13.9, and everything else is zero. Mutual information with the
outcome is 0.26 bits for room and 0.52 bits for corridor depth. k-means at k = 4 separates on room
and depth, with 0.816 bits against the step count.

PCA is reported in its own file, and on a balanced factorial the factors are orthogonal, so the
components are the factors and the useful output is the outcome loading per factor rather than a
reduction. The chapter says that rather than dressing the PCA up as a discovery.

## What this chapter does not establish

It does not establish an adder, and chapter 14 proves one cannot be built from these gates. It
does not extend the accumulator beyond six stages: the six-stage machine is 3,551 cells and the
cost grows faster than the stage count, which is why the programmable fold of chapter 13 is the
form that was pushed to eight stages.

## Reproduction

Message ids: 1a275aac6eda6398 (the accumulator and the adder obstruction), with the chain rebuild
check in the same message.
Archive: the attachments of 1a275aac6eda6398, which carry antlib.py, machine.py, obstruction.py,
design.py, run_all.sh, report.txt, machine_stats.txt, pca_output.txt,
tables_sobol_morris.txt and tables_mi_kmeans.txt, plus antmachine.zip.
Commands: `sh run_all.sh` regenerates every number and log in the package.
Where the numbers appear: report.txt section 2.2 (the k = 2 to 6 table), section 2.3 (per-stage
cost at k = 6), section 4 (the design space and the analytic toolkit).


# 13 The programmable fold

<p align="center">
  <img src="../assets/chapters/ch13.jpg" alt="Chapter 13: The programmable fold — Stratum Research Group" width="720" />
</p>

This chapter establishes that the fold's function can be chosen when it is built, rather than fixed to a single wiring (the title's "programmable" means choosing the function at build time, not loading instructions onto a tape). Each stage's NOT is
present or absent, so a stage computes NAND of the running value with its fresh input, or AND. A
program of length k therefore gives one of 2^k read-once formulas over k+1 inputs in a fixed input
order, and six programs were built, routed and run.

## The programs

| program | gates | lattice cells | steps | rows correct |
|---|---|---|---|---|
| AAAA | 4 | 777 | 1,078 | 32 of 32 |
| NNNN | 8 | 1,771 | 3,106 | 32 of 32 |
| ANAN | 6 | 1,231 | 2,002 | 32 of 32 |
| NANA | 6 | 1,205 | 1,958 | 32 of 32 |
| AANN | 6 | 1,249 | 2,038 | 32 of 32 |
| NNAN | 7 | 1,469 | 2,490 | 32 of 32 |

[measured] AAAA is the AND of all five inputs; NNNN is the NAND fold, which is the accumulator of
chapter 12 at the same arity.

The pitch differs by program, 33 rows for a NAND stage and 21 for an AND stage, so each program is
its own lattice rather than a re-routing of one. That is the price of programmability here: the
program decides the geometry, so a program change means a rebuild, not a reload.

## Seven and eight stages

The fold was pushed past the accumulator's six. At seven stages 256 of 256 rows are correct in
8,572 steps; at eight stages 512 of 512 in 10,986 steps. [measured] Routing holds to ten stages.
Across all the sizes run, 1,016 truth-table rows were executed, every one a run of the real ant.

## What programming costs, and saves

Dropping a NOT saves 2 gates, about 500 lattice cells and about 1,100 steps at four stages.
[measured] That is the same accounting that makes the fold cheaper than the fixed accumulator at
equal arity, and it is why the fold is the form that was extended.

## What this chapter does not establish

It does not establish a general-purpose machine. The set of reachable functions is fixed by the
input order and by the read-once structure, and chapter 14 states it exactly: at most 2^(n-1)
functions of n inputs, which is 8 of 65,536 at four inputs. The program selects among those; it
cannot leave them.

## Reproduction

Message ids: 1a275ab4c929f306 (fan-out impossible, the fold programmable, six programs) and
1a275ad18fb60546 (the theorem, and the seven- and eight-stage runs).
Archive: the attachments of both messages, which carry fanout.py, program.py and fanout2.py with
their logs, report.txt, and antmachine.zip, the complete package at each run.
Commands: `python3 program.py` builds and runs a program given as a string of A and N;
`sh run_all.sh` in the zip regenerates the package.
Where the numbers appear: program.txt and program.log for the six programs; report.txt in
1a275ad18fb60546 for the seven- and eight-stage counts, the 8,572 and 10,986 steps, and the 1,016
rows in total.


# 14 The ceiling

<p align="center">
  <img src="../assets/chapters/ch14.jpg" alt="Chapter 14: The ceiling — Stratum Research Group" width="720" />
</p>

This chapter states what a direct read costs, and gives the four closures that bound a lattice of
these gates. Three of the four are measured counts over every case in their class. The fourth is a
bounded search, and it is labelled as a bound throughout.

It also states where the bound stops, because an earlier version of this chapter did not and drew a
conclusion the book contradicts. Burks's Chapter 5 speculation (pp.281-283, completing von Neumann's manuscript) faces the opposite problem, that tape characters arrive freely timed while the arm needs rigidly timed pulses, and his answer is a static-to-dynamic conversion: read a character once, hold it in a periodic pulser (`PP(1)`), and emit it rigidly as often as needed. Burks gives two designs for it, including Figure 53's four-channel graded-delay merge. Note that the book's coded channel (Figs. 27-30) is a shared one-cell bus with a decoder per codeword, whereas our lane merge is a graded-delay merge of separate lanes with no shared bus and no decoder contention. Nothing in
the machine is read twice.

So the four closures below are closures of a direct read. They bound what a lattice of these gates can
do when the only way to use a value twice is to read it twice, and they do not bound the machine,
because the machine has an organ for exactly that. What survives as a real cost is different and is
stated at the end of the chapter: travel. [measured for the closures; the pulser is the book's, cited]

## The theorem

A value in a register pair is destroyed where it is read. The ant flips every cell it visits, so
reading a pair is a write to it. No arrangement of gates avoids that. [proven]

The scope is stated with the theorem because it is easy to over-read. This is a theorem about
single-ant lattices. A second ant carrying a value does not have to read it in place, so multi-ant
work is not covered, and nothing here is a claim about all ant machines. Chapter 15 takes the
multi-ant case and finds that it does not break the closures either, but for a different reason.

## Closure 1: one consumer per register

Four placements read a given pair, and every pair of them shares cells, the smallest overlap being
18 cells. So a Copy that duplicates a value takes the one slot in which the original could be
read. [measured]

The check is direct. Chain a second Copy under the first, its input pair being exactly the first
one's output pair. The second Copy copies correctly in both cases, and afterwards the first
Copy's output register holds no bit at all: it reads (1,0) for an input of 0 and (0,0) for an
input of 1. [measured] The pair is not even self-consistent. The other natural placement, a second
Copy at (0,21), fails differently: its left input cell is its own body cell, fixed to-right, so it
reads a constant 1 and copies correctly only when the value is 1, and no corridor exists for that
placement because the two bodies are adjacent.

So a chain of Copies is a delay line, not a fan-out. The value is in one place at a time and it
moves.

## Closure 2: no lattice hosts both producers of one gate's two inputs

A gate's two input registers are 8 columns apart and the narrowest body is 18 columns wide. All
nine producer combinations for the consumer AND were placed and compared, and the smallest number
of cells two producers disagree about is 35. [measured]

So every gate's second input must be a fresh primary. That is what makes a lattice of these gates
read-once: a value cannot arrive at a gate twice.

## Closure 3: no gate writes two registers from one input

AND, NOT and Copy each write one output from one input. Cross writes two, but from two different
inputs whose registers are 28 columns apart, so one pair cannot feed both. [measured]

The drawn Copy writes its output at steps 92 and 93 of 144 and leaves at 144, so 51 steps are
unused: the walk is short of a second write region, not of room. That is what a fan-out gate would
have to supply, and it gives a search a target: one input pair, two output pairs at least 22
columns or 22 rows apart so two consumers do not collide, both written on the same walk. The
natural target is a Copy writing a second copy at input plus (1,42) or input plus (23,21).

Both targets were searched and neither exists in the drawn library. At input plus (1,42) the ant path
and the value path are present separately, 42 cells and 21; at input plus (23,21) the value path is
present and the ant path is not; and of 35 placements with the two outputs at least 22 apart, none
admits both. The bound reaches past placements. Enumerating 5,000,000 self-avoiding walks from entry
(0,5) heading east with the input pair at (8,0) and (9,0) in a 24 by 48 box, none writes two output
pairs 22 or more apart on a walk that leaves through the right edge heading east at the same row for
both inputs, which is the exit the next stage needs. The search had to be corrected to give that
answer, and the correction is part of the result. Its first version took a crossing of any of the four
walls as an exit, and on that criterion 8,050 of the 5,000,000 do write two pairs; it also required the
gate to reproduce the two mixed 2-cell states, (0,1) and (1,0), which no Copy can satisfy, because a
Copy writes (v, v) and never (v, 1-v). With the exit fixed to the right edge and the copy test fixed to
the left bit, the count is zero. That search is `repro/copytable/item04_search_farside_copytable.c` in
the same test directory, and `results/item04_farside.txt` beside it is its run at 5,000,000 walks: zero
on the two pure inputs and zero on both mixed ones. A Copy that writes two registers is therefore not a
matter of placing the drawn body differently; it needs a body the library does not contain. [bound]

## Closure 4: the collar, and its bound

A library invariant: for every register pair of every gate, the two cells directly above the pair
and the two directly below must be free of body. Every drawn gate fails it, each by exactly two
body cells, and removing them destroys the gate. [measured] AND no longer completes on input pair
1,1, running 40,000 steps without reaching the exit; NOT still completes but flips its output for
input 0 and doubles its steps; Copy still completes but goes from 144 steps to 1,384 and changes
an output.

So the collar cannot be patched into the drawn gates, and a collared gate has to be drawn with it.
A search for a collared AND drawn from scratch enumerated bodies as self-avoiding walks from the
entry in a 9 by 9 box up to length 18, and ran every survivor on the real ant for all four input
pairs: 3,215 walks, 432 collar-compliant, 68 that reach both input registers, none that computes
conjunction on all four pairs. [bound]

The bound is exactly this: walk-defined bodies, this interface, this box, length 18. It is not a
proof that no collared AND exists, and it is not quoted as one. A design that needs fan-out should
re-run the search at the size it needs.

## The function class

Reachable: every read-once AND/NAND fold in the fixed input order, at most 2^(n-1) functions of n
inputs, which for four inputs is at most 8 of 65,536. [proven] Not reachable: XOR, OR, parity,
majority, addition, comparison.

The adder is the case that makes the library's limit concrete. It needs each input twice, so no half
adder, no full adder and no two-bit adder can be built from these gates, and the Copy gate and the
Cross gate do not rescue it. A pulser would, which is why this is a limit of the library and not of
the machine (see the section above). [proven] The count behind that is closure 1 and closure 2: a register
can be read by exactly one gate, and a gate's second input must be a fresh primary.

## The book's answer: the pulser

The static-to-dynamic converter is Figure 53, and it is an organ of four channels built from Stop,
Start, a decoder, a PP and a Delay block (chapter 23). It is drawn as a schematic of blocks, not as
cells, so it is ours to design and is not built here; what matters for this chapter is what it is for.
A character is read once and held in a periodic pulser, and the pulser emits it as often as the arm
needs. What a latched PP(1) does when it is built and run is stated in chapter 23: it holds a level
from a frozen confluent rather than emitting a train, so the holding is the book's design intent and
the measurement of the block is ours. That is why the algorithm needs no arithmetic on the tape, and it is why a count in the book's
unary tape is a distance the reader travels rather than a number it computes (chapter 18 gives the
tape's format, and the unary point is why it holds).

Two consequences, and both are corrections to what this chapter used to say. First, the read-once
ceiling is not an obstacle to the construction unit: the unit never asks for a second read. Second,
the adder result below is a statement about this gate library without a pulser, not about von
Neumann's machine, because a pulser would supply the second copy that the adder needs. The result
stands as measured; the sentence that made it a verdict on the machine does not. [measured for the
library; the pulser's role is the book's, pp.281-283]

## What a visit does cost: travel

What the visit does cost is the reading loop. CU moves the loop from alpha out to the X's and back on
every retreat, so a read's cost is linear in the tape index of the character being read, and the tape
is walked rather than addressed. That is the real ceiling in this part, and it is a cost rather than
an impossibility: it makes read time grow with position on the tape, which is what a machine without
an address bus should be expected to pay. [measured for the geometry; the linearity is the book's
account of the loop, pp.283-285]

## What this chapter does not establish

It does not claim the closures hold for other gate libraries, other lattices, or multi-ant designs,
and it does not claim they bound a machine that can hold a value in a pulser. It does not claim a collared AND does not exist; that is a bound at a stated search size.
And it does not claim the four closures are independent: closure 3 is the constructive face of
closure 1, and a fan-out gate would satisfy both or neither.

## Reproduction

Message ids: 1a275aac6eda6398 (closures 1 and 2, and the adder), 1a2766b86ef57224 (the pulser and
what it means for the read-once question, with `obstacles.txt` and `cu_report.txt`), 1a275ab4c929f306 (fan-out
impossible, and the specification a fan-out gate would need), 1a275ad18fb60546 (the theorem and
its scope), 1a275bcd237a5135 (closure 4 and the bounded search).
Archive: the attachments of those four messages; obstruction.py and fanout.py carry the counts,
fanout2.py the theorem's two placements, collared_and.py the search with its log, and
antmachine.zip the complete package.
Commands: `python3 obstruction.py` reproduces the 18-cell overlap and the 35-cell disagreement;
`python3 fanout.py` reproduces the four-closure table; `python3 fanout2.py` the two Copy
placements; `python3 collared_and.py` the 3,215 walks, run with `sh run_all.sh` for the log.
Closure 3's walk search is `search_two_write_copy.c` in
`tests/vn29-constructor/12-e0-theorem-periods-copy-pairbank/repro/`: `cc -O3 -o search_two_write_copy
search_two_write_copy.c && ./search_two_write_copy 60 5000000`, with its output in
`out/item3_body_search.txt`.
Where the numbers appear: report.txt section 3 (the adder), the fan-out addendum's own tables, the
theorem report's evidence section, and addendum3.txt for the collar search and its bound.


# 15 Many ants

<p align="center">
  <img src="../assets/chapters/ch15.jpg" alt="Chapter 15: Many ants — Stratum Research Group" width="720" />
</p>

This chapter establishes what a second ant can and cannot do on the same lattice. It does not
break the closures of chapter 14, and the reason it does not is worth the chapter: the same flip
that makes a direct read destructive is what limits what a second ant can carry away. Nor does a
second ant get the pulser's way out, since a pulser is an organ this lattice does not build at cell
level.

## Disjoint machines are exactly independent

Two machines on one lattice, five interleavings of the two ants, all eight truth-table rows
identical to the single-ant runs, with a speed-up of 2.00 times on identical machines. [measured]
No interference is measurable when the regions are disjoint.

Interference appears only where cells are shared. Twelve of twelve probes turned as the state the
first ant left behind predicted: the second ant reads the first ant's write, and that is the whole
of the interaction. [measured]

## The rendezvous is schedule-dependent

A rendezvous is correct only when the reader is the writer's immediate successor: 11 of 22 visit
sequences. Every intervening visit silently complements the value. [measured] The value survives
one visit and inverts on each extra one, so a rendezvous protocol cannot be written without
controlling visit order.

## The carry ant as a reader, and as a carrier

As a reader it works. It reaches a register from outside the finished machine and reads it on all
eight rows, deterministically the complement, because the gate consumed it first. The cost is 494
cells and about 500 steps, against 124 steps to exit for the gate. [measured]

As a carrier it does not work. At every register tested, one of the two bits turns the carry ant
into a gate body: at the first AND's output both bits do, at the machine's output one does. So the
read-once bound is not broken; it becomes value-asymmetric. [measured]

The census is over every register of the k = 2 machine at every arrival heading, 40 pairs:
carryable for both bits 0, for one bit 28, dead ends 12. The drawn gates embed the register pair
at the body edge, so no register in this library carries both bits.

The condition is checkable without running anything. A register cell can be read and carried away
if and only if an ant-legal route reaches it and the cell the ant steps into after its turn is
free, where the turn is fixed by the bit and the arrival heading. Since the step is perpendicular
to the heading, both cells perpendicular to the arrival heading must be free of gate bodies and
live registers. One free means one bit escapes and the other traps the ant; none means a dead end.

## What the carry ant is for

It is cheaper than the only working alternative, a second pass over the machine: 1.9 to 1 at two
stages and 6.2 to 1 at four, because the second pass pays for the whole stack again, 942 steps at
k = 2 and 3,106 at k = 4, while the carry ant pays for one route. [measured] The scope is one ant
per carried value, one bit per register at most, and the complement when the gate read first, so
the receiver needs an inversion.

## Two ants per register

The pair read identifies the register's value in every configuration that can be built, 18 of 18,
but by counting carriers rather than by what they carry. For the value that escapes, both ants
leave: the first carrying the register's own value, the second its complement. For the other value
nothing leaves. [measured]

The form that would give a carrier for both values cannot be built with two ants: it needs both
ants on the same approach cell, and the first ant's visit flips that cell, so the second is turned
away there. 0 of 36 configurations give exactly one escape, and over the whole four-cell geometry
the exactly-one form is reachable in 0 of 512 cases. [measured]

Two supporting counts. 26 of 68 register-and-heading pairs are arrival headings at all; the other
42 have the cell the ant must come from inside a gate body. And a corridor is a parity device: a
second ant sent down the same route arrived 0 of 14 times, so two carriers need two disjoint
corridors, and 4 of the 7 k = 2 registers can host a pair.

## Dual rail does not rescue it

No register pair is a dual-rail pair: 0 of 10 hold a complementary pair on every row. What the
pair read delivers is exactly a dual-rail pair for the escaping value, 18 of 18. But the
register's value is set upstream by the machine, not by the consumer, so a dual-rail circuit works
on the rows where the register holds the escapable value and delivers nothing on the others. Dual
rail moves the defect from polarity to availability and leaves it there. [measured]

## The pair bank, and the stray ant

The bank of carriers fails twice over. Once its corridors are made mutually disjoint it holds only
2 of 7 registers, and neither pair read correctly. A carrier that has read its register keeps
walking and flips other carriers' route cells: 153 of 171 and 162 of 295 cells of each pair's own
corridors were flipped by the other pair's ants. Running each pair alone inside the bank also
failed, and that second cause is the corridor length rather than the bank: the shorter corridor's
second ant arrives 23 ticks late and finds its register flipped again, which the paragraph below
measures. [measured]

The second cause sets a requirement, and no run yet meets it. The two corridors at (10,66) are 159
and 136 cells, so the second ant arrives 23 ticks after the first ant's read; ant 1 comes back to the
register within 1,200 steps in 32 of 36 runs, earliest at step 5, and flips it again. A pair read
therefore needs two disjoint corridors equal in length to within a few ticks, with the first
carrier's trail clear of the second's route. Nothing in the drawn library gives that, and the
equal-length routes would have to be found by re-routing against the bank's own reservations. The
claim that equalising the corridors fixes the bank has not been run and is not made here. [open]

The bank failure itself was two things, both measured. The installed routes were sound: with all
four corridors in place and no ant run, 0 of 466 corridor cells were in the wrong state, and every
ant arrives when run on its own. One flipped route cell is enough to lose the second ant, and at
the other register no route cell was disturbed and the second ant still read the wrong value,
because its corridor is 23 cells shorter, so it arrives 23 ticks after the first ant's read and by
then the first ant has come back and flipped the register again.

The deflected second ant is not deleted. In all 14 used-corridor trials it turns away at its first
step, then re-enters the machine, touching gate-body and register cells and flipping both, and all
14 show a sustained 104-step highway signature in the final 416 steps of a 50,000-step run, with
nonzero drift. [measured] By the cutoff the ants were still changing the machine. That is evidence
of a sustained highway, not a proof of eventual fate. A second ant on the same lattice is a write
hazard to the machine, not harmless drift.

## Reproduction

Message ids: 1a275ba6c85021bd (the multi-ant lattice: independence, interference, rendezvous, the
carry ant and the rule set), 1a275bb99e2c763e (the carry condition and the role junction body),
1a275bc2494a7157 (the collar as a library invariant, shared with chapter 14), 1a275d0aeb676771
(two ants per register), 1a275d3afaf5a8d2 (the approach cell, dual rail and the pair bank),
1a275d918755d0e2 (the deflected second ant).
Archives: multiant.zip with multiant.py, rules.py, rules3.py, interfere.py, rendezvous.py,
carry.py, carry_geo.py, design_rules.py and their logs; the pair-read package with pairread.py,
pairroute.py, pairlib.py, toolkit.py and the JSON rows; the approach package with approach.py and
dualbank.py.
Commands: `sh run_all.sh` in each package regenerates every log and table; the pair-read package
runs `python3 pairread.py` and `python3 pairroute.py`.
Where the numbers appear: `repro/multiant_pkg/report.txt`, the loose attachment of 1a275ba6c85021bd,
sections 3 to 9; the pair-read report for the 18 of 18, 0 of 36, 0 of 512 and 26 of 68; report2.txt for
dual rail and the bank; `repro/stray_ant/second_ant_wander_report.txt` for the 14 trials and the table
of endpoints; `repro/carry_census/addendum.txt` section 2 for the 40-pair census.




<!-- plate cover-11-the-grid-as-a-room-textless-white-09bc212f.png -->
<div class="plate"><img src="plates/cover-11-the-grid-as-a-room-textless-white-09bc212f.png" alt=""></div>
<!-- /plate -->

# 16 The machine lifted: three dimensions

<p align="center">
  <img src="../assets/chapters/ch16.jpg" alt="Chapter 16: The machine lifted: three dimensions — Stratum Research Group" width="720" />
</p>

This chapter establishes what happens to the machine when the lattice gains a dimension. The short
answer is that the drawn gates cannot be lifted, that a different rule can carry a two-layer NAND,
and that the closures of chapter 14 come with them unchanged.

## The obstruction, exhaustive over every three-dimensional rule

All 576 three-dimensional rules were run on the drawn AND and NOT bodies. Exactly one rule
reproduces the drawn AND gate 4 of 4, and it is the exact lift of Langton's rule: rank 2, and it
never leaves its plane. [measured] Of the 96 rules that are both rank 3 and carry the parity
invariant of chapter 5, none completes a single row of the drawn gate; the walk leaves the plane
at a median of step 2. No rule both runs a drawn gate and climbs a layer.

So the gate set and the spare layer are mutually exclusive, and that is measured over the whole
rule space rather than argued from one example.

## The mechanism that does work

The reusable part is a clock. Colour 0 rolls the ant's frame 90 degrees about its own heading and
steps straight; colour 1 turns the ant to heading-cross-up. What a turn cell does then depends on
the roll phase the ant is in: phase 0 turns it to -y, phase 1 climbs, phase 2 turns it to +y, phase
3 descends. The wire is a clock with period 4, and the phase is the design variable. Every gadget
is a placement against that clock. [measured]

With that mechanism a machine was built: two bits read on two layers, one continuous ant, NAND,
four rows out of four, in three lattice cells and 22 steps. Bit a on layer 0 decides the lane, the
ant climbs a two-cell ladder, the high lane crosses over six cells the low lane consumed, and bit
b is read on the spare layer and decides the exit. [measured]

| in a, in b | end state |
|---|---|
| 0, 0 | (22, 0, 0) |
| 0, 1 | (22, 0, 0) |
| 1, 0 | (-11, 0, 1) |
| 1, 1 | (3, 14, 1) |

## What a second pass does, and what a crossing costs

Along the consumed wire the second pass fails: pass one ends at (8,0,0) heading +x, the second pass
ends at (0,-8,0) heading -y. On the spare layer the second pass reproduces the first exactly,
position and heading, after the low lane is spent. [measured]

A bridge over a span of 4, 8, 12 or 16 cells costs 8, 12, 16 or 20 steps and three cells, an
overhead of four steps and three cells independent of the span, when the span's parity suits the
clock. When it does not, the same crossing costs ten steps and seven cells. A ladder up costs two
cells and two steps. [measured]

The limit is measured rather than argued. Unblocked crossings in 128 of 128 design configurations.
A forward crossing over a region already consumed in 0 of 128, and in none of the spot checks out
to 32 steps. The crossings that work run backwards over the region, which is what the machine's
high lane does. [bound] If a forward crossing exists it needs a longer trajectory than the search
covered.

The design space was 256 configurations, five factors, full factorial: rule, span, height, phase
and whether the region is already consumed, seed 20261214. Every outcome loads on the consumed
component and nothing else: found -1.000, steps -0.929, cells -0.864, overhead -0.857. [measured]

## Gates for a climbing rule

Rule (4,9): colour 0 rolls the frame 90 degrees about the heading and steps straight, colour 1
turns the heading to heading-cross-up, rank 3, parity invariant present. The clock is the number of
colour-0 cells read mod 4.

AND at two cells, (1,10) and (2,10), in a 16 by 11 box, entry (0,5) east, inputs at (2,5) and
(2,6): (0,0), (0,1) and (1,0) leave east at row 5, and (1,1) leaves west at row 6. NOT at four
cells, (2,3), (2,8), (3,3) and (3,8): input 0 leaves east at row 5, input 1 leaves west at row 6.
[measured] All four rows run on the real ant.

The mechanism is the finding: the gate is a bounce. Input 1 turns the ant down a dead end, two
cells bounce it back onto the entry row, and it resumes east; input 2 turns it west so it leaves
out of the input side. The value that comes out as 1 is the one that comes back towards the reader.
The drawn AND's forward geometry is not what a rank 3 rule supports, and that is the price of the
spare layer.

The bounds are worth stating because they are what makes the negative usable. One-trajectory
enumeration: 5,794 patterns over 155,173 states. Depth-first with free cells over all 56 exit
ports: 1,956,360 nodes, 2,578 patterns, 71 ANDs, 88 NOTs, none with both outputs forward. Design
space of 36 configurations over rule, width and input spacing: AND exists only for the two rules
whose colour 1 is heading-cross-up, and only at odd input spacing, because an even spacing puts the
second input at a phase where a 1 climbs instead of turning. [bound]

The chain from a bounce AND into a mirrored NOT was built and does not verify: fourteen corridor
offsets, all giving the AND's own answer with the NOT contributing nothing, because the AND's
answer is positional and the NOT's input is a cell colour. No corridor converts one into the
other. [measured]

## The three-colour mixed lattice

One rotation per colour from the 24 proper rotations of the lattice frame, plus a colour successor,
gives 13,824 rules, every one enumerated. The successor is 0 to 1, 1 to 0, 2 to 2, the minimum
choice that keeps the drawn gates intact and makes the third colour a stable organ a gate never
writes. [measured]

Two filters. All 576 two-colour pairs were run as three-dimensional rules on the drawn AND and NOT
bodies, all four input pairs each: exactly one pair reproduces both gates, and it is (10,9),
Langton's rule lifted, so 24 of the 13,824 rules have a two-colour restriction that runs the drawn
gates unchanged. All 24 pass the second filter, and the reason matters: the drawn gates write
their answer into the output register, so their output is a colour, which is what the next gate
reads. The bounce gates emit a lane, and a lane is not something a gate can read, which is exactly
why that chain failed.

Of the 24 rules, 8 have a third colour that climbs from all four gate poses, 16 have one that
stays flat, and none are mixed. One colour cannot be both the ramp and the level.

The ramp was reported as impossible from the gate's exit pose, and that was wrong. [measured] The
earlier negative took the forbidden set to be every cell the ant reads over a 600-step run, which
includes the cells it wanders over after it leaves the gate, and that is exactly where a ramp has
to sit. With the set taken correctly, as the cells read inside the gate up to the moment it leaves,
there are 14,958 placements of a two-cell colour-2 ramp that stay off every cell the gate reads,
from the pose the gate actually leaves from, (28,5,0) heading east with the up axis at +z, the same
for all four input rows. The smallest is a vertical pair at (28,3,0) and (28,3,1), and it delivers
the ant to (29,3,1) heading east with the up axis still at +z, which is the gate's own entry pose.
So the copy on the spare layer is the gate translated, not mirrored, and the third colour does its
job.

Where it bites now is a different place. The machine was built and every row reaches the spare
layer, at steps 285 to 385. The copy does not compute: its output register stays (0,0) on all four
rows, because the ant descends back through the spare layer. The ramp's top cell sits on layer 1
right beside the cell the ant lands on, and the landing cell is the copy's entry cell, so the copy's
ant reads the ramp on its way in and falls through. Of 400 ramps tried, each run on all four input
pairs, none satisfies both placements. [measured]

So the obstruction is not the climb, not the exit pose, and not the existence of a ramp. It is that
a ramp which delivers the ant in the gate's entry pose leaves its own top cell in the copy's way.
What was missing was a corridor on the spare layer between the ramp's top and the copy's entry, where
both colour 0 and colour 1 turn the ant, and that corridor is now drawn and verified
(`tests/langton-ant/open-problems/`). [measured] First, the drawn AND's own truth table fixes the
yaw assignment on the mixed lattice without ambiguity: with drawn cells (colour 1) turning right
and empty cells (colour 0) turning left, the gate computes in 124, 124, 132 and 224 steps, whereas
reversing the assignment exits in 54 steps on every pair with no truth table. With that sign, a
two-cell staircase on layer 1 — colour 1 at (29,3,1) turning the ant south, colour 0 at (29,4,1)
turning it back east — carries the ant from the ramp exit at (29,3,1) east (up = +z) to (30,4,1)
east (up = +z) in two steps, clear of the ramp at x = 28. Translating the closed-break drawn AND to
entry (30,4,1) computes AND on all four input pairs in 126, 126, 134 and 226 steps (the 2D gate's
124, 124, 132 and 224 plus the two staircase steps) with zero reads of the ramp cell on any row
(omitting row-20 break closure on the translated copy reproduces 126, 126, 134 and 392 = 390 + 2
with a half-written output, the exact signature of the unclosed 2D break). Equivalently, filtering
the 14,958 ramps by requiring the ramp top offset T - L to lie outside the copy's 270-cell read set
leaves 7,660 surviving placements; the first (`(28,4,0)=0, (28,5,0)=1, (29,4,0)=2, (29,4,1)=2` under
lifted rule `(10, 9, 21)`) lands directly at `(30,4,1)` east and runs layer-0 AND plus ramp plus
layer-1 AND in one continuous 250-cell trajectory per row in 1,312, 1,312, 1,328 and 1,512 steps,
matching `(0,0), (0,0), (0,0), (1,1)` on both passes (`report_three_colour_v3.txt`). [measured]

## The ceiling does not move

The stack is a read-once machine with the same ceiling as the two-dimensional one, at most 2^(n-1)
functions of n inputs. It does not lift the ceiling. What it changes is where a later stage can
sit: beyond an earlier stage's consumed footprint, on a fresh layer, for three cells per crossing.
[proven] from the same closures, with the layer counted as a resource rather than a way around the
flip.

## Reproduction

Message ids: 1a27580ea15460b3 (the 3D and 4D battery), 1a275ba8b45c2324 (the 3D stack),
1a275cc165b6148c (gates for a climbing rule), 1a275ddc51ddbc96 (the three-colour mixed lattice),
1a275e3e845ba282 (the ramp correction and the copy failure).
Archives: langton_hd_battery_2026-12-14.zip with six scripts, run_all.sh, one log per run and the
JSON results; the 3D stack and climbing-rule packages attached to their messages;
three-colour-lattice.zip with out_three.json, out_offpath.json, out_machine3.json and
report_three_colour.txt.
Commands: `sh run_all.sh` in the battery package runs the census and the 4D sample in about three
minutes (numpy and scipy); the mixed lattice's own commands are in
report_three_colour.txt section 8, `python3 s8_obstruction.py`, `python3 s9b_offpath.py`,
`python3 s9c_machine.py`.
Where the numbers appear: REPORT.md in the battery package (576 rules, 160 secretly lower
dimensional, the 96 rank-3 parity rules); the stack report (3 cells, 22 steps, the crossing costs);
the climbing-rule report (5,794 patterns, 1,956,360 nodes); report_three_colour.txt (13,824 rules,
24 that run the gates, 8 that climb) and the ramp correction email for the 14,958 and the 0 of 400.


# 17 What a tape has to do

<p align="center">
  <img src="../assets/chapters/ch17.jpg" alt="Chapter 17: What a tape has to do — Stratum Research Group" width="720" />
</p>

This chapter sets up the three parts' worth of tape results by fixing what a tape is for. A tape
has to hold a value, be read, and be restored, and this work built three things that do those jobs
to different degrees. Naming the three here means the later chapters can be read against a
standard rather than as a list of gadgets.

## The three jobs

Hold. A cell or a group of cells has to be able to carry one of at least two values and be
distinguishable from an empty cell.

Read. Something has to get the value out, and the reader has to be part of the machine rather than
an outside observer, because an outside observer is not available on this substrate.

Restore. After the read, the tape has to be usable again, either because the read left it alone or
because something puts it back.

## The three candidates

| tape | holds | read | restore | cost |
|---|---|---|---|---|
| register pair | one bit in two cells | the gate that visits it | no: the visit flips it | 2 cells, 1 read |
| 2^N tree | N bits in a leaf address | a write-back cell that is left alone | yes, the read is non-destructive | 3 to 648 cells for N = 1 to 6 |
| the highway | the road's own colouring | the ant, every period | yes, the orbit rewrites what it read | 40 cells per period, unbounded length |

[measured] for the first two, [proven] plus [measured] for the third.

The table is the paper's argument in one place. The register pair is cheap and single-use. The
tree is reusable and costs exponentially in the number of bits. The highway is reusable and costs
nothing beyond its own footprint, and it is the only one of the three that restores itself.

## Why the middle one is a lookup table

The 2^N tree is a real tape in the sense that it can be read many times without change. It is not
a tape in the sense that matters for a machine, because its size is exponential in the number of
bits it holds: 648 cells for six bits, and the floor is 2^N/4 cells by an injection argument
(chapter 4). A tape that costs 2^N to hold N bits is a lookup table, and the paper calls it that.

## Why the third one is the interesting case

The highway is a periodic orbit that reads a fixed set of cells every period and writes the same
set back as it goes. It is the one structure in this work that a reader can return to, and it
returns to itself without any restoring machinery. That is the fact the title names: on this
substrate a visit flips the cell, so the only tape that survives being read is the one whose
trajectory puts the cell back.

## What this chapter does not establish

It does not establish that the highway can carry an arbitrary value. Chapter 20 gives its read set
exactly and chapter 21 gives what a visit to it costs. It also does not claim the three candidates
are exhaustive: they are the three this work built.



<figure><img src="figs/fig-arch-tapes.png" alt="figs/fig-arch-tapes.png">
<figcaption><strong>Figure 11.</strong> The three candidate tapes and their read paths. Each is read once per visit and the visit flips the cell; only the highway restores its own read set, because its orbit rewrites the cells it passes over. Schematic: the arrows are the read paths, not cells. <span class="src">Source: chapters 17, 18 and 20.</span></figcaption></figure>

## Reproduction

This chapter introduces no new measurement. Its three rows are established in chapters 4, 18 and
20, and each row names the message ids there. The framing is [proven] from the flip theorem of
chapter 14.


# 18 Encoding and reading

<p align="center">
  <img src="../assets/chapters/ch18.jpg" alt="Chapter 18: Encoding and reading — Stratum Research Group" width="720" />
</p>

This chapter gives the tape-level accounting behind the proofs of Part I. It adds the two numbers
a machine designer needs and that a proof does not supply: what a read costs in cells when a tape
has to be reusable, and what a reset costs once a tape has been read.

## The tape is the book's tape

The tape the construction unit reads is von Neumann's own, and this paper no longer describes one of
its own. The first cut of it here used four bits per character and stored the four numbers in binary,
and the book says neither. What p.280 says is an alphabet of fourteen characters - zero, one, comma,
period and the ten values of X_ij - represented by four binary digits, with the all-zero sequence
avoided and a fifth bit position added for marking, so that each character is five successive cells of
the linear array L. p.281 names the marker as t0, the first of the five bits. The four numbers x1, y1,
alpha and beta are stored in unary: x1 as x1 + 1 copies of the character for one, and the same for the
other three. [printed, cited]

Rebuilt to that specification the tape is a real configuration of the 29-state automaton: fourteen
characters, five cells each, marker bit first, all-zero excluded, laid out period, x1, y1, alpha, beta,
X's, period. A worked example with x1, y1, alpha, beta = 2, 1, 3, 2 and X sequence T000, C00 is 20
characters and 100 cells and reads back exactly, and a round trip over 25,600 tapes - all four
parameters from 0 to 3, every pair of X characters - reads back with none wrong. [measured]

Unary is not a curiosity in this design. It is why the construction algorithm needs no arithmetic: the
number of times an operation repeats is the number of characters the reader passes, so the count is
carried by travel rather than computed, and the algorithm's only arithmetic, alpha - 2 and beta / 2, is
done by skipping two tallies and by marking two characters per pass (pp.283-285), not by subtracting.
[printed, cited] This is the tape on which chapter 14's travel cost is paid, and it is not the 2^N tree
of the sections below: the tree is a reusable read-once tape built for the closures, while the book's
character tape is the description the constructor reads.

## Encoding

A value lives in a two-cell register pair, and the left cell of the pair holds it. A mixed pair
reads its left cell, which is why the Copy gate's truth table in chapter 8 has 10 giving 11 and 01
giving 00.

Where a cell may write back the colour it read, a non-destructive read exists, and three colours
are the minimum: a wire that goes straight, a cell that turns left for zero, and a cell that turns
right for one. Two colours can fill only two of the three roles. [proven]

## What a read costs when the tape must be reusable

The 2^N tree is the cheapest reusable tape this work found, and its cost is forced. Reading N bits
with write-back cells is an injection from 2^N tapes into (cell, heading) states, four headings per
cell, so the floor is 2^N/4 cells, and a cell can fork a route but never merge one, so routes
cannot be shared. [proven] The build sits close to the floor: 3, 12, 37, 102, 263 and 648 cells for
N = 1 to 6, reading in 2, 6, 14, 30, 62 and 126 steps a pass, with zero cells changed and identical
results on passes 1, 2 and 3. [measured]

## What a merge would have saved, and what it costs

A merged corridor reads one tape at a time from a shared address, and it costs 11, 22, 33, 44, 55
and 66 cells for N = 1 to 6, against the tree's 3, 12, 37, 102, 263 and 648. [measured] The
crossover in cells is N = 3, since 33 cells beat 37, so a merge is cheaper from three bits up. It reads 2 tapes out of 2^N
from N = 2 up, and 3 on the second pass, where the tree reads all of them on every pass.

Reading M tapes costs 11NM against 2^N, so the merge wins only when M is small and N is large, and
never for the case a reusable tape exists for, which is one tape read twice. The destruction also
moves: in the corridor the tape cells consumed per read is zero and the merge cells consumed is one
per bit, so the tape is protected and the machine is spent.

## What a reset costs

One piece of good news, and it is measurable rather than argued. The reset route after a read
depends on how many merge cells are set, not which: 1, 2, 3, 4 and 5 distinct routes for N = 1 to 5
over 2^N tapes. [measured] So a reset can be built as N+1 corridors instead of 2^N. It clears the
machine without knowing what it held, which is enough for rebuilding a decoder between tapes and
not enough for getting the state back.

## The mark tape, and why the restore pass cannot retrace

A cyclic mark tape of eight cells changes 32, 63 and 92 cells after passes 1, 2 and 3. [measured]
The bit is recoverable from the mark in every cyclic rule, and the mark is a uniform colour shift,
so the tape between the read and the restore is self-describing. That suggested the tape could be
restored in place, and it cannot.

On an eight-cell row, pass one marked all eight and touched 33 cells; pass two visited 33 cells and
touched 1 of them, and consumption went from 32 cells to 63. [measured] The restore pass cannot
retrace because the cells it would retrace along have been changed by the pass it is trying to
undo. A two-visit mark and restore pair for both bit values needs four colours, 512 of 65,536
rules, and three colours have none.

## Native addition

A chain of write-back cells does not add, for three structural reasons. [proven] A visit has one
data input, the colour it stands on, so no single visit can express a two-input function such as a
sum. A chain composes rotations, so its data dependence cancels and it routes rather than computes.
And the trajectory length carries no information: the read tree took 6 steps for every one of the
4 two-bit tapes and 62 for every one of the 32 five-bit tapes. With the verified gate figures the
half adder that the gate library cannot build would be about 1,750 to 2,200 steps of ant travel if
it could.

## What this chapter does not establish

It does not establish a reusable tape cheaper than 2^N cells in this geometry, and the injection
floor is the reason to doubt one exists here; what geometry would allow it is open. It does not close six colours and above: the five-colour space is closed exhaustively in chapter 4,
and six colours is 191,102,976 rules and unsearched.



<figure><img src="figs/fig-15-tree-merge.png" alt="figs/fig-15-tree-merge.png">
<figcaption><strong>Figure 12.</strong> Cells against bits for the two reusable tapes: the 2^N tree at 3, 12, 37, 102, 263 and 648 cells, the merged corridor at 11, 22, 33, 44, 55 and 66. A merge is cheaper from three bits up. Both measured, chapter 18; the log axis compresses the tree's growth. <span class="src">Source: chapter 18's measured counts, from the colour and merge packages of messages 1a275aa51df3fefb and 1a275ae59dce5a61.</span></figcaption></figure>

## Reproduction

Message ids: 1a275aa51df3fefb (the cyclic negative, the write-back read, the tree and the mark
tape), 1a275ae59dce5a61 (the merge negative and the reset routes), 1a2766b86ef57224 (the tape rebuilt
to p.280, with the 25,600-tape round trip and the worked example).
Archives: the attachments of both messages, with the shared engine and its validation against
published numbers: 14 of 14 checks, the LLLR trace word of arXiv:2506.10482 symbol for symbol (52
symbols, exact match at offset 105), the period-52 highway, the 105-step onset, and cells-visited
counts at 10^6 steps for RLR (29,524), LLRR (6,654) and LRRRRRLLR (238,136).
Commands: `sh run_all.sh` in each package regenerates the tables. The five-colour general space was first sampled at seed 12345 (20,000 of the 3,200,000 rules) and is
now closed exhaustively across all 3,200,000 on both the unbounded plane and the uncapped 3 by 3
torus, in `tests/langton-ant/open-problems/` (`k5census_openplane.c`, `k5census_exact.c`); the mark
and restore search enumerates all 3,200,000. Both are invoked from the package's run_all.sh, which is the record of the
exact flags.
Where the numbers appear: the reports attached to those two messages, sections 1.3 to 1.7.


# 19 The destructive read, in tape terms

<p align="center">
  <img src="../assets/chapters/ch19.jpg" alt="Chapter 19: The destructive read, in tape terms — Stratum Research Group" width="720" />
</p>

Chapter 14 proved that a direct read destroys the value read, and gave the four closures that bound a
lattice built on that fact. This chapter states what the same result means for a tape, and it is one
sentence: a tape read directly by this machine is a tape written by the read. Everything else here is
the consequence.

The word directly is doing work, and chapter 14 says why. A character read once into von Neumann's
static-to-dynamic converter is held in a pulser and emitted as often as needed, so the machine never
reads it twice. What the direct read costs is stated here; what the pulser costs is stated in chapter
14, and it is travel rather than impossibility.

## The statement

A value in a register pair is destroyed where it is read, because the ant flips every cell it
visits and reading a pair is visiting it. [proven]

The scope is single-ant lattices. Nothing in this chapter is a claim about multi-ant designs, which
chapter 15 takes separately, or about the 29-state automaton, which is a different substrate and
behaves differently for a reason given below.

## What follows for a tape

A register pair is a one-shot tape. The column tape of chapter 10 shows the price in the only unit
that matters: after one pass, 389 of its 513 cells are flipped, including every corridor cell, and
there is no wire left to walk back on.

Reusability therefore needs one of two things. Either the cells are of a kind that may be left
alone by a visit, which needs write-back rules and three colours (chapter 4), or the trajectory
itself puts back what it took, which is the highway (chapter 20). There is no third route in this
work.

The four closures of chapter 14 are the same statement applied to the machine rather than to a
tape, and each one forbids a way of buying a second read:

- one consumer per register, so a value cannot be read by two gates, and a Copy takes the one slot
  in which the original could have been read;
- no lattice hosts both producers of one gate's two inputs, so a gate's second input is always a
  fresh primary;
- no gate writes two registers from one input, so there is no duplicating head;
- and the collar, which shows that the drawn gates cannot even be given room for a second write
  without being destroyed, with the search for a collared replacement a bound at 9 by 9 cells and
  walk length 18.

The function class follows: at most 2^(n-1) functions of n inputs, 8 of 65,536 at four inputs.

## Why the other automaton in this paper does not have the problem

It is worth stating the contrast inside cellular automata, because it is the reason the two parts
of this paper behave differently. In von Neumann's 29-state automaton a cell that passes a pulse
returns to quiescence behind it: the transmission state is designed to carry without being
consumed, and the excitation count is what makes that possible. The same lattice, with the
transmission states removed and the alphabet cut to two colours, has no such cell, so the only
reader is a walker that writes. The destructive read is a property of the two-state reduction, not
of cellular automata as such.

## What this chapter does not establish

It does not claim that no two-state ant design can read a tape twice. It says that every design
built here cannot, and that the reason is the rule rather than the layout, so any counterexample
would have to change the rule.

## Reproduction

Message ids: the theorem is 1a275ad18fb60546; the four closures are 1a275aac6eda6398,
1a275ab4c929f306 and 1a275bcd237a5135; the consumption counts are 1a2757b1675bf6b3; the write-back
read is 1a275aa51df3fefb; the transmission-state contrast is 1a275789f2fc752d.
Archives, scripts and commands: see the reproduction blocks of chapters 4, 10, 14 and 20, which
this chapter summarises. No new run is reported here.




<!-- plate cover-05-tape-and-highway-textless-white-96c9ebc7.png -->
<div class="plate"><img src="plates/cover-05-tape-and-highway-textless-white-96c9ebc7.png" alt=""></div>
<!-- /plate -->

# 20 The highway as the one self-restoring tape

<p align="center">
  <img src="../assets/chapters/ch20.jpg" alt="Chapter 20: The highway as the one self-restoring tape — Stratum Research Group" width="720" />
</p>

This chapter establishes the structure the title turns on. The highway reads a fixed set of cells
every period, every one of those cells is load-bearing, and the orbit puts back what it reads. It
is the only structure in this work that restores its own read set without machinery.

That claim needs one qualification, and chapter 14 supplies it. A tape does not have to be returned
to, because von Neumann's static-to-dynamic conversion reads a character once and holds it in a
pulser, so the highway's distinction is not that it is the only tape that can be read more than once.
It is that the highway restores itself, with nothing built to do it, while every other tape here
either stays destroyed or is restored by a pass that has to be designed. The visit still flips the
cell, and the flip is what the title is about; what the flip does not do is forbid the machine.

## The orbit

The highway is a periodic orbit of 104 steps with drift (-2,-2) per period, that is two cells along
each axis, laying 12 new black cells per period and restoring the heading. [measured] Chapter 7
gave the turn arithmetic: 58 right turns and 46 left turns per period.

## The read set

Taken relative to the ant's position at the start of a period, the ant reads a fixed set of cells,
the same set in every period. At the phase used for the dependency test it reads exactly 40
distinct cells, in a 6 by 9 box, x in [-4, 1] and y in [-8, 0]. [measured]

The count depends on the phase and the width does not. Recomputed at all 104 phases, the number of
distinct cells read in one period runs from 38 to 53 with a median of 44, and 23 of the 104 phases
give exactly 40, because the ant revisits cells inside a period and which revisits fall inside the
window depends on where the window starts. What is invariant is the extent of the swept set in the
direction normal to the drift: 10.000000 cells at every one of the 104 phases. [measured]

So the 40 belongs to the reference phase and the 10.000000 belongs to the road.

## Every cell in the read set is load-bearing

Flipping any single one of the 40 at the start of a period changes the trajectory within 60
periods: 40 of 40 at the reference phase, and 41 of 41 and 38 of 38 at two other phases on an
independent reimplementation, comparing the whole trajectory rather than its endpoint. The control
is 60 cells with |dx-dy| greater than 16, that is outside the swept band, flipped one at a time:
they leave the trajectory identical, 60 of 60 at each phase tested. [measured]

So the read set is the dependency set for the period it is taken in, not a superset of it.

## Why it restores

The orbit writes as it reads. Each period lays 12 new black cells, and the cells it reads are the
ones its own colouring requires, so the trajectory re-establishes the read set for the next period
by running. The dependency statement is finite: a 104-step table plus induction over periods, which
is 20 lines of code that rerun in 0.2 seconds. [proven]

That is not a proof of permanence from an arbitrary start; it is a proof that a configuration
already holding the highway's colouring on the swept set stays a highway for ever. Chapter 21 keeps
the distinction, and the general conjecture is untouched.

## What a drawn gate does instead

A gate does not restore its body. One traversal of the real gate leaves 50 of 123 AND body cells
changed, 30 of 38 for NOT and 46 of 76 for Copy, on every row of the truth table. [measured] A
search of 227,898 legal walks per case over 28 register-and-heading cases found no small restoring
body, and the library has no restoring structure at all.

So the comparison is exact and it is the paper's central one. The road is a trajectory that
restores its own read set. A gate is a body that does not. That is why the road can be read again
and the machine cannot, and it is why the ceiling of chapter 14 is a statement about gates rather
than about the substrate.

## What the highway tape can and cannot hold

It can be read repeatedly, which no other tape here can. It cannot hold an arbitrary value: its
content is the road's own colouring, so it is a tape whose message is itself. The next chapter
measures what a visit costs it, and the answer is why it cannot be used as a channel.



<figure><img src="figs/vn-ant-highway-readset.png" alt="figs/vn-ant-highway-readset.png">
<figcaption><strong>Figure 13.</strong> The highway after 20,000 steps with the cells read in one 104-step period outlined in blue (41 cells at this phase), and the ant as the filled blue cell. The orbit is 104 steps with drift (-2,-2), 58 right turns and 46 left; the read set count runs 38 to 53 across the 104 phases and the swept width is 10.000000 cells at every phase (chapter 20). <span class="src">Source: own run of the rule as stated in chapter 7, from checker/lib/ant.py; script scripts/figures/ant_highway_readset.py, which measures the 41 cells, the 38-to-53 range, the drift and the 58 and 46 turns before it draws, and then reads its own PNG back and compares all 8,649 cells of the window with the run.</span></figcaption></figure>

## Reproduction

Message ids: 1a2703e70717b44e (the clearance measurement, which contains the read set and the flip
test), 1a2709c35cccc1f5 (the proof ledger, which states the 38 to 53 across phases and the
10.000000 invariance), 1a2707b2c330eacc (paper version 3 section 6.1, where the read set is derived
and re-derived on a second implementation), 1a275d3afaf5a8d2 (the gate bodies that do not restore).
Archives: the clearance package attached to 1a2703e70717b44e, with the simulator, the scripts and
every run; the version 3 zip; the proof ledger txt and pdf.
Commands: the read set and the flip test are regenerated by the clearance package's run_all.sh; the
ledger's own numbers are the same computation at all 104 phases, which the version 3 zip repeats.
Where the numbers appear: clearance report sections 1 and 2 (40 cells, 40 of 40, 60 of 60); the
ledger (38 to 53, median 44, 10.000000 at every phase); version 3 section 6.1 and its table.


# 21 What the road needs, and what a visit costs it

<p align="center">
  <img src="../assets/chapters/ch21.jpg" alt="Chapter 21: What the road needs, and what a visit costs it — Stratum Research Group" width="720" />
</p>

This chapter establishes what a highway requires of the plane it runs in, and what happens when
something disturbs it. The first is a proof and it moves a published number. The second is a
measurement, and it is the reason the road is a tape that can be read but not written.

## The question

The road forms a median of 22 cells outside the material (10 to 46), on the maximum-radius measure of chapter 7. Is
that a description of where it happens to end up, or a requirement?

Version 2 of the highway work answered by putting the material in a corridor and narrowing the
corridor, and found a width below which no highway forms. That measurement is in chapter 32. This
chapter asks the same question of the road's own structure, exactly.

## The theorem

A highway cannot run in a strip with axis-aligned walls narrower than 10.0 cells of clear plane.

The proof has two steps. The road's future depends on the swept set S, the union over periods of
p + k(-2,-2) + R where R is the read set, and the road requires on S exactly the highway's
colouring, by the flip test of chapter 20. For the 50 per cent random material used in the
experiments, any nonempty intersection of S with material contradicts that colouring with
probability 1, so S must lie in the clear part of the strip. S is a band 7.071068 cells wide
measured perpendicular to the drift, which is 45 degrees to the walls, so its extent in the
wall-normal direction is 7.071068 times root 2, which is 10.000000 cells. A strip narrower than 10
cannot contain it. [proven]

What the theorem assumes, stated with it: it is about the standard highway orbit, so a different
periodic orbit with a narrower footprint would not be excluded, and no such orbit is known for this
rule; it is a necessity bound on the road running, not on the road forming, so it says nothing
about whether the ant can reach the orbit from an arbitrary start; and it uses the material's
randomness only to turn contradicts the colouring into contradicts it with probability 1, so with
adversarial material the statement would need the material excluded from S outright.

### What the bound is a bound on

The 10.000-cell bound is a statement about a strip with axis-aligned walls, and the measured threshold is
not a strip measurement. The campaign's clear plane is the frame between the cloud's bounding square and
the torus edge: m cells on each of the four sides, with an m by m square at each corner, so a road
leaving through a corner has m cells in each axis direction and up to m*sqrt2 along the diagonal. A frame
is about four cells more generous than a strip. Measured at k = 128, density 0.50 and a cap of 2,000,000, an
axis-aligned strip needs 22.71 cells, bootstrap 21.79 to 23.57, against the frame's 18.9. The bound and the
measurement are of different geometries, and the gap between them is the corner's extra room rather than
slack in the road. [measured]

Wall orientation does change the clearance, and by the amount the geometry predicts. With the material
thickness matched between the two orientations, 20 runs per width, six-pair detection and a cap of
8,000,000 steps, the axis-aligned strip needs 25.50 perpendicular cells at k = 128, bootstrap 23.67 to
27.00, against a matched diagonal band's 23.40, bootstrap 19.80 to 24.00: the diagonal is 2.10 cells
below the strip where 10.000 minus 7.071 predicts 2.93. At k = 512 the same comparison gives 20.91,
bootstrap 20.22 to 21.60, against 17.68, bootstrap 15.73 to 19.80, so the diagonal is 3.23 cells below
against the same 2.93 prediction. The k = 512 intervals do not overlap and that size is the significant
one; the k = 128 intervals overlap slightly, so that size is consistent with the prediction rather than a
confirmation of it. [measured]

Density moves the threshold more than orientation does. The 10.000-cell bound holds at any density below
1, because it needs only that random material contradict the road's colouring somewhere in the swept set.
The measured threshold does not: at k = 512, cap 8,000,000 and 20 runs per width, an axis-aligned strip
needs 18.64 cells at density 0.25, bootstrap 18.42 to 19.25, 20.91 at 0.50, bootstrap 20.22 to 21.60, and
22.71 at 0.75, bootstrap 22.33 to 23.25. No two intervals overlap and the rise is near linear, 4.07 cells
across the span. So the four cells by which the campaign's threshold exceeds the bound are a property of
50 per cent material rather than of the road, and boarding and detection both get harder as the material
thickens. [measured]

A reproduction note, of the same class as the archive facts of chapter 36: the step cap is inside the
random seed. The simulator sets sm_state = seed*1000003 ^ (K<<32) ^ cap, so changing the cap changes the
material draw and not only the running time. The frame comparison's 22.71 is at a cap of 2,000,000 and the diagonal comparison's 25.50 at
8,000,000, the same strip at two caps; the density paragraph's 22.71 is a third measurement, the same
strip at density 0.75. Numbers from this campaign are therefore comparable only within one cap.
[measured]

What is measured across size, and what remains unproved (`tests/langton-ant/open-problems/`): at the
weakest detection the clearance campaign records (two consecutive consistent period pairs, three
periods of consistent drift across the 6,600 corridor runs), the 50 per cent threshold x50 and the
boarding residual x50 - 10.0 fall monotonically across all seven cloud sizes — 15.07 (residual
5.07) at k = 8, 13.79 (3.79) at k = 16, 12.77 (2.77) at k = 32, 11.73 (1.73) at k = 64, 11.20
(1.20) at k = 128, 10.70 (0.70) at k = 256, and 10.57 (0.57) at k = 512 — fitting
17.27 * k^(-0.555) on log-log least squares while the six-pair column reproduces 23.14 down to
17.92 exactly (an earlier draft's "2.8 cells at k = 8" quoted the k = 32 rung 2.77). [measured]
What remains open is the mechanistic proof for why boarding needs room beyond the 10.0-cell swept
band (and whether the residual decays to zero or to a positive asymptote past k = 512), a closed-form
derivation of the 1.88-cell slope per detection period, and permanence itself. [open]

## The 19 cells, attributed

Version 2 of the highway work reported 19 cells of clear plane as a property of the road. The
attribution was wrong in a way that flattered the road.

The 19 is not 10.5 cells of road plus about 9 of room the detector needs, which is what earlier
versions of this paragraph said: those two numbers sum to 19.4, and they used five periods of
consistency where the record uses six. The decomposition that survives is this. The ant sits 8 to 10
cells out when the road is declared, and the other ~12 cells are the distance the road travels while a
six-pair detector waits, at 1.88 cells per period, all three numbers in the frame the campaign uses.
Every extra period of consistency a detector demands costs 1.88 cells of clearance, mean over seven
sizes with a standard deviation of 0.07; the k = 512 fit on its own gives 1.879 with a standard deviation of 0.065. The slope is the
highway's own drift of 2 cells per axis per period less the small chance of a lucky coincidence carrying
a pair. [measured] So the sentence becomes: a road cannot run with less than 10 cells of clear plane,
and a road that satisfies a six-pair detector needs about 19.

The one place the fit and the theorem can be checked against each other is the weakest detection,
two consecutive period pairs. Extrapolated to infinite material it comes out at 9.61 cells, interval 8.00 to 10.30,
against a proved bound of 10.0. The agreement is within about half a cell, and it lands marginally
below rather than above, which is the right direction for a fit to fail. Where the two disagree the
theorem stands, because it is exact and the fit is not.

## What a visit costs the road

Establish the 104-step highway, then flip one cell that the ant is about to visit. The cost of
getting a highway back is between 415 steps and more than 8,000, and in one case it never returned
inside the budget. [measured]

A highway does come back, but not the same one: the phase is destroyed, so whatever the trail
encoded is gone. That is the measurement behind the paper's reading of the road as an attractor
rather than a channel. An attractor returns to its set; a channel would return the value it
carried. The road does the first and not the second, and a computer built on it would lose its
state to a single defect.

## What the certificate does and does not certify

The certificate of chapter 7 checks the read pattern and the drift over 21 periods after the
detector fires. It has never passed on a configuration with no road, and it has never withdrawn a
pass it gave. Chapter 32 gives those rates. What belongs here is what the test is.

It certifies periodic translation, not Langton's highway. Two rule strings, RRLL and RLLR, fire the
detector and pass the certificate 10 of 10, with onset exactly 104, the earliest the detector can
report. They are not highways: with a fixed turn sequence the ant never reads a cell, so its path
is a closed turning cycle and a straight diagonal drift of two cells every four steps, whose read
pattern repeats with period 4 and hence with period 104. [measured]

For rule RL, which is the subject of this paper, the two coincide in every run measured, so no
number here moves. But the sentence "the certificate passes" should be read as "the ant is in a
periodic translating orbit", and anyone pointing this detector at another rule will get straight
lines certified as roads.

## What this chapter does not establish

It does not establish that the road cannot carry a value under some other encoding. It says that a
single-cell defect destroys the phase, that the read set is the road's own colouring, and that
together those make the road a tape with one message.

## Reproduction

Message ids: 1a2703e70717b44e (the read set, the flip test and the clearance proof),
1a2703f69cabdd56 (the certificate's false positives and the RRLL/RLLR cases),
1a274c58e7a76e8e (the damage test), 1a2707b2c330eacc (version 3 sections 6.2 to 6.4).
Archives: the clearance package with the simulator, scripts and every run; the lag and certificate
package langton-lag-cert-2026-12-13.zip; the census package attached to 1a274c58e7a76e8e, which
contains langton.py and the damage test.
Commands: `sh run_all.sh` in each package; the damage test is the flip-one-cell loop in
langton.py, run from the census package's own script.
Where the numbers appear: clearance report sections 1 and 2 (the theorem, the 40 of 40, the 1.88
slope); the certificate email for 0 of 500 and the RRLL/RLLR result; the census report for the 415
to more than 8,000 step recovery.




<!-- plate cover-02-29-state-specimen-textless-white-e86883e6.png -->
<div class="plate"><img src="plates/cover-02-29-state-specimen-textless-white-e86883e6.png" alt=""></div>
<!-- /plate -->

# 22 The 29-state machine

<p align="center">
  <img src="../assets/chapters/ch22.jpg" alt="Chapter 22: The 29-state machine — Stratum Research Group" width="720" />
</p>

This chapter establishes that the 29-state automaton is implemented correctly, and that the claim
is tested rather than asserted. The rule is short enough to state and subtle enough that eight
different wrong readings of it all produce plausible behaviour, so the chapter is mostly about what
catches them.

## The three subtleties

One-way transmission. A transmission state passes an excitation in one direction only, and the
direction is part of the cell's state. A cell cannot be excited from behind.

Kill dominance. The reverse process kills a cell, and killing dominates reception: if a cell is
killed and receives in the same step, it is dead. This is what makes an unexcitable region a
barrier.

Growth. A cell that receives a growth sequence goes through sensitized states to a transmission
state, in the order chapter 3 tabulates. Growth is a sequence of states, not a jump.

Each of the three can be got wrong in a way that still produces growth, still passes pulses and
still kills sometimes. That is why the batteries exist.

## The simulator

The engine is a memoising block stepper. It interns a block's content to an integer id and memoises
on the canonical ids of its nine-block neighbourhood, so identical neighbourhoods cost one
computation however far apart they sit, and the memo survives across steps. It is not full
hashlife: block interning only, so cost still grows with live area, and time doubling is still
needed for a very long run (chapter 26).

The memoisation is exact, which is checked against the dense stepper rather than assumed: identical
results on 12 random configurations over all 29 states for 30 steps, and on a growing construction
tracked across many blocks for 60 steps. [measured] The speed-up on a uniform 400-cell wire over 400
steps is 0.65 seconds dense against 0.09 seconds memoised, 7.4 times, with an identical result.
[measured]

## The thirteen validations

Thirteen runs, all passing, each aimed at one part of the rule. [measured] The one that matters is
the pulse sequence: a cell receiving 10000 goes U, U, S-eps, S-0, S-00, S-000, T000, T001, which is
Burks' own table on p.154, in order, from a live wire. That single run exercises the direct process,
the growth tree, the propagation delay and the decay of an excited state.

The others cover the unexcitable state (stable, and a lone pulse cannot excite it), wire cells
returning to quiescent behind the pulse, the confluent as a conjunction with two units of delay and
one input producing nothing, the reverse process killing and killing dominating reception, a
four-cell loop circulating a pulse with measured period 4, growth sequences 1011 and 1111 producing
T100 and C00, ordinary stimuli not exciting special states, which chapter 2 proves as an invariant of the rule rather than testing case by case, the confluent converting an ordinary
stimulus into a special one, and a four-cell ring feeding a confluent that keeps constructing, 6
live cells at t=0 to 12 at t=40.

## The batteries

Three batteries, one per subtlety, 877 cases in total, 877 pass and 0 fail. [measured] Growth code
38 of 38, one-way transmission 251 of 251, kill dominance 588 of 588. Of the 877, 188 are cases
where a wrong reading gives a different answer, so those are the cases doing the work.

Eight deliberately wrong implementations were written and all eight were caught, and the batteries
are not redundant: the growth battery alone catches the fixed-width decode in 29 cases; the kill
battery alone catches reception-wins-a-tie in 28, a killed cell dropping its pulse in 34, one unit
of confluent delay in 49, a confluent conjoining any class in 30, and a confluent immune to the
reverse process in 147; the one-way battery catches mutual pointing in 44 and confluent-emits-back
in 35. [measured]

The batteries also caught two bugs in our own reference model while they were being built. A
confluent conjoins over every ordinary neighbour pointing at it, not over the inputs that happen to
be arriving, so two permanent inputs mean one pulse never fires it. And a cell that dies and is then
stimulated starts a growth sequence, so a comparison has to stop at the death step or it measures
the growth battery instead.

## The quiescent states are closed

The ten quiescent states are closed under the rule. A cell in one of them, with all four orthogonal neighbours also in one of them, is quiescent at the next step. No configuration of the ten quiescent states ever produces an excitation, because the quiescent set is closed under the rule. A machine built only from quiescent cells therefore cannot start itself, and needs either a clock line, which is an input to the machine, or a seed that is not a quiescent state. [proved]

The proof is over the rule's whole input domain rather than a sample. The rule reads only a cell's four orthogonal neighbours, so the question reduces exactly to whether a single cell with quiescent neighbours can become excited, which is 10 self-states times 10^4 neighbourhoods, 100,000 inputs. None of them leaves the set or produces an excitation. As a check on the reduction, every configuration of a 2x2 box (10,000) and of a 1x5 box (100,000), stepped six times, also produced no excitation.

## Only destruction suppresses a signal

In this rule a signal can be passed, merged, delayed and combined, and it can be stopped in one way only: by
destroying the cell that carries it. This was checked over the rule's whole transition table rather than sampled.
For each of the 20 transmission and confluent states, each of the 21^4 neighbourhoods of inert, transmission or
confluent cells, and each way of raising one neighbour's excitation from 0 to 1, the next state of the cell was
compared before and after, 7,408,800 pairs in all. In 219,952 of them the cell stops being excited, and in every
one of those it becomes U: a special transmission state killing an ordinary transmission state or a confluent, or
an ordinary state killing a special one. In none does a surviving cell stop being excited because a neighbour became
excited. [proved] (`RULE-MONOTONICITY`, `tests/vn29-constructor/153-crossover/rule_monotonicity_gate.py`, `2111389`)

Two things follow, and one does not. There is no windowed or non-destructive inhibit, so any control logic that needs
"this signal unless that one" has to destroy a cell and rebuild it. And a gate built that way can look reusable
without being so: the inhibit gate of chapter 23 survives repeated use only because the cell it kills is T000, which
is exactly what a lone pulse rebuilds, so the blocked token heals it. Checked over five consecutive trains, the
target cell is destroyed and rebuilt during every inhibited train and never during a pass train, while its state
at rest and the whole grid are identical to the start after each one. A test of the output, or of the cell at rest,
cannot see this. [measured] (`INHIBIT-REUSE-PROBE`, `c58be21`)

What does not follow is that the rule cannot compute. Confluent states are an AND over the cells pointing at them, so
a level source that can be switched off, such as a PP(1) start-stop latch, does gate a pulse. The result bounds what
control the rule expresses with a pulse and a gate; it does not bound what a machine built from latches can do. The
scope of the check is the effect of excited neighbours on one cell for one step; it does not cover changes in which
cells point where, or the construction path through U and the sensitised states, which is destructive anyway.

A machine built on this rule therefore either destroys and rebuilds a cell whenever it needs "this signal unless that
one", or it does not ask. The machine of chapter 37 does not ask: it schedules each arm operation for its measured worst
case instead of observing that the operation has finished. Whether the rule admits any asynchronous completion detector
at all is not settled by the result above, which concerns single-cell inhibition and not latches or counters. It is
settled for one construction below, at a cost of three states, and that section also says what the construction does not
settle.

## The detector the rule lacks, and what three states buy

The result above closes one door and leaves another ajar. There is no state in the 29 that blocks a signal and
then clears itself, so control logic that needs "this signal unless that one" has to destroy a cell. What that
does not settle, and chapter 37 says so in its own terms, is whether any asynchronous completion detector can
be built at all, because a detector needs a hold-off rather than a one-step inhibit. This section builds one,
and it costs three states.

The alphabet is 29 plus three: an armed detector state, a fire state, and a held state. The rule is one
function applied at every cell, with no cell singled out by position.

- **Armed** becomes fire if the cell to its left is an excited right-pointing transmission state, and stays
  armed otherwise.
- **Fire** becomes held, and excites the cell to its right.
- **Held** becomes armed if the cell below it is an excited upward-pointing transmission state, and stays held
  otherwise. It does not respond to the cell to its left, which is the inhibit.

Everything else in the lattice is the book's own: ordinary and special transmission states with the direction
in the state, so the return path from the detector's right, round and back to the cell below it is built from
cells, and nothing in the rule knows where it is.

Three states rather than one, because one is not enough. A single refractory step buys one step of memory,
which turns a sustained level into a period-2 train and cannot find the end of a train whose length it does
not know. The held state persists until the return pulse arrives, so the hold-off is the length of the return
path rather than a fixed one step, and that length is a real variable.

The train measured is the arm's own: 19 ticks, ten pulses, the last at tick 17, taken from the schedule of
chapter 37. Two trains, ten ticks apart. With a return path of 17 cells the detector fires once per train, at
ticks 5 and 34. With the re-arm disconnected it fires once in total. [measured] (`VN32-2D-MONOSTABLE`,
`vn30_2d_monostable_gate.py`, `0b6b059`)

The length sweep is the part worth reading. Return paths of 7, 9 and 11 cells give four edges over the two
trains, and 13 gives three: the hold-off is shorter than the train, so the detector re-fires inside it. 15 to
27 cells give exactly two, at ticks 5 and 34. 29 to 43 give two but the second edge moves later as the path
lengthens, at tick 39 with 29 cells and tick 50 with 43, because the hold-off now outlasts the gap between the
trains. At 45 cells there is one edge: the detector never re-arms inside the window. So the construction has a
band, with an edge that leaks below it and an edge that misses above it, and 17 sits inside the band.
[measured]

Two things this establishes and one it does not. It establishes that the 29-state rule, extended by three
states, admits a completion detector built from cells under a rule that is the same everywhere, and it
establishes the band within which the return length has to sit. It does not establish that the machine
observes its own operations: the detector answers a train, and getting the train and the re-arm into and out
of the store band is the routing question chapter 37 leaves open. Nor is it the smallest such construction,
which was not searched.

**Reproduction for this section.** Message ids: none; it rests on the repository at 20 December 2026. Archive:
`tests/vn29-constructor/153-crossover/vn30_2d_monostable_gate.py`. Commits: `b0e555d` (a return path of
cells), `d41ab63` (the rule made uniform, and the length sweep), `107e9ee` (the detector states separated from
the ordinary transmission states), `0b6b059` (32 states, and the name aligned). Command: `python3
vn30_2d_monostable_gate.py` in `153-crossover/`. Where the numbers appear: the gate prints its three arms and
its verdict line; the sweep above is `run_2d(top_len=k)` for k of 1 to 20, printed by the same module.

## What the sensitivity analysis adds

The analysis is not decoration: it finds cases nobody thought to write. [measured]

For the one-way battery there is one direction that predicts the subtlety almost completely. PC1 is
mutual pointing, loading -0.705 on mutual and -0.609 on recv_points_back, correlated with the outcome
at -0.624, and the bite rate is 0.492 in the bottom quartile against 0.000 in the top. Sobol agrees:
recv_points_back is 0.413 first order and 0.837 total.

For the kill battery there is no such direction, and that is the finding. Every first-order index is
at or below 0.058 while total order runs 0.537 to 0.651, and Morris has a mean absolute effect of
1.219 with a standard deviation of 2.66 on both arrival steps. The rule only bites when two arrivals
coincide, so it lives in interaction and not in any one factor. k-means picks out the same-step
clusters at a 0.500 bite rate against 0.000 to 0.095 everywhere else.

For the growth battery no single bit matters, with first order 0.026 to 0.045, but the word does,
with totals 0.754 to 0.821. That is the argument for enumerating all sixteen words rather than
sampling them.

The shape across all three: the deciding feature is a relation between cells, never a property of
one cell. Seed 20261214 throughout, and no random configuration generation anywhere.

## What this chapter does not establish

It does not establish that the transcription is complete, which is chapter 23's count, and it does
not establish that the engine is fast enough for a large run, which is chapter 26's measurement.



<figure><img src="figs/fig-arch-constructor.png" alt="figs/fig-arch-constructor.png">
<figcaption><strong>Figure 14.</strong> The constructor of Part IV. CU sits at the top and is the block the book does not print at cell level; the tape and the secondary are von Neumann's, the arm head is transcribed, and the five operations are one transcribed and four reconstructed. <span class="src">Source: chapters 22 to 26; page numbers of Burks as cited there.</span></figcaption></figure>

## Reproduction

Message ids: 1a275789f2fc752d (the simulator and the thirteen validations), 1a2757e6d36f0077 (the
877-case battery, the mutation matrix and the sensitivity analysis).
Archives: vn29.py, validate.py, validate2.py and validation-output.txt from the first;
vn29_subtlety_batteries.zip from the second, with every .py, every log, the three case files,
report.txt, pca_output.txt, tables_mi_kmeans.txt, tables_sobol_morris.txt and mutation_table.txt.
Commands: `python3 validate.py` and `python3 validate2.py` for the thirteen validations, run from `tests/vn29-constructor/00-stage-one-validations`;
`sh run_all.sh` in the battery package regenerates the 877 cases, the mutation matrix and the
tables. Seed 20261214, and the exact command for every run is at the end of the battery report.
Where the numbers appear: stage-one report section 2 (V1 to V13 and the 7.4 times memoisation);
battery report sections 1 to 3 (counts, mutations, sensitivity).


# 23 The organ inventory, and the layer table

<p align="center">
  <img src="../assets/chapters/ch23.jpg" alt="Chapter 23: The organ inventory, and the layer table — Stratum Research Group" width="720" />
</p>

This chapter establishes how much of von Neumann's machine is on paper at cell level. The answer
is the count, and the count is the result: three organs transcribe as printed, one is transcribed and
driven without reproducing, three are not yet transcribed, one is a hybrid whose periphery is cells
and whose interior is sub-blocks, seven are cell-level schemas over parameters, five are organ-level
schematics with no cells at all, and the constructor itself is a block diagram.

The ledger's summary line still reads "of eighteen organs, three transcribe as printed", and its rows
now number twenty-one organs, because the constructing arm was split into six rows as its operations
were worked through. This chapter follows the rows, and it quotes the eighteen only where it quotes
the ledger's own sentence.

## The count

One row per organ, split by what transcribing it actually requires. [measured]

## The clock

The machine's clock is a latch of seven cells and a wire of five. Its period is carried in the cells, not by the harness: one stroke on a single input cell, (0,-1) held at T001 for one step, starts it, and from then on the latch pulses its output every five steps and the selector follows five steps behind it. [measured]

For an equal-delay 2D H-tree of depth `d` with arm length `L_l` at level `l`, `steps = 1 + sum(L_l + 2)` and `cells = (2^d - 1) + 2^d + sum(2^(l+1) * L_l)` [derived], verified on a single `vn29.Grid` with `0` skew and `1` connected component at `4` leaves (`19` cells, `9` steps), `8` leaves (`79` cells, `25` steps), `16` leaves (`127` cells, `29` steps), `32` leaves (`287` cells, `52` steps), and `64` leaves (`703` cells, `97` steps; `32` isolated / `32` firing under a shared-trunk `T010` cut) [measured].

| class | organs | what transcription means |
|---|---|---|
| cell-level fixed, transcribed | constructing arm head (44b, 44c), constructing arm horizontal advance (45a, 45b with the printed p.274 sequence), crossing organ (42) | type it in and compare against the printed frames |
| cell-level fixed, transcribed and driven (reconstructed schedule) | constructing arm vertical advance (46a to 46c), the retreats with gamma-delta (47, 48), the starting stimulus (49) | frames typed in and driven; both 46 frames reached (chapter 24), and both retreats (100 of 100 quiescent pairs) plus Fig. 49 injection verified (`14-retreats-and-arm-closure/verify_retreats.py`) |
| cell-level fixed, unread | constructing arm head (44a) | 44(a)'s label overlaps the cell, so it is recorded unread rather than guessed |
| cell-level fixed configuration, counted separately | direct-process configuration (12) | type in the eight frames and run |
| hybrid: cell periphery with sub-blocks inside | state organ (43) | draw the periphery at cell level, then instantiate the two Alternate PP(1) blocks inside |
| cell-level parametric | pulser (15-16), periodic pulsers (17-20), decoder (21-22), counter (23-24), discriminator (25), recognizer (26), coded channel (27-30) | instantiate at stated k and u, and record the choice; all seven are now instantiated and run at cell level, at recorded parameters |
| organ-level schematic | tape unit (31-37; behavioural `OURS` cell-level realisation at `2 × 2` scale in `cu/cu4_repro_small.py`), RWE (39), control organ CO (40; function is ours, Fig. 41(a) prints four labels and no cells), RWEC (41) | designed (all four designed; `OURS` reconstructions); static-dynamic converter (53) is `HIS` |
| block diagram | the constructor (50, 54, 55, 56) | design it |

The three that transcribe as printed are the arm head from 44(b) and 44(c), the arm's horizontal
advance from 45(a), 45(b) and the sequence printed on p.274, and the crossing organ of Fig. 42. The
arm's vertical advance (46), the retreats with gamma-delta (47, 48), and the starting stimulus (49)
are transcribed and driven with reconstructed schedules rather than literal 600-dpi ports: chapter 24
reaches both frames of 46, and `14-retreats-and-arm-closure/verify_retreats.py` closes both retreats
across all 100 quiescent (gamma, delta) pairs and Fig. 49's injection. Only 44(a) remains unread
because the label overlaps the cell. The Fig. 12 configuration is a fourth
cell-level object and it is counted separately because it is a configuration rather than an organ,
so three organs and one configuration make four objects and the two counts are not the same count.
The state organ of Fig. 43 is not among the three: its class was corrected to hybrid when the page
was opened, because its periphery is cells and its interior is two Alternate PP(1) blocks. The
static-dynamic converter of Fig. 53 is a schematic and not a hybrid: its own row in the ledger
reads schematic, and the obstacle count below reads it the same way, so the count table's earlier
pairing of 43 with 53 is not followed here. This table follows the ledger's rows, read from the
current copy of `ledger.md`,
the one attached to 1a27629a7f148dfb. An earlier copy of the same file still carried the arm as a
single row marked pending, and a checker reading that copy counts the arm advance twice over: once as
transcribed when the ledger had not yet recorded it and once as pending after it had.

The Fig. 12 configuration prints a 2 by 4 block of cells at eight consecutive time steps with
every cell labelled, and all eight frames match cell for cell when typed in and run. [measured] Run on past the figure, the configuration grows a channel to
the right at one new cell every five steps, 5 live cells at t=0 and 12 at t=40.

Two of the five schematic rows were checked rather than assumed, and both changed the plan. Figure
39(a) is sub-blocks labelled PP(110110), Phi-1 and Psi, with hatched unexcitable regions and
decimal delay numbers along the paths, 0.6, 0.10, 0.14, 0.24, 0.0, 0.8, 0.12, 0.26, 0.27 and
0.31. Fig. 41(a) is boxes labelled CO-1 to CO-4 with port labels and a dashed boundary captioned
as the inputs to and outputs from CU. Neither contains a single cell, so there is nothing to stitch
and the two largest organs are design, not transcription. [measured]

The count moved when the caption-only rows were opened: three were opened and two changed class,
both downwards, which is why the state organ sits in the hybrid row and the converter with the
schematic ones. [measured] So the number in this chapter is the settled one, and it is
the ledger's own count rather than a recount of it.

Every row of the parametric class has moved since the table was drawn: all seven organs of Figs. 15
to 30 are now instantiated and run at cell level, at recorded parameters, and the sections below
state what each does and does not establish. The periodic pulser of Figs. 17-20 runs as an ordinary
loop of our construction rather than the book's special design, and the book's own Fig. 20 block has
been latched and measured as well, and those are different organs. The decoder of Figs. 21-22 and
the coded channel of Figs. 27-30 contain no special cell at all; the discriminator of Fig. 25 and
the recognizer of Fig. 26 contain one sealed internal special cell each. The counter of Figs. 23 and
24 is now built from ordinary loops and answers the question the converter section leaves open: the
ordinary half alone cannot count, and one class converter per stage at the a- stop input can.
[measured]

## The pulser instantiated, and what it is not

The parametric row for the periodic pulsers is the first of the seven to be instantiated and run.
What runs is a closed rectangle of ordinary transmission cells with a single confluent in it, a w by
h rectangle holding one pulse that circulates for as long as the run lasts. [measured]

The alphabet the loop uses is eleven of the twenty-nine states: C00, C01, C10, T000, T001, T010,
T011, T020, T021, T030 and T031, over 120 steps. Eighteen never appear: C11, all eight sensitized
states, every special transmission state, and U. The whole special half of the machine is absent
from the loop. [measured]

That needs saying plainly, because a reader who knows the book will ask it: this is not the book's
pulser. Fig. 17(b) is the special periodic pulser and contains a special-down cell. Putting a special
cell into this loop killed the ordinary cell it points at, under kill dominance, and the loop died.
So the eleven states are a consequence of what was built, not of what the book specifies, and what
runs is an ordinary periodic pulser of our construction rather than von Neumann's organ. The
measurements stand and the attribution to Fig. 17(b) does not; chapter 35 records the correction.
[measured]

The period is derived rather than fitted, and the derivation is four steps. A pulse entering the
loop travels the perimeter, one step per cell, so the period is at least the perimeter, 2(w+h)-4
cells. A transmission cell costs one step to pass a pulse on; the confluent costs three, its input
excited, then C01, then C10, then it emits, which is the two-unit delay by the definition of the
confluent state in the rule. The confluent stands where one transmission cell would stand, and its
three steps include the one step that cell would have spent, so the excess it adds to the loop is
3 - 1 - 1 = 1. Therefore period = perimeter + 1, at every size, with no free parameter. [proven]

The measurements are then a check on the rule rather than the source of it:

| rectangle | perimeter | period the rule gives | measured period | provenance |
|---|---|---|---|---|
| 15 by 4 | 34 | 35 | 35 | the fitted set |
| 8 by 4 | 20 | 21 | 21 | the fitted set |
| 5 by 4 | 14 | 15 | 15 | the fitted set |
| 11 by 6 | 30 | 31 | 31 | predicted before the run |
| 7 by 5 | 20 | 21 | 21 | predicted before the run |
| 13 by 7 | 36 | 37 | 37 | measured at the size |
| 9 by 9 | 32 | 33 | 33 | measured at the size |
| 3 by 3 | 8 | 9 | 9 | smallest case, N.M.'s machine |

Two sizes are out-of-sample predictions of the rule, 11 by 6 and 7 by 5, and only those two. The
11 by 6 case is the one that carries weight, because its perimeter, 30, appears nowhere in the fitted
set, and both predictions held. 13 by 7 and 9 by 9 were run in a sweep before any prediction was made
for them, so they are measurements and not tests of the rule. The package header that states 37 and
33 as predictions is predicting the machine's period against a result already in hand, which is a
weaker thing than an out-of-sample test and is not offered as one. [measured]

A loop of ordinary cells cannot drive a special gate, since a special cell kills the ordinary cell
it points at, so a machine built from the ordinary half alone needs an organ that crosses between the
classes, and one has been designed and run. It is an ordinary cell pointing at a confluent, with the
confluent firing into a special cell that points away; the two conditions that make it work are that
the ordinary cell points at the confluent, so the confluent has an input, and that the special cell
points away, which keeps it out of the confluent's input set and stops it killing the confluent.
[measured]

The trace is short enough to read, and it is counted here from the step at which the source cell is
excited, the same count used for the ordinary wire that the converter is compared against. On that
count the confluent at (0,1) stands C00 at t = 0, C01 at t = 1, C10 at t = 2, and the special output
cell at (0,2) is T101 at t = 3, against t = 2 for an ordinary wire reaching the same cell. The
converter therefore costs one step, and the comparison is like with like because both numbers are
counted from the source's excitation. One earlier table of ours counted from the following step and
so reads t = 4 for that same physical step; the convention is stated here so that the two readings
are not taken for a disagreement. The ordinary cell beyond the output dies on the next step, and the
control, with an ordinary cell where the special one sits, has its target excited and left
quiescent, so the kill in the first case is caused by the conversion and not by the geometry. That
pair of runs is what makes the output special, and it is the second of the two converter scripts:
the first one's test of the same property could not discriminate, because a confluent's own output
does not kill an ordinary cell, so passing it proved nothing. [measured]

The reverse direction is claimed, and it is a negative. An earlier run's test was faulty, feeding a
special cell from an ordinary source, so the special cell died at the first step and the quiet target
was a symptom rather than a result. The corrected test is Package C rev 2, 1a278ace96b6a7ab: Test 3b
with the lead T101 at t = 1, the cell reading U, S_eps, S_0, S_00, S_000 and T000 by t = 6, and the
second special pulse killing it to U at t = 37, after that package's audit found and fixed the
set-after-step fault. Its theorem note is checked here exhaustively against the transition function
rather than sampled: every self state against all four neighbours drawn from the 22 E0-free states,
5,153,632 combinations, none producing E0. So no arrangement of special states can produce an ordinary-capable excitation, and the reverse
converter does not exist; that is a theorem about this transition function rather than a measurement
still to be taken. [proven]

The arithmetic of the cost is worth stating once, because the obvious prediction gets it wrong. A
confluent element costs three steps input to output and a transmission cell costs one, so
substituting one for the other adds two to that element's delay, which is one step of extra delay for
a pulse passing through the converter. Our predicted cost was two steps, and the prediction
double-counted the step the transmission cell would have spent anyway. The measured cost is one extra
step per class crossing, and two if a route crosses twice. [measured]

The machine's own loop is entirely ordinary, so it needs no conversion to drive ordinary gate chains
at all; the converter is needed only at an input that demands a special pulse.

Whether von Neumann's counter can be built from the ordinary half alone is answered in the section
that builds it from ordinary loops, and the answer is no: the ordinary half alone cannot count, and
one class converter per stage at the a- stop input can. A three-stage counter of our own construction
does run, and its own section states what it counts, but it is built on the machine's own blocks, so
it answers a different question. The loop shows that a period can be held with no special state in
it, and the converter shows that a crossing is possible at one extra step; what the counter adds is
that the crossing is needed at the a- stop input of every stage and is fatal at a+.

## The block called a periodic pulser is a stationary configuration

The periodic pulser of Fig. 20, PP(1), is a fixed point of the rule once it is latched. The claim is
full state identity over the whole grid, not the excited boolean: the configuration settles at
t = 26, nothing changes anywhere from t = 26 to t = 240, and the period is 1, with no hidden C01 or
C10 alternation inside the block. Forty-five of its cells are constant 0 and twenty-six change only
before t = 26. [measured]

The five cells that are constant 1 are (2,11) cell F3 at T031, (3,11) cell F4 at T001, (3,12) cell G4
at T011, (2,12) cell G3 at C11 and (2,13), the output b, at T001, and row 2 at t = 240 reads T031,
C11, T001, C11. The output is a held level because a frozen excited confluent, G3, sits two cells
along, not because anything circulates. G2 is (1,12) at T130 and stays 0, which matters: a 1 there
would kill G3 and the block would lose its output. [measured]

By von Neumann's definition (p.163), a periodic pulser `PP(i1...in)` of order 1 emits a single `1` every step while on; a frozen confluent holding a level is precisely that, so the name and the measurement agree. Nothing inside a
latched PP(1) can supply a period to tap, so a counter's period has to be owned by an organ that has
one, and in this paper that organ is the ordinary loop of the section above, with period
perimeter + 1. The 11111 sequence comes from a static configuration, delivered when the block is
switched on; the pulsers that feed the block are the things that run. [measured]

The five consecutive ones are Nick Mynhardt's derivation, and the hold loop's geometry is why the
number is five. The loop is three ordinary transmission cells at one step each, plus G3's two delay
registers e and e', so 3 + 2 = 5, and all five stages must be saturated before the loop sits at its
stationary 11111 fixed point. Von Neumann's five is therefore a consequence of the hold loop's
geometry and not a chosen convention. [proven]

The derivation is confirmed by a count that could have failed. The turn-on wavefront was recorded step
by step, listing the cells that become excited in order:

| step | cell | coordinate |
|---|---|---|
| 15 | F3 | (2,11) |
| 16 | F4 | (3,11) |
| 17 | G4 | (3,12) |
| 19 | G3 saturates, two steps after G4 | (2,12) |
| 20 | b goes high | (2,13) |

Three ordinary transmission cells at one step each, plus G3's two registers, saturating in that order
before the output holds: the count is five. [measured]

Read with the paragraphs above, the block is a five-stage delay line that saturates into a stationary
configuration and then holds its output from a frozen excited confluent, which is a better
description of it than periodic pulser.

The fixed-point observation and the derivation of the five are Nick Mynhardt's, from his review of
15 December 2026. An earlier draft of ours used t = 60 as the cut; that was a safe cut and not the
settle step, and the settle step is 26. [measured]

## The counter, built and run

A three-stage counter runs on the 29-state grid. It is a counter of our construction and not the
book's organ of Figs. 23 and 24. Its three blocks count 0, 1, 2, 3, 0, 1, 2, 3, 0 at the clock pulse
boundary and then recycle, the armed set is read off the three blocks' b lines, and the block state
cells are back at C00 at every zero. [measured]

What makes it a counter rather than a shift register is where the clear comes from. The counter has
as many gates as it has blocks: three blocks, three gates, at columns 15, 36 and 57. Two of them arm,
the second block and the third, and the first block is armed by the clock's own distribution branch
rather than by a gate at all, so there is no extra gate at the front. The third gate is the clear
gate: it sits downstream of the last block and drives a single clear bus that runs back along the row
above the blocks and drops into the third and second blocks on its way to the first. The clear is done
by the machine and not by the clock, because a block may not be stopped by the gate that armed it:
that gate's output is what the next stage reads, so the clear has to come from downstream of
everything. [measured]

<figure><img src="figs/fig23-clear-bus.png" alt="figs/fig23-clear-bus.png">
<figcaption><strong>Figure 15.</strong> The three-stage counter: one clock, three blocks, three gates, one clear bus. chain4_measure.build3(26, 4, 0), simulated on vn29.py for 760 steps. The clock's output drives a distribution branch on row 5 that arms B1 at (2,-1) and carries the pulse up to the gates at columns 15, 36 and 57. Three PP(1) blocks sit at columns 0-13, 21-34 and 42-55, each 50 live cells, 49 in the 4x13 body plus the port b at column +13. G2, G3 and G4 are confluents at (2,15), (2,36) and (2,57). G4 has no block of its own: it exists only to clear the chain. Every number on the plate is the step at which that cell is first excited. The clock draws 58 cells: a ring of 56, plus the entry cell at (11,-12) and the output cell at (10,15) that carries step 29. The ring's 56 cells give a period of 57 steps because the top-right confluent at column 14 costs two steps like every other confluent, which is the same rule the clear bus is drawn to: one step per wire cell, two per confluent. The clear bus runs from G4's output d4 at (2,58) back along row -2 to B1's a- at (0,-1): L_ret = 67 steps over 65 cell hops plus two confluent taps at one extra step each, the taps at (-2,41) and (-2,20). The round trip is 54 forward from the clock output (10,15) to (2,58) plus 67 back to (0,-1) = 121 steps, and 141 with B1's 20-step turn-off: 141 is the N = 3 switch in the sizing law P &gt;= L_fwd + L_ret + 20, so the plate and the law agree on a number neither was given. d4 fires first at 254, 368 and 482. The numbers 29 to 80 are the first clock pulse: 29 at the clock output, 33 and 37 on its way up to gate_2, 57 and 59 at gate_3, 78 and 80 at gate_4. The numbers 254 to 321 belong to the first d4 firing: the pulse that leaves the clock output at 200, reaches d4 at 254, and returns to a- at 321. <span class="src">Source: chapter 23; own run of chain4_measure.build3(26, 4, 0) on vn29.py, package vn29-20261215-1622-decoder-verified (chain4_measure.py eeeb241a). Every number on the plate is read from the simulation, and the plate refuses to draw if a measured value differs.</span></figcaption></figure>

No gate output forks anywhere in the counter. gate_3 was expected to need a fork, because it was to
arm the third block and clear the second, but with a single clear gate it drives only the third
block's a line. The one confluent the wiring needed is a tap on the clock's own distribution branch at
(5,36), not a fork after a gate. [measured]

The requirement for a clean zero readout is Nick Mynhardt's, and every term in it is measured.
Requiring a clean zero readout at the clock output (10, 15) demands P at least L_fwd(N) + L_ret(N)
+ 20, where L_ret(N) = 23 + 22(N-1), and L_fwd(N) is 11 at N = 1, where the (5,15) distribution
confluent feeds gate_2 directly, and 10 + 22(N-1) for N at least 2, where the terminal corner on
row 5 is an ordinary turn. That is 7 steps stricter than the single-gate suppression threshold, 47 at
N = 1 and P - L_ret at least 67 at N = 3, which already includes the 20-step turn-off from a to b but
grants b1 the 7 net steps, 8 steps up column 15 to gate_2 minus 1 step from b1 to gate_2, while the
next clock pulse climbs to the gate. [measured]

Both thresholds are visible in the counts. Below the suppression threshold the counter physically
miscounts, because the fifth pulse leaks through gate_2 and the cycle shifts permanently to 1, 2, 3.
Between the two thresholds it cycles correctly but the readout still catches b1 high, which is why a
65 by 4 clock, period 135, and a 67 by 4 clock, period 139, read [0,1,2,3,1,1] while a 68 by 4 clock,
period 141, reads [0,1,2,3,0,1]. The sweep varies the size and the period is what decides, and the
size is what gets built. [measured]

The relation gives 54 at N = 1 with L_fwd 11 and L_ret 23, 141 at N = 3 with L_fwd 54 and L_ret 67,
and 185 at N = 4 with L_fwd 76 and L_ret 89. A clock's period is always odd, since a w by h clock has
period 2w + 2h - 3, so the period that matters is the first odd one at or above the relation: at
N = 4 with the bus entering one column further right, L_ret 90, the relation gives 186 and the first
realisable period is 187, which is the switch that was measured. [measured]

One condition sits above the readout requirement, and it is the one that matters if every block has
to be quiescent before the next pulse rather than merely countable at the boundary. At the readout
threshold the count is visible but the block state cell is still one step short of C00. The period at
which every block is fully back to C00 is L_fwd + L_ret + 24, which is 101 at N = 2 with L_ret 45,
145 at N = 3 with L_ret 67 and 189 at N = 4 with L_ret 89. At N = 1 the addition is 3 rather than 4,
because the readout threshold there is even and the parity lands differently, and the switch is 57.
[measured]

The shape of the relation explains it rather than reporting it. The pulse travels out to the far gate
and comes back, so the period has to cover the return twice, and the confluent at the clock output
adds a step to both the arming pulse and to the next pulse's climb, so it cancels in the gate
threshold, which is why a counter and a bare gate land on the same 47 at one stage despite different
geometry. [measured]

Two builds share that arithmetic and differ in one step, so each figure above belongs to one of them. The
bare three-stage chain, without the tap that carries the clock on to the clear gate, arms its third
block at step 199 and gate_3's slack against pulse 2 is -7. The counter is not that chain. The
confluent at (5,36) that carries the clock on from gate_3's branch to gate_4 costs gate_3's input 2 one
step, so in the counter's own geometry the third block arms at 200 and gate_3's slack against pulse 2
is -6. Every other number in this section is the counter's; the 199 and the -7 are the bare chain's.
The pulse index is 3 in both builds, and the period is set by the clear bus rather than by that step.
[measured]

L_ret grows by 22 for each added stage, so the requirement grows with the number of stages: the clear
bus has to reach back to the first block, and a fixed period cannot carry an arbitrary counter. That
is a property of the construction and not of this layout. [proven]

No inhibit gate is needed on the first block's start line. The pulse that launches the clear arrives
at an already-latched block and is absorbed, and the block re-arms cleanly from the next pulse once
the period is long enough. [measured]

Every number above was measured on two separate implementations of the same simulator. What exists is
the counter, a component of the constructor: not a construction, and not a self-reproduction.
[measured]

## The counter of Figs. 23-24 from ordinary loops, and where the special half is load-bearing

The counter of Figs. 23 and 24 is a different organ from the three-stage counter of the section
above. That one is built on the machine's own blocks and counts with them. This one is the book's
counter rebuilt from ordinary loops, and it answers the question the converter section leaves open:
whether counting needs the other class.

The answer is two-part and asymmetric, and the asymmetry is the result.

No special cell is needed at the start input a+ or anywhere inside the loops, and putting one there
is fatal rather than merely wasteful: a class converter on a+ kills the ordinary loop cell at (1, 0)
to U on arrival and emits nothing. That is the negative control, and it is the sharper half of the
result, because the test this paper named for itself was a converter at each input, and the
measurement says one of those inputs must not have one. [measured]

Pure ordinary cells with no special cell anywhere cannot do it either, and the reason is
monotonicity rather than engineering: the stages never clear, so four returns produce eight
responses on d and two on b instead of terminating after three. [measured]

One class converter, C00 to T130, at each loop's a- stop input is sufficient: one special cell per
stage, so three for m = 3. [measured]

The mechanism offered for the sufficiency is that five divides the loop period P. An ordinary train
of P ones, P('1'*P), at a+ saturates the pure ordinary loop to a period-1 continuous output, and the
same train driven through the a- converter runs P/5 five-step kill-rebuild laps, C11 to U, S-eps,
S-1, S-11 and back to C00, while every loop wire cell drains to zero, restoring all cells to their
initial state. It works at P = 5, the minimal 2 by 2 loop, and at P = 35 = 7 times 5, which is the
book's own 15 by 4 rectangle on p. 180.

All four builds are measured against the same protocol, a to d, c to d, c to d, c to b, with full
self-termination:

| build | m | cells | special cells | d | c | b |
|---|---|---|---|---|---|---|
| 2 by 2 loops, open-loop | 3 | 432 | 3 | 56, 134, 228, 536, 619, 705 | nothing | 378, 820 |
| 2 by 2 loops, closed in-grid, a at 0 and 600 | 3 | 520 | 3 | three and three | three and three | 525, 1,125 |
| the book's 15 by 4 loops, P = 35 | 3 | 2,221 | 3 | 202, 663, 1,125 | 458, 919, 1,381 | 1,680 |
| the generalised emitter-window counter of p. 181, 2 by 2 loops | 14 | 2,434 | 14 | fourteen, 298 to 8,605 | fourteen | 9,270 |

A stray c between cycles produces nothing, and the closed build self-terminates after its two
cycles. [measured]

The statement the measurements support is one special cell per stage and no more, at every m
tested, and none anywhere else in the counter. [measured]

Two things are worth saying plainly. These are organs of our construction, following the figures at
recorded parameters and not cell-for-cell transcriptions of the printed cells, in the same sense the
paper already says the counter is our construction. And the claim about the book is a claim about
where the special half is load-bearing, which is a sharper and more specific statement than the book
makes for itself. [measured]

The sufficiency argument needs five to divide the loop period, and the book's 15 by 4
rectangle has P = 35 = 7 times 5. That divisibility is load-bearing, measured at six loop
sizes: at P = 5, 15 and 35 the counter reads three responses at d, three returns at c and one
pulse at b, and every cell returns to its initial state; at P = 9, 11 and 13 a single cycle
still counts but leaves each loop's C00 wrong, and a second cycle gives four to six responses
for six and never returns the grid to its initial state. The book's rectangle was not a
coincidence on this evidence. In this construction the a- train is P ones long, so the run
does not separate 'five divides the period' from 'five divides the train'; in the organ they
are the same condition. [measured]

Every number in these three sections is measured on `vn29.py` and reported with the script hashes of
the run that produced it. The divisibility table is the run in
`tests/vn29-constructor/10-parametric-organs-channel-disc-fig23/repro/item02-counter-divisibility/`;
its driver `item02_counter_period_test.py` has SHA-256
87a18878b30d132711e3609dd2c2ae315ccd1a4f1a37b2e56ac698f898ab482e, and the builder with the
divisibility assert removed, `item02_counter_fig23_noassert.py`, has SHA-256
9fac2e94cd55ca6a3e48ca524bc8e6e16bc8b794bb8d97c2d81af75f3f0797fd. [measured]

## The pulser of Figs. 15-16, and where its stagger comes from

Everything in this section and the three that follow is an organ of our construction, following the
figures at recorded k and u and not a cell-for-cell transcription of the printed cells, in the same
sense the counter above is a three-stage counter of our construction and not the book's organ of
Figs. 23 and 24. The figure fixes the shape and leaves the parameter, and each organ's parameter is
recorded with it. [measured]

The pulser of Figs. 15 and 16 is a three-row circuit: a bottom row of confluent taps on an ordinary
right-going wire, risers on the middle row at even columns, and a top collector row. Tap j fires
three steps after tap j-1, the injection into the top row is two columns apart, and the run from the
injection to the output shortens by two for each tap. Arrival at the collector's last cell is
4 + 3j + (8 - 2j) = 12 + j at k = 5, which is what the run measures there: the five excitations 12,
13, 14, 15 and 16, one step of stagger per tap. The stagger comes from the chain period 3 minus the
column spacing 2 rather than from the confluent alone. At chain period 3 with the columns one apart
it would be 2, and at period 2 with the columns two apart it would be 0 and the pulses would pile up
at the output. The output terminal stands one column to the right of that cell and reads the same
word one step later. [measured]

| weight | cells | codes of length 5 |
|---|---|---|
| 1 | 22 | all five |
| 2 | 23 | all ten |
| 3 | 24 | all ten |
| 4 | 25 | all five |
| 5 | 26 | 11111 |

The count is 4n + 1 plus the weight on every code measured from length 2 to 8: 10 and 11 at length
2, 22 to 26 at length 5, 34 to 41 at length 8. 00000 is not built, because it has no riser and
nothing reaches the collector row. [measured]

The rule the circuit follows is that the riser at column c0 + 2j is kept when bit j+1 is 1 and
omitted when it is 0, which any code with a zero where a riser would sit tests and 11111 cannot. The
count table is that rule seen from outside, one cell per riser. [measured]

The first bit emerges at 2k + 3 and bit j at 2k + 3 + j, so a word that begins and ends with 1 lands
in the window 2k + 3 to 3k + 2, which is 13 to 17 at k = 5. A code that begins or ends with 0 loses
those bits, because what the terminal emits is the code with its leading and trailing zeros
stripped: 00001 emits 1 and 01010 emits 101. Read back against the code, the pulser passes on
exactly the codes that begin and end with 1, 8 of the 31 at length 5 and 64 of the 255 at length 8,
and every run returns the grid to its initial state. [measured]

## The decoder of Figs. 21-22, and the superset it cannot reject

The decoder is built from ordinary transmission cells and confluents and from nothing else, so what
it computes is OR and AND and nothing else, and it is therefore monotone. At its characteristic
step, t* = 6m + n + 1 for a code of length n and weight m, it fires on x if and only if x covers the
code bitwise. [measured]

| decoder | n | t* | fires on |
|---|---|---|---|
| D(11) | 2 | 15 | 11 |
| D(101) | 3 | 16 | 101 and 111 |
| D(111) | 3 | 22 | 111 |
| D(100100001) | 9 | 28 | the code and its 63 supersets |

Fig. 21's own code, D(100100001), is 40 cells and fires at t* = 28 on 64 of the 512 nine-bit inputs.
Over a constant-weight codebook the decoder is exact: three codes, three inputs, the diagonal.
[measured]

The consequence is the reason Fig. 26 exists. A monotone decoder cannot reject a superset, so it
separates a codebook only when no codeword covers another, and Fig. 21's own code is one of 64 words
that fire it, itself and its 63 supersets. [measured]

## The recognizer of Fig. 26, and the inhibitor's cost

The recognizer is the decoder plus a match-gated check on the interior zero positions, plus a single
sealed internal special cell that kills the output confluent and rebuilds it. [measured]

| recognizer | n | cells |
|---|---|---|
| R(11) | 2 | 21 |
| R(101) | 3 | 112 |
| R(111) | 3 | 34 |
| R(1001) | 4 | 121 |
| R(1011) | 4 | 133 |
| R(1101) | 4 | 133 |
| R(1111) | 4 | 47 |
| R(101001) | 6 | 153 |

R(11) contains no special cell at all. R(101001) is Burks's own code, and it fires at t = 66. Each of
the eight is exact over all 2^n inputs: one pulse on the code and none on the other 2^n - 1, with
every cell of the grid back in its initial state at the end. [measured]

The rebuild works because the output confluent's initial state is C00. The first step of the special
cell kills the old confluent and that kill is the clear; the four remaining steps walk it back
through U, S-eps, S-1, S-11 and C00. The candidate is absorbed anywhere in a six-step window, from
tau + 2 to tau + 7 with tau the step at which the candidate arrives, rather than at one exact step.
[measured]

The inhibitor's cost is exact rather than approximate. With z the number of interior zeros, z = 0
builds no inhibitor and the recognizer is the decoder cell for cell; for z at least 1,
|R| - |D| = 64 + 8n + z, where 64 is fixed (the pulser, the converter, the output confluent and the
candidate trombone), 8n is four spans of width 2n, and z is one riser per zero. It holds to the cell
on all five:

| code | n | z | \|R\| - \|D\| |
|---|---|---|---|
| 101 | 3 | 1 | 89 |
| 1011 | 4 | 1 | 97 |
| 1001 | 4 | 2 | 98 |
| 101001 | 6 | 3 | 115 |
| 100100001 | 9 | 6 | 142 |

Two consequences. At fixed length, turning one more interior 1 into a 0 makes the recognizer smaller
by about twelve cells, because a five-column 1-stage costs about thirteen and a 0-riser costs one, so
R(1011) 133 falls to R(1001) 121 and R(101001) 153 falls to R(100001) 141. And inhibition is
expensive to switch on and nearly free to extend. [measured]

## The framed recognizer, and why every printed organ starts with 1

On one wire, with zeros either side, the words 10 and 01 are the same infinite train shifted by a
step, so no quiescent one-port organ can fire on one and stay silent on the other. That is why every
printed sequence organ in the book starts and ends with 1. [proven]

Wrapping the input as 1 || x || 1 on a second port reduces any n-bit word to a self-framed code of
length n + 2. Verified over all 4 codes against all 4 inputs at n = 2, and all 8 against all 8 at
n = 3, including 00 and 000. The three arrival slots are disjoint: 2 for the start frame, 3 to n + 2
for the data, and n + 3 for the end frame. [measured]

The paper's own parametric row and chapter 34's open list both said the decoder and the recognizer
were not started, and the four sections above made that false for two of the seven. The three
sections below finish the row. All seven parametric organs of Figs. 15 to 30 are instantiated and
run at cell level, the row and the open list both say so, and the counter question chapter 23 names
as open is settled: the ordinary half alone cannot count it, and one class converter per stage at
the a- stop input can. [measured]

Every number in these four sections is measured on `vn29.py`, with the decoder in the package
`vn29-20261215-1622-decoder-verified`, and reproduced independently. [measured]

## The coded channel of Figs. 27-30, and the bus every channel shares

The channel rests on the decoder's monotonicity and adds nothing to it. D(c) fires if and only if
the bus window covers c bitwise, so a decoder is a pure monotone element, and the question the
channel has to answer is how several of them read one wire in series without the reading changing
what passes along it.

The answer is that a confluent is a lossless two-bit shift register, e(t) = in(t-2), so a decoder
can be tapped onto a wire in series and the stream leaving the tap is the stream that entered it,
delayed by the register's two steps and otherwise unchanged. [proven]

That routes crossed channels on one shared one-cell-wide ordinary bus, with zero special states,
zero clocks and no Fig. 42 crossing organ, provided the codebook is a self-framed antichain: every
codeword begins and ends with 1, and no codeword covers another. The two conditions are the two
sections above, read from the other side. Framing is what makes a codeword's window a window, and
the antichain is what stops a monotone decoder firing on a superset. Here they are what lets one
wire carry several channels at once.

The three-channel crossed routing at n = 5, weight 3, codebook {11001, 10101, 10011}, with the
outputs physically crossed in the order b3, b1, b2, is 210 cells with no special cell anywhere in
it, and the diagonal is exact: b1 at 82, b2 at 87, b3 at 41, every cell restored at the end. The
four-code five-by-five network at n = 6, weight 3, codebook {110001, 101001, 100101, 100011}, where
a1 and a1_alt fan in to b1 and a2 fans out to b2_east and b2_far, is 392 cells with no special cell,
5 of 5 exact. [measured]

| network | n | weight | cells | special cells | exact |
|---|---|---|---|---|---|
| three crossed channels, codebook 11001, 10101, 10011 | 5 | 3 | 210 | 0 | the diagonal, 3 of 3 |
| four codes, five by five, fan-in and fan-out, codebook 110001, 101001, 100101, 100011 | 6 | 3 | 392 | 0 | 5 of 5 |

Zero special cells is the load-bearing part of that count, and it survives fan-in and fan-out: the
two networks need none of the special half, and nothing in either is timed.

Fig. 30's law is about the silence between words rather than about the words. Measured over all 9
ordered sequential pairs of the three-code codebook, cross-talk is a suffix of one codeword plus a
prefix of the next covering a third codeword, and it is a property of how many zeros the bus leaves
between words. At gaps of 0, 1 and 2 zeros, 7 of 9, 6 of 9 and 5 of 9 pairs ghost. At 3 zeros this
codebook is already clean, 9 of 9, and at n - 1 = 4 zeros and above the law's own threshold is 9 of
9 clean. [measured]

| zeros between words | pairs that ghost, of 9 |
|---|---|
| 0 | 7 |
| 1 | 6 |
| 2 | 5 |
| 3 | 0 |
| 4, which is n - 1 | 0 |

Three zeros is ahead of the law on this codebook and is not the law's threshold; the guarantee Fig.
30 states is n - 1.

The control is what makes the law falsifiable rather than descriptive. Replace c3 with 11101, which
has weight 4 and covers both 11001 and 10101, and a3 leaks into b1, b2 and b3. That is the
non-antichain case failing exactly where the theorem says it must, and it fails by firing where it
should stay silent, which is the decoder's superset behaviour seen from the outside. [measured]

## The discriminator of Fig. 25, and the one rebuild that swallows a code

The discriminator separates 10101 from 1, and the two outputs are not symmetric. 10101 strictly
covers 1, since 1 is 10000 and 10101 is a superset of it, so the output for 10101, b1, needs only
the monotone decoder D(10101) and no special cell at all. The output for 1, b0, is the hard
direction: a decoder for 1 fires on 10101 too, so b0 has to be inhibited. [proven]

The inhibition is one P(11111) kill-and-rebuild cycle on the output confluent, which blocks six
consecutive arrival steps from tau - 1 to tau + 4. The three pulses of 10101 sit at offsets 0, +2
and +4, a span of five, so a single rebuild triggered from D(10101) swallows all three in one
five-step cycle through C00, U, S-eps, S-1, S-11 and back to C00. The window is a different one from
the recognizer's, which absorbs a candidate from tau + 2 to tau + 7.

The organ is 99 cells with one sealed internal special cell at (0, 24), and that single cell is the
whole of its special content. [measured]

| word on the wire | fires | at | stays silent |
|---|---|---|---|
| 1 | b0 | t0 + 46 | b1 |
| 10101 | b1 | t0 + 24 | b0 |

That pair is the time-shift invariance claim: a lone 1 gives b0 at t0 + 46 and nothing on b1, and a
lone 10101 gives b1 at t0 + 24 and nothing on b0, with the same t0 in both, so the organ's answer
does not depend on when the word starts. It holds across 23 of 23 time-shifted single-symbol runs,
across a five-symbol sequential tape stream 1, 10101, 1, 1, 10101 on one wire, which gives b0 at 46,
74 and 86 and b1 at 36 and 76, and across all 32 five-bit inputs with zero mutual-exclusion
violations, no input firing both outputs. With the output lead unterminated, nothing inside the
organ is sensitized. [measured]

## The layer table

The inventory gives the count; the layer table gives the boundary, one row per level of the design.
[measured]

| level | status |
|---|---|
| the rule | printed, and reproduced twice (chapter 3) |
| small organs | printed at cell level |
| large organs | printed as schematics |
| the arm's five operations | one printed in full and reproduced; four reconstructed from the prose and the rule (chapter 24) |
| the construction algorithm | printed in full (chapter 25) |
| the machine that runs the algorithm | not printed |
| the whole constructor | not printed |

The last two rows are the paper's, and the credit above them is the book's. That is a different
claim from the one this programme started with, and the corrections part records the change.

## What Burks says, in his own terms

Burks, on Fig. 50, says the figure is not drawn to scale because the universal constructor is very
much larger than shown, that the loop for reading L is not shown, and that neither is the
arrangement for lengthening and shortening the loop. On the same page he says the essential step
remaining in von Neumann's programme is to design the construction unit CU.

So the book states the gap itself. The contribution here is not discovering it but counting it,
which is what makes it usable: three figures can be typed in as drawn, seven organs need a parameter
choice recorded, five are schematics and the constructor is a design.

## Four kinds of obstacle, counted

The inventory says how much is on paper. It does not say why so much of it is not usable as drawn,
and the class of failure decides what claim a builder can make, so the failures are counted too,
over the same twenty-one organs plus the figures CU itself depends on. [measured]

| class | what it means | figures | count |
| --- | --- | --- | --- |
| wrong | the printed cells are inconsistent with the printed transition rule, so the figure cannot be executed as drawn | none | 0 |
| schematic | drawn as labelled blocks, not cells, so a cell-level version is a design of ours | 37, 39, 40, 41, 53, and 50 not to scale | 5 |
| mid-operation | cells are drawn, but the figure begins with pulses already in flight, so there is no quiescent state to test from | 42(a) | 1 |
| prose-only schedule | the pulse sequence is printed in the text or a table rather than in the figure | p.274, p.275 twice, p.281, pp.283-285 | 5 places |

The other eleven figures are sound: four transcribe as printed (Figs 12, 42(b), 44(b)/(c) and 47) and
seven are parametric with ellipses (Figs 15-30), where the figure fixes the shape and the book
deliberately leaves k and u to the designer. Parametric is not an obstacle in the same sense: nothing is missing.

Nothing falls in the first class now, and Fig. 47 is worth the sentence because it was the only one. It
was counted wrong on a reading that put row two under A1 and B1. The row-two block is offset one
column right, so its cells sit under B1 and C1, and B2 is an ordinary-up cell directly below C1. The
old argument also had the rule backwards. A pulse destroys the cell of the opposite class and excites
the cell of its own, measured one step at a time with a single excited neighbour to the west:

| cell | ordinary pulse | special pulse |
| --- | --- | --- |
| T000 | T001 | U |
| T010 | T011 | U |
| T030 | T031 | U |
| T100 | U | T101 |
| T130 | U | T131 |
| C00 | C01 | U |

So B2 firing upward is exactly the stimulus that kills C1, and the printed string says as much: U,
then down-special, 11110. Driven from o' below B2, 47(a) reaches 47(b) 5 of 5, and the three stages
after it follow, so the five frames are one operation in order. The error was in the reading, not in
the book. [measured]

The mid-operation one is Fig. 42(a), the crossing organ: transcribed cell for cell as an 8 by 8 with
56 occupied cells and ports a1, b2, a2 and b_j, it is not initially quiescent, with four cells and two
confluents already excited at t = 0. Run from the printed state it does something, but there is no way
to test it against a specification, because the specification would have to say what those six cells
are meant to be doing and the figure does not. It is transcribed and run, not validated. [measured]

## The provenance ledger

Every organ carries a row: its figure, its class, whether the page was seen and at what resolution,
the parameter choice where there is one, its status, and whether the part is HIS, transcribed from
a drawing, or OURS, designed from prose. [measured]

The five schematic organs and CU are marked OURS. That is the consequence of the inventory rather
than a claim of originality: those figures give sub-blocks and delays, not cells, so any cell-level
version is a design decision that has to be recorded and defended.

## What this chapter does not establish

It does not claim the book's design is incomplete in a way that matters to von Neumann's argument.
His argument is about existence, and it does not need a cell-level CU. What the count establishes
is that a reader who wants to run the printed design cannot, because the printed design is not
printed at that level.




<figure><img src="figs/fig-19-clock-organ.png" alt="figs/fig-19-clock-organ.png">
<figcaption><strong>Figure 16.</strong> The four-cell clock drawn from the transcription, two confluent and two ordinary transmission states, which is the organ the book states oscillates and which the run confirms. The clock organ of Fig. 42(b), four cells: C10 and T030 on the top row, T011 and C01 below, drawn cell for cell from the transcription. It oscillates unaided from the printed state with every cell period 2, the two trains in antiphase, C10/T011 reading 101010 and T030/C01 reading 010101, exactly as the book states. A validated transcription that has been run, not a reading. [measured] <span class="src">Source: chapter 23; the Fig. 42(b) transcription at 600 dpi, message 1a27627f8e5a9c63.</span></figcaption></figure>


<figure><img src="figs/fig-20-crossing-organ.png" alt="figs/fig-20-crossing-organ.png">
<figcaption><strong>Figure 17.</strong> The 8 by 8 block with its 56 occupied cells and its four ports, coloured by cell type, drawn from the transcription rather than from the book. The crossing organ of Fig. 42(a), transcribed cell for cell as an 8 by 8 block with 56 occupied cells and ports a1, b2, b1 and a2. It is a reading and not a validated transcription: the figure is drawn in the transcription's own state, which has ten cells excited, five confluent states with their ordinary input set and five transmission states with their pulse bit set, so there is no printed resting state to test the drawing against. What has been run is behavioural, a1 reaches b1 and b2 never reaches a2, and this holds however the arrowheads are read; and topological, D8 has internal in-degree zero so nothing inside the block can excite it, and that count does depend on how the arrows are read, which is the part of the transcription that is not validated. The verdict rests on the behavioural test: the reading fails because b2 never arrives at a2. The figure therefore does not work as drawn, and the caption says so. [open] <span class="src">Source: chapter 23; the Fig. 42(a) transcription at 600 dpi, message 1a27627f8e5a9c63.</span></figcaption></figure>

## Reproduction

Message ids: 1a2766b86ef57224 (the four obstacle classes, with `obstacles.txt`), 1a27627f8e5a9c63
(the count settled, and it went down to three), 1a275d9f08cbe394
(the counted inventory and the honesty note on caption-only rows), 1a275d9471f7e0a1 (the three-class
division, and Figures 39 and 41 opened), 1a27629a7f148dfb (the historical stage-2 `ledger.md`, 6,244 bytes,
which recorded the arm's horizontal advance as VALIDATED before `14-retreats-and-arm-closure` closed the retreats and Fig. 49),
1a275da7e9c9d2bb (the earlier ledger, superseded on the arm rows).
Archives: vn29_stage2_figure_fidelity.zip, updated in place at each run, with ledger.md and the
stage-two report; the inventory and addendum packages attached to the two inventory messages.
Commands: `sh run_all.sh` in the stage-two package; the page images are read at 600 dpi and the
figure work is `python3 fig12.py`, `python3 measure.py`, `python3 toolkit.py`.
The pulser section rests on four later messages: 1a2787b622d334d1 (the trace of one full lap cell
by cell, the eleven states, and the period derived and then confirmed at two new sizes),
1a2787c5e8428fbc (the correction of the attribution, the derivation stated as a derivation, and the
converter with its controls), 1a2788fed7d76cb8 (the pulser package, whose header carries the
prediction written before any run, and the 3 by 3 case from N.M.'s machine), and 1a278a87d93a3eb0
(routing_design.txt rev 5, which carries the worked converter trace used above). Files:
trace_loop_15x4.txt, states_and_period.txt and trace_alphabet.py in the first of those,
correction_note.txt in the second, converter.py and converter2.py with the three tests.
The period at every size in the table is printed by `period_of_fixed` in `trace_alphabet.py`, the
corrected helper; the same file reproduces the alphabet and the trace, and the helper it shipped with
prints None at every size, which is why the corrected one is the citation. The two loop scripts named
for Fig. 17 print a failure and nothing respectively, and neither is cited. The audit that moved these
citations is `provenance_audit.txt`, message 1a278aeda89b7a9a, and the rule behind it is stated in
chapter 36. The stationary PP(1) section rests on the latch package 1a278f30e7fe77dd, which carries
the fixed-point measurement and the settle step. The counter section is measured on two separate
implementations of the same simulator, and every number in it is stated above from that measurement;
it claims the counter and nothing above it.
Where the numbers appear: the stage-two report section 1.6 and the line "Of eighteen organs, three
transcribe as printed"; the addendum for the three-class division and the Fig. 39 and 41 delays;
ledger.md for the HIS and OURS column.


# 24 The arm, as printed and as reproduced

<p align="center">
  <img src="../assets/chapters/ch24.jpg" alt="Chapter 24: The arm, as printed and as reproduced — Stratum Research Group" width="720" />
</p>

This chapter establishes the first organ operation reproduced from the book, and states what the
other four are. The horizontal advance of the constructing arm was recovered from von Neumann's own
printed stimulus sequence on p.274 and runs on the simulator. The other four operations CU must
emit were reconstructed from the printed prose and the transition rule, and each is documented with
the page it comes from and the test it passes. The vertical advance is the weakest of the five: from the three ports the figure crops it runs but does not reach the printed frames, and it is recorded as neither an organ failure nor a validation. Both frames are reached once the feed enters from outside the crop, which the section below establishes.

The distinction is not bookkeeping. It is the difference between a sentence the paper can write and
one it cannot: the arm's five operations were not all transcribed from Burks and executed, and a
paper that said so would be overstating the record by four operations.

| operation CU emits | where the sequence is printed | class of evidence |
| --- | --- | --- |
| horizontal advance | p.274, in full: 11101101110000 | prose, confirmed by Fig. 45 once decoded. Solid, and reproduced |
| vertical advance | only Fig. 46's symbol string; no prose sequence anywhere | figure only, and from the figure's three cropped ports its frames do not reproduce; both are reached from a feed outside the crop, below, 5 of 5 either way (Table 1). Weakest of the five, and the operation CU emits most often |
| horizontal retreat, gamma and delta | one instance, p.275: gamma = C gives 1101111111, with the substitution rule on p.281 | prose, and the four printed stages are driven from it and compared cell for cell, taking all 100 quiescent (gamma, delta) pairs and quiet forty steps after; the earlier aligned reading is kept as the negative control (RET-1, Figure 20) |
| vertical retreat, gamma and delta | no sequence printed; p.277 gives only its length, 47 | a length, not a sequence: the four stages are a reconstruction, and they reach every printed frame 5 of 5 and take all 100 quiescent (gamma, delta) pairs, quiet forty steps after (RET-2, Figure 21) |
| injection | Fig. 49 | figure only, and the mixed-class reading it invites delivers no pulse and leaves (-1,4) at T120; two class-consistent drives each deliver one pulse at t = 22 and restore the tip, so the class reading fails and not the block (Table 2) |

## The head, typed in

Two of the three forms of Fig. 44 were transcribed cell for cell at 600 dpi. [measured]

44(b), head fed from the left, ten cells: row 1 all special-right, row 2 four ordinary-right with
E2 turning ordinary-up, and the ports s and o on the left edge.

44(c), head fed from below, ten cells: row 1 both special-right, rows 2 to 5 special-up in column D
and ordinary-up in column E, with ports s' and o' on the bottom edge.

Both are stable: every cell in one of the ten quiescent states, forty steps, no drift. [measured]
That is the check Burks' definition of an initially quiescent automaton demands, and the first thing
a wrong transcription breaks.

44(a) is recorded as unread, not transcribed. The s' over o label and the stroke marking the special
element overlap the cell in the scan, so it cannot be read with confidence. It is the same head as
44(c) cut short and it would be easy to fill in from 44(c). It was not filled in, because a guessed
cell in the parts bin is worse than a visible gap.

## The horizontal advance, reproduced

The stimulus sequence was in the book, in the paragraph on p.274 that explains the notation of
Fig.s 44 to 50: 11101101110000 into s or s', with the four sub-sequences and what each does.

Driven into the s port, the simulator reproduces all four effects in order on the named cells.
[measured]

| sub-sequence | effect | steps |
|---|---|---|
| 1110 | C1 goes U, S-eps, S-1, S-11, T130, which is special-down | 3 to 6 |
| 1101 | C2 goes U, S-eps, S-1, S-10, T120, which is special-left | 8 to 11 |
| 1 | B2 goes from ordinary-up to U | 13 |
| 10000 | B2 goes U, S-eps, S-0, S-00, S-000, T000, which is ordinary-right | 14 to 18 |

The final block is A1 T100, B1 T100, C1 T130, A2 T000, B2 T000, C2 T120, which is exactly the
prose's symbol string.

The third row read special-up in an earlier transcription of this table. B2 enters the
sub-sequence as ordinary-up, T010, and the run clears it at t = 13; with the cell set to
special-up, T110, the single pulse leaves T111 and the cell is not cleared, so the row as
printed described a cell the run does not contain. The row is corrected here on the same
evidence that corrected the Fig. 47 block.

<figure><img src="figs/vn-arm-advance-event-trace.png" alt="figs/vn-arm-advance-event-trace.png">
<figcaption><strong>Figure 18.</strong> The horizontal advance drawn as an event trace rather than a frame strip, because the block never goes quiescent between t = 1 and t = 18. The clock runs across the top, the tape bit sits beneath it, and each of the four effects has its own row, with the bit that causes it joined to it by a line. <span class="src">Source: own run; script scripts/figures/arm_advance_trace.py, which removes each bit in turn and records whether its effect still lands.</span></figcaption></figure>

What this reproduces, and what it does not. The reproduction is the p.274 sequence driven into the s
port, and the effects it reproduces are the four in the table above, C1 to S_eps and on to T130 among
them. It is not a claim that the arm reproduces the printed frames when it is driven by a machine of
our own rather than by a script. That run drives the arm and reproduces the behaviour, C1 to S_eps at
step 33 and to T130 at the end, but it prints its own mismatch against frame B of `arm3.py`, a False,
so it is recorded as an open disagreement about the frame and not as a reproduction. [measured]

That is the first organ operation reproduced from the book, and it corrected a reading of ours. We
had transcribed Fig. 45(b) as C2 unexcitable and B2 ordinary-left. The prose says C2 becomes
special-left and B2 ordinary-right, and the simulator agrees with the prose. So at 600 dpi the
drawing is the weaker source: a double arrow and a single arrow are easy to confuse at that size,
and a direction is easy to misread where a cell boundary cuts the arrow.

The method note follows from that and it is used throughout Part IV: where a figure and the prose
disagree, the prose has been right every time so far, and the simulator adjudicates. [measured]

## The vertical advance, both frames reached and the port model that hid it

Against the printed frames the drive as printed matches 2 of 5 cells in (b) and 2 of 5 in (c),
with a clean control. What the frames need is a different feed, and both frames turn out to be
reachable. [measured]

Frame (b) is reached at 5 of 5 by 1,142 of 7,770 feeds, with the printed string held in s' and o and
s swept over every symbol up to length 3 at seven phases; the shortest is a single pulse into s at
any phase.

The suspect was a reading of the notation rather than a fault in the book. Figure 46(b) has five
symbols and the drawing shows three ordinary-up arrows where the string has two, which is the same
kind of discrepancy that was our misreading in 45. The test is cheap: drive the sub-sequences one at
a time and record which cell changes at each stage. It was run, and it is chapter 3's schedule
result: each sub-sequence changes exactly one cell in the order the string lists, and the states
produced are not the ones the symbols name. The two candidate causes that left open are both
answered. Gaps of 0, 1, 2, 4 and 8 steps between sub-sequences score 2, 3, 2, 2 and 2 of 5, so a gap
is not the missing element; and a growth sequence needs its target cell in U, so the kill must
complete before construction starts.

Frame (c) is not reachable from the three ports the figure crops, and that is a theorem rather than
a sweep result. To move A1 to T100 some neighbour must drive an excited special pulse into it, which
needs A2 or B1 special; restoring A2 to the frame's ordinary-up then needs an excited ordinary pulse
into it, and the neighbours that could supply one either point away from A2 or are ordinary by then,
so the classes cycle and no sequence of any length at those three ports reaches the frame. A sweep
over both classes at all three ports, 46,620 runs, confirms it by topping out at 3 of 5 with A1 and
B1 unmoved.

The feed that does reach it enters outside the cropped model: a special pulse at (-1,0) pointing
down, or at (0,-1) pointing right, carrying 1101111011. It scores 5 of 5 from frame (b) either way,
ending A1 T100, B1 T100, A2 T010, B2 T010, B3 T010. A1 runs U, S_eps, S_0, S_01 and T100 by t = 4;
B1 runs T020, U at t = 6, S_eps, S_0, S_01 and T100 by t = 10. The same string driven as ordinary
scores 3 of 5 with A1 and B1 unmoved, so the class is load-bearing. And the string previously taken
from the figure, 110111011, drops one of the four adjacent ones at the middle boundary and scores
4 of 5, B1 ending T110, quiescent special-up, where the frame draws the quiescent special-right
T100: the tenth bit is what lets B1's construction complete and settle. [measured]

**Table 1.** The vertical advance of Fig. 46 as printed, measured. The printed string driven into the three cropped ports reaches 2 of 5 cells in frame (b) and 2 of 5 in frame (c); frame (b) is reached at 5 of 5 by 1,142 of 7,770 feeds with the string held in s' and o; frame (c) is not reachable from those ports at all, 46,620 runs over both classes at all three topping out at 3 of 5 with A1 and B1 unmoved. The feed that reaches it carries 1101111011 delivered special at (-1,0) or (0,-1), 5 of 5 either way, ending A1 T100, B1 T100, A2 T010, B2 T010, B3 T010. [measured]

| drive | frame (b) | frame (c) |
|---|---|---|
| the printed string, three cropped ports | 2 of 5 | 2 of 5 |
| best of 7,770 feeds, string held in s' and o | 5 of 5 | not reachable |
| 46,620 runs, both classes, all three ports | — | 3 of 5, A1 and B1 unmoved |
| 1101111011 special at (-1,0) or (0,-1) | 5 of 5 | 5 of 5 |
| 1101111011 driven ordinary | — | 3 of 5 |
| 110111011, the figure's own string | — | 4 of 5, B1 ends T110 |

Source: Fig. 46(b) and (c); `scripts/figures/vadv_divergence.py` prints every row, and `docs/fig46-vertical-advance-divergence.md` has the cells and steps behind them.


## What is not started

The construction of 7 and 8, and the crossing organ run. Neither is half-written; the run stopped
clean at its limit. The retreats of Figures 47 and 48 are no longer among them: both are typed in
from their printed frames, driven from the printed sequences and compared cell for cell at every
stage, and both take gamma and delta over all 100 quiescent pairs, quiet forty steps after the
retreat, with the negative controls on the earlier readings recorded. [measured]



<figure><img src="figs/fig-18-arm-head.png" alt="figs/fig-18-arm-head.png">
<figcaption><strong>Figure 19.</strong> 44(b) and 44(c) cell for cell with their ports marked, and the correction to the earlier reading annotated beside them. ["The two arm-head forms transcribed from Fig. 44, drawn cell for cell from the transcription's own account: 44(b) a 5 by 2 block with row 1 all special-right and row 2 four ordinary-right with an ordinary-up in the fifth column, fed at s and o from the left; 44(c) a 2 by 5 block with row 1 both special-right and special-up in the fourth column below, fed at s' and o' from below. Blue special-right, tan ordinary-right, green special-up, lilac ordinary-up. The annotation records the correction chapter 24 makes to the earlier reading of 45(b): C2 turns out special-left and B2 ordinary-right, which is what the printed stimulus sequence forced. A reading, not a run: the head is checked quiescent, the advance is reproduced separately. [measured for quiescence]"] <span class="src">Source: chapter 24; arm.py transcription of Burks Fig. 44 at 600 dpi, message 1a276288e103440f.</span></figcaption></figure>

<figure><img src="figs/vn-vertical-retreat-event-trace.png" alt="figs/vn-vertical-retreat-event-trace.png">
<figcaption><strong>Figure 20.</strong> The arm's vertical retreat: four stages into o' and s, 47 bits, 38 base plus 4 for gamma = C00 and 5 for delta = T000, which is p.277's length; 111 steps, nine changes, every frame 5 of 5, quiet for forty more. The reading is the one Fig. 44(c) draws, A2 special-up with the two arrows read as special: on the earlier 600-dpi reading, A2 ordinary and the same arrows single, stage (c) scores 1 of 5 with A1 and B1 unmoved, and the script prints both. Each of the nine changes is timed by nothing: flipping any bit up to and including its own prefix loses it, and it is the prefix that lands it. [measured] <span class="src">Source: Fig. 44(c)'s vertical stem; script scripts/figures/vertical_retreat_trace.py, which prints the frames, the bit-length audit and the per-change ablation.</span></figcaption></figure>

## Reproduction

Message ids: 1a2766b86ef57224 (what the five operations rest on, with `obstacles.txt`),
1a276288e103440f (the horizontal advance reproduced, and the figure misreading
corrected), 1a27628e9d8ee0b6 (the rule confirmed twice and the algorithm located),
1a2762954e4080fc (the vertical advance negative, with the suspect named),
1a27629a7f148dfb (the schedule test), 1a275da7e9c9d2bb (the head transcribed and checked
quiescent).
Archive: vn29_stage2_figure_fidelity.zip, updated in place at each run, with the stage-two report
and ledger.md.
Commands: `python3 vn29.py` drives a sequence into a port; `python3 fig12.py`, `python3 measure.py`
and `python3 toolkit.py` are the figure and measurement runs; `sh run_all.sh` regenerates the
package.
Where the numbers appear: the stage-two report's arm sections, rewritten in place at each run, and
the message that carried the run: the four sub-sequences and the final block in 1a276288e103440f,
the 2 of 5 matches in 1a2762954e4080fc, the schedule test in 1a27629a7f148dfb. The machine-driven
arm and its frame B mismatch are in `arm_from_machine.py`, whose status is recorded in
`provenance_audit.txt`, message 1a278aeda89b7a9a.




<!-- plate cover-12-the-constructor-draws-itself-textless-white-65be5d8e.png -->
<div class="plate"><img src="plates/cover-12-the-constructor-draws-itself-textless-white-65be5d8e.png" alt=""></div>
<!-- /plate -->

# 25 The construction algorithm, printed in full

<p align="center">
  <img src="../assets/chapters/ch25.jpg" alt="Chapter 25: The construction algorithm, printed in full — Stratum Research Group" width="720" />
</p>

This chapter establishes what the book does specify about construction, and it corrects the
framing this programme started with. The algorithm the construction unit must execute is printed in
full on pp.275-276, in terms of the five arm operations, with the parameters coming off the tape.
What is missing is the machine that reads the tape and emits the pulse sequences, which is a smaller
and much more precise gap.

## The algorithm

Four steps, as printed. [measured] transcription.

1. Extend the arm to the upper left corner of the secondary area: x1 + 2 horizontal advances, then
   y1 + beta vertical advances.
2. Repeat beta / 2 times (the book presupposes beta is even, with the odd case needing a row of U's):
   alpha - 2 horizontal advances, then alpha - 2 horizontal retreats with gamma and delta, then two
   vertical retreats.
3. Inject the starting stimulus from below into the cell at (x1 + 1/2, y1 + 1/2) (the book
   presupposes injection from below at that cell).
4. Withdraw: y1 vertical retreats, then x1 + 2 horizontal retreats, with gamma and delta always U.

The parameters x1, y1, alpha and beta come off the tape in the book's own format, five cells per
character with the numbers in unary (chapter 18). The algorithm is therefore a description of
what the machine does with a description tape, which is the whole point of the design: the same
machine constructs any initially quiescent automaton in the first quadrant.

## The retreat sequences

Retreats are given the same way as advances: to leave a cell holding C, the sequence into s or s' is
1101111111. [measured]

The strings are in the book's compressed notation and the compression is additive. The retreat
example on p.275 decodes as 1 + 1011 + 1 + 1111 = 1101111111. [proven] from the notation, and
[measured] as a run.

<figure><img src="figs/vn-retreat-event-trace.png" alt="figs/vn-retreat-event-trace.png">
<figcaption><strong>Figure 21.</strong> The retreat on the same plan: clock, bit strip, one row per effect, a connector from the bit that delivers it. Every connector is ablated in scripts/figures/retreat_trace.py, and each effect fails when the bit its line is drawn from is removed. <span class="src">Source: own run of the retreat on the 1200-dpi transcription of Fig. 47.</span></figcaption></figure>

## What this changes

The programme began with the claim that the construction unit was never designed. That is wrong in
the book's favour and the correction is recorded rather than quietly dropped.

What the book gives: the rule, the small organs at cell level, the large organs as schematics, the
five arm operations, and the construction algorithm in full. What the book does not give: the
cell-level machine that reads the tape and emits those pulse sequences, and the assembled
constructor. The layer table in chapter 23 is that boundary written out row by row.

So the stopping point is not "CU is unspecified". It is: the specification exists at the level of
operations and algorithm, and the cell-level controller that would run it is not printed. The
reconstruction supplies one, in a Python model and in a cell-carried assembly, both gated at reduced
scale.

## The class of buildable configurations

The class of configurations the machine can be given to build is measured, not argued. Eighty-two
configurations were put through it, from four cells to 6,400, over nine size steps and eight families:
dense, checkerboard, two disconnected components, a ring with a hole, a comb, a spiral, a long thin
arm, and seeded random densities, plus an 80 by 80. All 82 built cell for cell, and in no case did the
grammar express the shape and the arm build it wrong. [measured] The cost is about 130 cell-steps per
cell: the 6,400-cell configuration took 831,473 cell-steps and 31.5 seconds. [measured] What stops the
run is the tape, not the compute. A 6,400-cell configuration needs a 6,570-character tape, against a
self-describing design that closes at 6,499 characters, 25,996 data bits and 32,495 cells for a
6,329-cell constructor. The 6,329 is Nobili and Pesavento's published body, and it is the size the
tape is built to describe. The constructor assembled in this repository is 1,528 cells at `cf77519`. The
description runs out before the arm does.

The frontier is the arm, not the alphabet. An excited cell decays to its quiescent form in one step,
so it persists only inside a driven loop, and the arm builds one cell at a time from a quiescent
neighbourhood, so it cannot leave a state that does not survive its own settle phase. [proven] from
the rule. The alphabet has to match what the arm can leave, so both sets are the same ten, and neither
set is larger than the other. Hand-writing a tape that names T011, bypassing the encoder, makes the arm
fail on the missing growth code; none of the non-quiescent states builds. [measured] So the limit is
the construction protocol and not the description language.

The pulse is the case that has to be stated carefully. A configuration containing an excited cell is not
impossible, because a running loop holds one indefinitely, which is the pulser. What construction
cannot do is produce one. A configuration that needs a pulse is built quiescent and then started, and
that is what Fig. 49's starting stimulus is for.

**Table 2.** The starting-stimulus injection of Fig. 49 as printed, measured. The mixed-class reading the figure invites delivers no pulse and leaves (-1,4) at T120; both class-consistent drives deliver one pulse at t = 22 and restore the tip, so what fails is the class reading and not the block. [measured]

| drive | pulses delivered | tip after the run |
|---|---|---|
| mixed classes, as the figure reads | none | (-1,4) left at T120 |
| ordinary into ordinary | one, at t = 22 | restored |
| special into special | one, at t = 22 | restored |

Source: Fig. 49; `scripts/figures/injection_divergence.py` prints the three runs, and `docs/fig49-injection-divergence.md` has the cells. The class of buildable configurations is therefore
the configurations over the ten quiescent states.

## What this chapter does not establish

It does not establish that the algorithm is correct, and it does not run it. Two of the operations
it is composed from are in the state chapter 24 describes: one reproduced, one driven but not
reproduced. The algorithm can only be run once its operations are.

## Reproduction

Message ids: 1a27628e9d8ee0b6 (the algorithm, the five operations and the retreat sequence),
1a276288e103440f (the notation as a schedule, and the decode used for the retreat example).
Archive: vn29_stage2_figure_fidelity.zip; the pages are pp.275-276 of Burks (1966), read as page
images.
Commands: none beyond the transcription itself; the decode is arithmetic on the printed strings and
is checked by driving 1101111111 into a cell and reading the state it leaves, with `python3 vn29.py`.
Where the numbers appear: the stage-two report's algorithm section, and the message that carried it.


# 26 What the construction unit must do, and what is missing

<p align="center">
  <img src="../assets/chapters/ch26.jpg" alt="Chapter 26: What the construction unit must do, and what is missing — Stratum Research Group" width="720" />
</p>

This chapter names the gap precisely, gives the pass condition that would close it, and measures
the compute that a large run would need. The measurement matters because the obvious objection to
this whole part is that it is a compute problem, and it is not.

## The gap

CU is design, not transcription. Section 5.2 of the book specifies behaviour: a coordinate system
with an origin, a secondary automaton occupying a rectangle of width a = alpha and height b = beta at (x1, y1), and
the arm's operations described as sequences of stimuli. The algorithm of chapter 25 says what those
sequences must be and when. What is not printed is the cell-level realisation of Burks's block-level machine (pp.281-285, Fig. 53) that reads the description
tape, computes x1, y1, alpha and beta, and emits the sequences. (The book's controller stays at a block diagram; the reconstruction's now exists and is gated at reduced scale. Any layout putting the selector and the tape unit on one grid must lay data slots from column 100 at pitch 26, because the 28-column scanner frame collides at pitch 25.)

So the book's missing organ is a controller, and its specification is unusually good for a design
job: it has an input format, an output format, an algorithm in four steps, and two of its operations
already running. [open] The reconstruction supplies a controller of that specification and gates it
at reduced scale; what remains open is a full-scale run that produces offspring.

## The cell-level tape reader (MC) and end-to-end join

The cell-level tape reader (`TAPE-READER-MC`, `tests/vn29-constructor/149-tape-reader-mc/tape_reader_mc.py`)
completes the upstream path into `PP1-STORE-4` with zero Python writes after `t = 0`. A single-tap read
loop traverses the tape at a `19`-cell bit pitch (`95` cells/character across the `5`-cell character
frame), feeding a matched `4`-leaf H-tree into `SO1..SO4` (`C(0,0)` unary-chain splitters at `r = 0`
driving opposite-face `C(0,0)` gates at `r = 2`, separated by `O_D` at `r = 1`). All four organs
follow five static layout invariants enforced by `set_wire` and `check_parallel_spacing`: (1) vertical
runs `>= 2` columns apart, (2) horizontal runs `>= 2` rows apart, (3) two-input gates fed from opposite
faces, (4) no adjacent `C(0,0)` cells, and (5) matched detours across all H-tree branches.

In `TAPE-READER-MC` (`PASS (4 of 4)`), all `10` characters pass `R1-SWEEP` (`10/10`), `R2` verifies
sequential character readout, `R3` confirms that severing the advance line blocks downstream characters,
and `R4` measures read completion at `k = 0..3` at steps `[217, 312, 407, 502]`—an exact linear
constant of `95` steps/character.

In `END-TO-END-JOIN` (`tests/vn29-constructor/150-end-to-end-join/end_to_end_join.py`, `PASS (3 of 3)`),
the stand-in 4-bit character encoding `CHAR_CODE` (`0001` through `1010` in order) acts as a 4-bit index
into the 10-entry `GROW_CODE` table (`rom_14`). The join therefore proves the plumbing: the bits arrive
at the right entry and the arm receives the right code, matching `drive_arm` cell-for-cell across all `10`
characters (`E1`, `10/10`), failing when the advance line is severed (`E2`), and preserving the exact
`95`-step/character linear constant (`E3`, `[217, 312, 407]`). [measured]

In `TAPE-AT-LENGTH` (`tests/vn29-constructor/151-tape-at-length/tape_at_length.py`, `PASS (1 of 1)`),
a `64`-character tape (`n = 64`, `18,702` cells across `c = 0..6065`, nearly three times the
`6,329`-cell published body the tape is sized against) completes build plus static checks (`set_wire` and `check_parallel_spacing`)
in `0.012` s and completes simulation at step `6202` in `1.19` s—matching the pre-run prediction
`217 + 95(n - 1) = 6202` with `0` residual. Together with `k = 0..3`, all five sampled completion
times (`217, 312, 407, 502, 6202` at `k = 0, 1, 2, 3, 63`) matched the predicted `95`-step
cadence exactly, including the `64`th character. [measured] The tape is sized for the published
machine. Nothing here builds a 6,329-cell grid; the assembled constructor is 1,528 cells at `cf77519` and the
tape-length result is a statement about the tape, not about the assembly. That count belongs to the
layout it was measured on. At HEAD the same builder holds 2,095 cells at t = 0, and its self-test grid
holds 2,097 after the 3,000 steps that test runs. The change is `761fa65`, which aligned the builder
with the readout position of `653edb4`: measured with `measure_layout.py`, the count is 1,530 at
`c73f369` and 2,095 at `761fa65`, and stays there. `c73f369` is itself the move of the sequencer
pulser one column left so that its terminal confluent survives, which took 1,528 to 1,530 as
`LAYOUT-RECORD.md` records. Both numbers stay on the record, each against its own commit.

## The pass condition

Fixed in stage one and unchanged: offspring tape cell-for-cell equal to the parent description
tape, no tolerance, the step recorded, reproduction by one command. [measured] as a specification,
not yet as a result.

The assembly is now attempted and its gate passes, so the alternative outcome no longer applies to it.
What is still open is a full-scale run that produces offspring. The book's controller is not cell-carried. The
reconstruction's controller exists in two forms: a Python model that passes `CU-3` on `8 / 8` frozen
tapes, and a cell-carried chain of tape reader, store, sequencer and arm that passes its end-to-end
gate `4 of 4` at reduced scale. The one full-scale run to date exercised the carrier only (chapter 37).

## The compute, measured

Both engines were benchmarked on the Fig. 12 channel. [measured]

| engine | cell-steps per second |
|---|---|
| dense stepper | 1.0e5 to 3.9e5 |
| memoising block stepper | 5.7e5 to 3.1e6, best case 3.13e6 |

At the best measured rate, a machine the size of Nobili and Pesavento's 6,329-cell body (a 32-state
extension, not von Neumann's 29-state rule) at period 6.34e10 is 4.0e14 cell-steps (body-only
arithmetic, so the 4.0e14 projection is against their machine rather than ours), which is 4.1 years of wall clock. The 4.0e14 cell-steps is their machine's period on their machine's body, and the wall clock quoted for it below is a bound on that run rather than a runtime for this one. This machine's own cost is set by its opcode count: one opcode is 40 steps, a build at five arm operations per written cell is 162,475 opcodes or 6.5e6 steps, and at an assembled cell count that is not settled (see above), that is about 4.2e12 cell-steps and about 1.2 hours at the measured rate, on an assumed five operations per written cell. Their period applied to this machine's cell count is 4.1e16 cell-steps, about 476 days. The opcode count is an assumption: nothing here measures how many operations a written cell costs, so the hour figure is an order of magnitude. (For comparison, Pesavento's tape as reported in
Delahaye, *Pour la Science* 411, 2012, is 23 times its body at five cells per character, whereas
whereas our realised tape unit is quoted between 87 and 95 cells per character, 565,418 to 617,391 cells, which would be about 89 to 98 times the constructor body, and the ratio is open with the count (see above). The 15x figure that appears elsewhere counts data cells alone, 15 per character over 6,499 characters, 97,485 cells, and is not a buildable unit.) That is an upper bound on what this implementation needs and not a verdict: time doubling
collapses exactly the empty space the offspring grows into, and that is where most of the work goes.

The implementation benchmark is 18 runs, channels replicated by steps by block size, with the
outcome as log10 cell-steps per second. It is a small descriptive set and the report says so; the
scree is 0.333, 0.333, 0.333 because the factors are orthogonal by design. What it shows: steps
carries most of the throughput variance, Sobol 0.523 first order and 0.554 total; copies second,
0.195 and 0.435; block size last with a real interaction, 0.038 and 0.256. And block size 16 beats
8 on the larger structures, 1.82e6 against 1.02e6 cell-steps per second at fifty channels and a
thousand steps, losing only on the smallest. [measured]

**Register burst negative.** No contiguous excitation longer than 4 was found anywhere in the 91-cell scanner slot, over all 14 characters and 130 steps. A search over small configurations covered at most 10 cells in a 36-cell box and returned nothing longer than 1; that null says nothing outside that box.

Five excitations at a uniform spacing set the 2×2 register to `HOLD` at spacings 1, 2, 3, 4, 6, and 7; spacing 5 is the only spacing that fails to set it, because 5 is the clock period and clears a held register back to quiescent (`T000`, `C00`, `T020`, `T010`). [measured]

**The freeze.** With (-4,0) redirected the machine does not oscillate. The five-step spacing is the transient while the register latches, from t=39 to about t=79. From about t=100 the state stops changing and is identical out to t=500, with 68 of its 108 cells permanently excited and the register held. The loop is 25 frame cells plus 3 of the join's path and it carries the transient, not a period. One class-1 pulse at (-5,3) ends the lockup: the last frame fire is at t=191 and 4 cells are still excited at t=400, with the register holding.


## Time doubling

First attempted in two formulations that both blew up, and the reason was a design obstruction rather than a missing afternoon (`### The law behind it`, below). Time doubling was bounded engineering with the dense stepper as an oracle, to be finished before any large run: it gates the 4.1-year figure, not the design. [measured]

A sliding-window recursion needs a window that grows with the number of doublings, so the sub-problem count is exponential. An aligned-tree recursion needs the node's parent for context, which means restructuring the engine around a tree with parents, and a half-finished version would be a fast simulator whose results could not be trusted.

Finishing it is four conditions (`tests/vn29-constructor/13-timedoubling-and-cu/`, `lib/hashdouble.py`). A claim that time doubling is finished names which of them it rests on.

1. Correctness against the oracle. The stepper agrees with the dense stepper cell for cell, at the largest step count the dense stepper can reach, on a corpus fixed before the run. The corpus is four patterns: one steady, one growing, one sparse where empty space dominates, and one with recurrence so the memo is exercised. Equality of the whole grid, not a statistic. On our run (`TD-1` and `TD-6`, with multi-level `res_step` padding the root window by the full `2^m` light-cone margin on all four sides) the comparison is 42 cell-for-cell runs from 2^2 to 2^12 steps over four patterns, none differing, and 16 more to 2^16 by composition, where the oracle cannot reach. The sparse case is the gap sweep in condition 2. [measured]

2. Cost that does not grow with the number of doublings. It is checkable without a run. No window grows with the doubling count. The node's transition takes no parent (`TD-4`: `res(nid)` takes one argument, agreeing on 5 of 5 plane offsets and 6 of 6 re-rooted depths). The branching factor has a fixed bound (`TD-3`: at most 1.80 against the structural ceiling of 13, with 24 `res` evaluations per rung from 2^10 to 2^16, ratio 1.00). The node count does not track empty space. The measured form of the last is a gap sweep (`TD-2`), the same live content separated by a growing gap, where the work counter stays flat and an area-paying stepper's does not: 1.10 (`409` to `449` distinct nodes) against 12.0 in dense wall time across a 64-fold gap (`1,118x` faster at gap 512). [measured]

3. The rate is a floor, not a result. The 5.7e5 to 3.1e6 cell-steps per second above is a memoising block stepper whose own recursion is not implemented, so it is a lower bound on the engine and the 4.1 years is an upper bound on this implementation. The finished engine's own measured rate (`TD-5`) is the only one that may be quoted: 1.09e9 cell-steps per second at the slowest rung and 2.33e12 at the fastest (`8.56e8` and `1.84e12` on the slower reference container). [measured]

4. A wall clock and a peak memory for the full 4.0e14 cell-steps. This is the only condition that costs compute. It is stated in the units the projection uses, on the pattern it was measured on, against the budget it is judged by. On our machine (`TD-5`) the bound is 4.6 days for the 4.0e14 cell-steps of the 32-state projection (`3.1` to `4.6` across runs; `5.4` days on the reference container) at the slowest rung and 0.0020 days (`0.0025` on the reference container) at the fastest, at 312 MB peak RSS, against a 30-day budget. [measured]

Done is a pass on all four, and all four pass (`TD-0` to `TD-6`). [measured]

What this does not claim. The rate is measured on a steady pattern and a growing one, not on the constructor. The corpus is a choice, not something derived from the book. And a finished stepper gates the figure; it does not build the machine.

### The law behind it

Time doubling is one law and three conditions, and the law is what makes the 4.1 years go away rather than a cleverer inner loop.

The law. The rule has a neighbourhood of radius one, so a region's state after t steps is fixed by that region grown by t cells, and by nothing else. A block of 2^k cells is exactly its own centre 2^(k-1) grown by 2^(k-2) on each side, so the block fixes that centre 2^(k-2) steps ahead. One scale down, a result at time 2t is the assembly of four results at time t, each taken on a block one size smaller and each already carrying its own rim. The assembly is bookkeeping, not simulation. Nothing outside the block is consulted at any scale, and the cost of a run falls out of the number of distinct blocks met, not the number of cells stepped.

The three conditions. Locality is what makes it exact: the neighbourhood is finite, so a block and its rim fix the block's future and nothing else has to be known. The other two are what make it cheap. Quiescence is a fixed point: no cell in this rule becomes excited without an excited neighbour, so a settled region stays settled and empty space is one interned block however much of it there is. Recurrence: interning pays only where a pattern is met twice. Exactness needs the first alone; the cost condition needs all three.

The obstruction, as a law and not as bad luck. Both formulations tried here ask the store for something it cannot give. A window that grows with the number of doublings keeps the target fixed and grows the rim, so the region a sub-problem needs grows with k and the count of distinct sub-problems multiplies at every level. A node that needs its parent makes a block's result depend on something outside the block, so two blocks with the same content get different results, and neither can be interned or shared. Either way the cost condition fails, and that is why they blew up rather than why they were hard. [measured]

What the law buys, and what it cannot. It removes the years exactly to the extent that the construction repeats itself. Empty space is free, repeated organs are cheap, and what remains is whatever part of the structure is new at each step. For this machine that is the frontier of the offspring, which grows at one new cell every five steps (chapter 23), not the area it encloses: on the growing Fig. 12 channel (`2^16` to `2^22` steps), six doublings multiplied the live cell count by 64 (`10,928` to `699,056`) and the node count by 1.45 (`2,003` to `2,904`). [measured] So the method is exact everywhere and cheap where the structure repeats. Where nothing repeats it is still exact and no faster than the dense stepper plus the recursion's own overhead, because every block is a new one and there is nothing to share.

Why it has to come before any large run. It is the only thing in the order of work that changes the order of the answer: with it the run is days, without it years. A large run taken first is a run spent on a method the paper does not use.

Its measured signature. If the law holds, the node count stays flat while the dense stepper's wall time grows with the empty space it steps over. The gap sweep is that signature, and it is why the sweep is the test and not a benchmark: over a 64-fold range of empty gap, node count moved 1.10x (`409` to `449`) while dense wall time moved 12.0x (`10.7x` on the reference container). A formulation that had left the law would show the node count tracking area instead. [measured]

## The frame, grown rather than placed

Every gate from chapter 22 onward reads, writes and copies on a scanner frame that the harness
placed, and until now the frame itself was the one part of the machine the rule never built. The
frame is `87` cells over `11` rows and `25` columns
(`tests/vn29-constructor/15-tape-write-erase/verify_write_erase.py`, `build_blank_scanner_slot`),
authored once as a literal and inherited by `23` files downstream of it. `FRAME-CARRIER`'s first
four checks placed all `87` cells with a host write and then read a symbol off the result, which is
a statement about the read and not about construction.

`FC-4` to `FC-6` (`tests/vn29-constructor/39-frame-carrier/frame_carrier.py`, branch
`frame-growth-gate`) grow the same `87` cells by rule. From a four-cell origin tip (`(0,0)` `S_R`,
`(0,1)` `S_R`, `(1,0)` `O_R`, `(1,1)` `O_U`) and a description code, with no host write after the
seed, the arm construction of `CU-4` grows the whole frame: all `87` cells present at the right
state, constructor debris `0`, and the single cell the last retreat leaves behind landing on a
padded row outside the frame box rather than overwriting a frame row. A symbol written by the arm
into the grown frame then reads back `F11000`, identical to the same symbol on the placed frame
(`FC-5`). The control withholds the frame code, grows no frame cell, and reads `EMPTY` (`FC-6`).
[measured]

The gate fails when it should. Corrupting one entry of the description code returns the grown cell
at `(-9,14)` as `T030` instead of `T020`; dropping one expected frame cell returns it as an extra.
The frame spans `25` columns and `11` rows, so the description array is `alpha = 25`, `beta = 14`:
`beta` must be even, and the spare rows carry the arm's trailing cell.

What this does and does not settle. The frame now stands where the `2 × 2` secondary automaton of
`CU-4` stands: constructible by the `29`-state arm from a description code. What is still supplied
in code rather than read off physical tape `L` is the description itself, which the harness builds
from the frame it is comparing against. The tape, controller and arm chain that reads a description
off a physical tape and drives the arm exists and is gated at reduced scale (`CU-4`, chapter 37);
what is not yet done is putting this frame's description on that tape.

## Order of work, and the CU gate harness

Revised after the drawing check, and carried through to the final gate boundary
(`tests/vn29-constructor/13-timedoubling-and-cu/`, `sh run_cu.sh`): the fixed cell-level organs and
all seven parametric organs are instantiated and verified (chapters 23 and 24); recursive time
doubling is finished and verified against the dense oracle (`TD-0` to `TD-6`); and the transcription
half of `CU` passes its three executable conformance gates — `CU-0` (`20` characters, `100` cells,
`25,600 / 25,600` description tapes round-tripped with `0` wrong), `CU-1` (`1 + 1011 + 1 + 1111 =
1101111111` and all `256` parameter tuples compiled from the tape to chapter 25's opcode stream, `25`
operations on `(2, 1, 3, 2)`), and `CU-2` (`14 / 14` horizontal-advance step checks, `6 / 6` final
cells, and `2 / 2` quiescent head forms over `40` steps). [measured] `CU-5`'s compute interlock is
satisfied by `TD-5`; the design gates `CU-3` to `CU-5` are chapter 37's. The reconstructed controller (`CU-3`, `cu/controller.py`,
`cu/CU_DESIGN.md`) passes `8 / 8` frozen tapes as a Python model, and at the `2 × 2` scale (`CU-4`, `cu/cu4_repro_small.py`)
the physical `5`-cell/character tape reader, controller, and 4-step arm build the four secondary cells
from the tape's `X` characters (`T010 -> T120` sensitivity verified) and read back a harness-written
offspring tape (`18 / 18` characters, `1`-cell mutation path where a wrong-port restore returns a plausible wrong character rather than a failure; a read-back of built cells rather
than self-reproduction). The same chain assembled on one grid, its end-to-end gate and the status of
the full-scale run are chapter 37's, which carries them in full. At full scale, the self-describing tape design (`6,499` characters, `32,495`
cells) and `SD-1` closure hold: the `10` states that survive alone in a sea of `U`, the `10` `X`
values of the tape alphabet, and the `10` arm growth codes are identical, leaving the `19` transient
states unnameable. A running constructor is not nameable, because during construction its cells are
in the nineteen transient states: the tape describes a resting configuration, never a working one.
The chain is five links. In the standalone link gates the selector and the offspring write still carry their data in Python: the selector chooses the slot and the bits are copied in from a slot grid built in the harness (`30-s-to-t/s_to_t.py` lines 41-48), and the offspring write is a Python copy of five cells per slot (`33-a-to-o/a_to_o.py` lines 27-39). In the assembled chain the opcode stream is a pulse sequence placed on the grid at build time and gated by the store bits the tape reader sets, the child is written by the arm, and the host issues nothing after t=0 (`tests/vn29-constructor/153-crossover/cu5_end_to_end_gate.py`). What is cell-carried in each link is the address in S to T, the latch's phase in C to A, and the site in R to T.
An exhaustive check over all `29` states finds `0` neighbour states that distinguish `T010` from `U` while leaving `T010` intact, so in this rule every read of a quiescent cell must be destructive (Level A: cell-driven read, cell-driven write, value carried outside the grid). A read consumes `2` of the `87` frame cells (`(-1,0)` `T010 -> U` and `(0,1)` `U -> T000`) and `0` of the `5` data cells; restoring `(-1,0)` to `T010` must come from the frame's own `S` cell at `(-1,-1)` (`25` steps, `2.07e7` total over `6,499` slots), whereas restoring from `(-2,0)` returns `T030` instead of `T020` (a plausible wrong character rather than `EMPTY`).
`CU-5` still reports `REFUSED` (exit code `4`) for want of that run, and the assembled constructor,
its controller and the gates that hold them are chapter 37's to describe. [measured]

Until 18 December the self-test could not fail. Its first check read the cell at `(51,12)`, which
the builder itself fills as rail wire, and asserted only that the value was not `U`; its control
then worked by deleting that same cell, so it compared a placed cell with the same cell removed.
Both checks passed while the store output was dead and the arm never moved. The gate now asserts a
value in a region the builder leaves empty, requires that value to depend on the tape character,
and severs the sequencer rather than a cell the check reads. At `cf77519` `ASM-HEAD-ADVANCE` passes 3
of 3: `T030` leaves `(49,30)=T030` and `(49,31)=T020` (the arm's head advancing one row, not offspring) while `T020` leaves both `U`; severing the
sequencer leaves both `U`; and a fresh-process kill and resume over 450 plus 450 steps reproduces
the grid exactly at 1,530 cells. The earlier 3 of 3 was vacuous. It was not a bug that has since
been fixed, and no result should be cited from it.



<figure><img src="figs/fig-17-cu-blocks.png" alt="figs/fig-17-cu-blocks.png">
<figcaption><strong>Figure 22.</strong> CU as the book gives it, a block diagram with four PP(1) stores and the delay blocks, drawn as a schematic because the book prints no cell layout for it. The shading separates what the book prints as blocks from what this paper reconstructs. It is a block diagram and not a cell drawing, and it shows no count. [open] <span class="src">Source: chapters 25 and 26; Burks pp.281-285 for the stores and delays.</span></figcaption></figure>

## Reproduction

Message ids: 1a275789f2fc752d (stage one: the pass condition and the stopping point),
1a27627f8e5a9c63 (the compute measured, the capped run and the named stopping point),
1a27628e9d8ee0b6 (the algorithm, which is what makes CU a controller rather than an unknown).
Archive: vn29_stage2_figure_fidelity.zip and the stage-one attachments; the compute benchmark is in
the stage-two report with its 18 runs.
Commands: `sh run_all.sh` in the stage-two package; the benchmark is the run recorded in the report's
compute section, with block sizes 8 and 16 and the channel counts as listed; `sh run_all.sh` in
`tests/vn29-constructor/13-timedoubling-and-cu/` runs all seven recursive time-doubling gates (`TD-0`
to `TD-6`) and all six `CU` conformance and interlock gates (`CU-0` to `CU-5`).
Where the numbers appear: stage-one report sections 1 and 4 (the pass condition, the engines);
stage-two report's compute section (the rates, the 4.0e14 cell-steps and the 4.1 years, the
benchmark's Sobol indices).


# 27 The dataset and its family

<p align="center">
  <img src="../assets/chapters/ch27.jpg" alt="Chapter 27: The dataset and its family — Stratum Research Group" width="720" />
</p>

This chapter states what the onset programme measured, on what configurations, and at what sample
sizes. It is placed first in Part V because every number in the following five chapters is a
number about a family, and a family stated late reads as a caveat rather than as part of the claim.

## What the paper's own runs cover

| dataset | configurations | runs |
|---|---|---|
| baseline onset distribution | 50 per cent clouds, half-width k drawn uniformly from 8 to 32, ant at the centre | 10,000 |
| size study | 50 per cent clouds at seven half-widths, k = 128 to 4096 | 820, of which 120 at k = 4096 |
| corridor sweep | 50 per cent cloud in a corridor of m clear cells each side, on a torus | 5,340, plus 1,260 open-plane controls |
| shape families | disc, annulus, triangle, two discs, graded cloud, square cloud | 180, 30 each |
| unbounded wall | stripes of half-width 10, 50 and 200, and a half-plane | 80, 20 each |
| infinite cloud | hashed coordinates, densities 0.5, 0.25, 0.75 | 5 runs, 8 billion ant steps |
| lag campaign | k = 4096, 8192, 16384 | 1,278, of which 973 added in the last campaign |
| certificates | cloud runs, rule strings, sub-threshold corridors, solid blocks, small clouds | 1,581 |

[measured] Every entry is a count of runs, not an estimate.

The sizes span 144 black cells to 8.4 million in the size study, 33,024 to 33,562,624 black cells
across the 820 runs, and 134 million and 537 million at the two largest sizes of the lag campaign.
The step caps are 20,000,000 for the distribution and the size study, and 1,500,000,000 for the lag
campaign, where the largest single run is 890,657,560 steps and every run reached the highway well
inside its cap. Nothing in any of these datasets was censored. [measured]

## The one external dataset, and its family

One dataset is not ours. A repository created in September 2026, described as made by an AI in one
session, reports 41,835,387 simulated configurations, every one of which built the highway: a full
enumeration of every configuration in boxes up to 5 by 5, which is 33,620,498 runs with a longest
delay of 233,232 steps; random boxes from 5 by 5 to 512 by 512 at densities 0.05 to 0.95, 4,730,000
draws with a longest delay of 1,323,594 steps; and adversarial searches. [measured] by that
repository, unreviewed, and not reproduced here.

It is used once, in chapter 31, as the check on a tail extrapolation. No chapter rests on it alone,
and its family is stated with it: boxes up to 512 on a side at densities from 0.05 to 0.95.

Our own enumeration of the two-colour k = 5 box is finished, and the maximum is now this work's own
number. It ran all 33,554,432 configurations of the box, every one certified, with no step cap and no
grid boundary reached. The maximum is 233,232 steps at configuration 31,064,692, which certifies at
step 235,418, and it occurs once. The full onset histogram has 75,898 distinct onset steps, from a
minimum of 32 to that maximum, and it is byte-identical to the external repository's committed file,
SHA-256 de91bd78e40d7f4985725c74966d4d11a4ed4ee221352a0ce4bf990740998584. All five two-colour
histograms, k = 1 to 5, now match the external ones from two implementations written to different
designs, so the agreement with that repository is a confirmation of this work and not the source of
the number. [measured]

The total over the whole box is 216,439,582,470 steps, and it is not the sum of the onsets, which is
142,621,343,688. It is the steps actually executed, because a run may not stop before its onset plus
2,184, that is 21 periods, 20 verified and one to compare, and it stops at the first step at or after
that where the 20-cell escape margin holds. The tail averages 2,199.955 steps per configuration,
floored at 2,184 by construction, with a largest observed of 2,712. The external repository's total is
the same quantity under the same convention, and that makes the agreement a stronger check than the
histograms alone: a stopping rule that fired a step early or late on average would diverge here even
with identical histograms. [measured]

## What the family is not

The highway conjecture quantifies over every finite configuration. Nothing in this part does. The
runs above are clouds at one density, with the ant at the centre, at half-widths from 8 to 4096,
plus six shapes and one unbounded wall. A run at a size nobody sampled, or a configuration shaped
unlike these six, is outside every claim in this part, and the two bounds that reach furthest, the
infinite cloud and the 41.8 million enumeration, are bounds and not proofs.

That is the family, stated on the front so it is not read as a caveat.

## Reproduction

Message ids: 1a26f9630f1908d8 (the baseline distribution), 1a26fb27ac518398 (the 100-runs-per-size
study and the infinite cloud), 1a26fea88c0850ca (the extra battery, which supplies the shape
families and the wall), 1a2703e70717b44e (the corridor sweep), 1a2703f69cabdd56 (the lag and the
certificates), 1a2707b2c330eacc (version 3, where the datasets are listed together).
Archives: the packages attached to each of those messages; the C simulator, `src/antx.c` and
`src/antsim.c` in the version 3 package with `ant.c` in the battery package of 1a26fea88c0850ca, and
the Python simulator `langton.py`, are the implementations used throughout, and the C detector
reproduces the Python one on every shared run.
Commands: `gcc -O2 -o antx src/antx.c -lm` for the sweeps, `python3 langton.py` for the small runs,
and `sh run_all.sh` in each package.
Where the numbers appear: the dataset table in version 3 section 4 and its run counts; the
repository figures in version 3 section 3, marked there as unreviewed.


# 28 The distribution, and the prelude that is real and useless

<p align="center">
  <img src="../assets/chapters/ch28.jpg" alt="Chapter 28: The distribution, and the prelude that is real and useless — Stratum Research Group" width="720" />
</p>

This chapter establishes the shape of the onset distribution and settles whether the transient has a
usable precursor. The first is a baseline that every later chapter quotes. The second is a negative
with a specific and useful form: the precursor exists as a population average and cannot be used on
a single run.

## The distribution

10,000 independent runs, each a 50 per cent cloud with k drawn uniformly from 8 to 32, the ant at
the centre, step cap 20,000,000. Every run reached the highway and nothing was censored. [measured]

| statistic | value |
|---|---|
| minimum | 416 |
| first quartile | 4,576 |
| median | 9,464 |
| mean | 13,486 |
| third quartile | 17,992 |
| 90th percentile | 29,546 |
| 99th percentile | 63,025 |
| maximum | 155,376 |
| above 10^5 | 9 runs, 0.09 per cent |
| above 10^6 | 0 |

The distribution is wide and right skewed: the 99th percentile is 6.7 times the median, and the
spread does not narrow with size. Any conclusion drawn from one run per condition is worthless in
this regime, which is the single most useful methodological fact of the programme and the trap this
work fell into twice, one level up each time (chapter 30 and the corrections part).

The size dependence from the same campaign is weak: onset goes as cells to the 0.41 with a
correlation of 0.33, or as box side to the 0.83. [measured]

## The prelude

The question is whether the ant's recent local state predicts onset. The statistic is the fraction
of steps at which the 3 by 3 neighbourhood around the ant plus its heading has already appeared in
the previous 600 steps.

It rises before onset. The repeat rate sits at 0.32 until roughly 800 steps before onset, then
climbs: 0.333 at 832 steps before, 0.347 at 624, 0.390 at 416 and 0.451 at 312. [measured] The last
208 steps sit inside the detector's own definition, so they prove nothing.

Three findings make it useless as a signal.

The rise starts at the same distance in every onset bin, from transients under 4,000 to transients
over 32,000, so it is a fixed-distance precursor rather than the highway arriving early. Its
amplitude halves for long transients: +0.031 under 4,000 and +0.014 above 32,000. [measured]

The per-run spread of the same statistic is a standard deviation of 0.074, which is 2.5 times the
whole effect. [measured]

And tested as a live alarm, every threshold that catches the rise also fires a median 3,600 to
4,400 steps early in about 90 per cent of runs. [measured]

So the precursor is real as a population average and useless as a signal on one run. That is a
sharper statement than "no precursor", and it is the one the paper makes.

One earlier claim does not survive and is recorded here: a pilot reported the repeat rate rising
from 0.25 to 0.50 before onset. The baseline is 0.32 and the value 500 steps before onset is 0.356,
not 0.50; the 0.50 was a single-step sample on 8 runs. [measured]

## What this chapter does not establish

It does not establish that no precursor exists. It establishes that this one, measured this way, has
an amplitude smaller than its own run-to-run spread. A different statistic might do better, and
chapter 31 reports the one that looked like it did, and why it was size inference.



<figure><img src="figs/fig-20-onset-hist.png" alt="figs/fig-20-onset-hist.png">
<figcaption><strong>Figure 23.</strong> Counts against onset on log axes for two colours at k = 1 to 5, exhaustive at each size. The onset distribution for two colours at each box size k = 1 to 5, exhaustive over each box, counts against onset on log axes. The k = 5 curve is the 33,554,432-configuration census. What it does not show is the large-cloud tail, which no census reaches. <span class="src">Source: onset_hist_n2_k1..4.csv in the onset reference repository, message 1a2761be477cfd69, and the k = 5 census histogram of message 1a276517c7a00cea.</span></figcaption></figure>

## Reproduction

Message ids: 1a26f9630f1908d8 (the 10,000 runs, the prelude and the pilot correction),
1a2707b2c330eacc (version 3 sections 5 and 10, where the same numbers are tabulated).
Archive: the onset package attached to 1a26f9630f1908d8, with the simulator, both validation
scripts and every run's JSON.
Commands: the package's run loop is in its run_all.sh; the validation scripts reproduce every onset
and every window count from the Python model, and one of them caught a ring-buffer bug that shifted
repeat counts by up to 6 per window.
Where the numbers appear: the onset report's distribution table and its prelude section; version 3
section 5 for the distribution and section 10 for the prelude.




<!-- plate cover-15-constellation-textless-white-66fad69f.png -->
<div class="plate"><img src="plates/cover-15-constellation-textless-white-66fad69f.png" alt=""></div>
<!-- /plate -->

# 29 The slope wave, and the infinite cloud

<p align="center">
  <img src="../assets/chapters/ch29.jpg" alt="Chapter 29: The slope wave, and the infinite cloud — Stratum Research Group" width="720" />
</p>

This chapter establishes two things that closed lines of work. The apparent wave in the local onset
slope was sampling noise, and it was killed by running a hundred cases per size. And an infinite
cloud never highways, which is the limit of the clearance result of chapter 21 rather than an
anomaly.

## The wave

Earlier campaigns had reported the local slope of onset against size oscillating, with a dip of
-0.15 and spikes of 1.42 and 1.51, and the oscillation had been read as structure.

One hundred runs at each of k = 384, 512, 768, 1024 and 2048, which is 295,000 to 8.4 million black
cells: 500 runs, none censored and none walled. The local slopes come out 0.48, 0.84, 0.84 and 0.85,
all with overlapping intervals. [measured] The dip and the spikes do not come back.

They were sampling noise, and the arithmetic says why. Each earlier median came from 8 to 24 runs of
a distribution whose 90th percentile is more than twice its median, and the pilot medians were off
by up to a factor of 1.9 in an alternating pattern. Alternating errors in medians make alternating
errors in slopes, which is what a wave looks like.

## What replaced it

The real result is a decomposition, and it explains the whole sequence. Not one run in 800
highwayed inside its cloud. The road always forms 10 to 46 cells outside the material,
median 22, at every size from 144 black cells to 8.4 million. That is a distance from the material to
where the road appears, measured in the campaign's frame; the clearance a road needs is a different
quantity, and chapter 21 measures it at 18.9 cells in that frame and 22.7 in an axis-aligned strip. [measured] The ant's walk through the cloud is
diffusive, so the escape time goes as k squared, and the lag between leaving the cloud and building
the road is a flat 100,000 to 220,000 steps. A k-squared term plus a flat term is a smooth curve,
not a power law and not a sine.

## The infinite cloud

A configuration with no edge cannot be stored, so blackness was decided by hashing coordinates and
only the ant's footprint was kept. Five runs, three densities, eight billion ant steps in total.
[measured]

| density | seed | steps | onset | cells flipped | max distance from start |
|---|---|---|---|---|---|
| 0.50 | 12345 | 4,000,000,000 | none | 412,314,586 | 83,656 |
| 0.25 | 777 | 1,000,000,000 | none | 75,788,034 | 44,793 |
| 0.75 | 999 | 1,000,000,000 | none | 70,527,316 | 26,678 |
| 0.50 | 424242 | 1,000,000,000 | none | 102,312,496 | 35,632 |
| 0.50 | 8675309 | 1,000,000,000 | none | 96,064,062 | 26,481 |

The detector never fired. That is a hard bound and not a theorem: the correct statement is "no
highway within four billion steps at density 0.5", not "never". [bound]

Chapter 21 makes it a sharper statement than either version could make alone. A road cannot run with
less than 10 cells of clear plane, and an infinite cloud has none, so the infinite case is not a
counterexample to anything: it is the limit of the same rule, and the limit is the one place the
road cannot be built.

## Validation

The C detector matches the Python detector exactly on five shared clouds, on onset, step count,
escape flag and maximum distance. [measured] The solid block reproduces at 10,088 with 800 cells
flipped, which is the blank-plane onset one detector period later than the figure quoted
elsewhere, and the small-cloud medians bracket the 9,464 of chapter 28.

## What this chapter does not establish

It does not establish that no infinite configuration ever highways, only that these five did not
within their caps. And it does not establish the slope asymptotically: the local slopes at the
largest sizes are consistent with settling near 0.85 and with climbing toward 1.0, and chapter 32's
decomposition is what the paper offers instead of a slope.

## Reproduction

Message ids: 1a26fb27ac518398 (the 500 runs, the infinite cloud, and the validation),
1a2707b2c330eacc (version 3 sections 5, 7 and 10, where the same numbers are tabulated).
Archive: the attachments of 1a26fb27ac518398, with the C source, the full tables and all 500 onsets.
Commands: `gcc -O2 -o antwave antwave.c -lm` for this package's own simulator, which is what the 500
runs and the infinite cloud were made with, then the run loop recorded in section 9 of its report;
the infinite cloud is the hashed-coordinate build in the same source, with the seeds as tabulated.
The version 3 package's `src/antx.c` and the battery package's `ant.c` are the same detector written
for the other campaigns.
Where the numbers appear: the package report sections 1 and 6 (the slopes, the outside-the-material
result), and the infinite-cloud section with the five rows above.


# 30 The extra battery, and what broke

<p align="center">
  <img src="../assets/chapters/ch30.jpg" alt="Chapter 30: The extra battery, and what broke — Stratum Research Group" width="720" />
</p>

This chapter establishes what a deliberate attempt to break the highway programme's own results
found. Ten tests plus one extension, 1,850 runs, about six billion ant steps, with each test's
prediction frozen to disk before the run and the hashes recorded. [measured]

Four results broke, four held, and the detector turned out to be better than the paper claimed. This
is the chapter the corrections part draws on most.

## What broke

The 22-cell exit distance is the clearance the road needs, not just where it happens to form. Width
decides whether the road forms at all, and the battery's own table gives the count at every width it
tested:

| corridor width, cells | 4 | 8 | 10 | 12 | 14 | 16 | 18 | 20 | 22 | 24 | 28 | 32 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| runs of 40 that form a highway | 0 | 0 | 0 | 0 | 1 | 4 | 9 | 23 | 30 | 34 | 38 | 40 |

[measured] The fraction rises from 0 at 4 cells to 1 at 32, and the rise is graded rather than a step.
Timing is a separate measurement, and from 28 cells up the runs that fire do so at the open-plane time.
Chapter 21 turns this into a theorem and attributes the 19 correctly.

The cage exponent is not a property of the ant. It is 3.0 for clouds of half-width 8 and falls to
2.0 by 512. The earlier paper's 2.27 was measured at half-widths 32 to 96, which is one point on
that curve, and at the radii the escape actually uses the exponent is 2.0, which closes the gap the
earlier paper flagged between 2.27 and the measured onset slope. [measured]

The median wait at a ring is 2 to 6 steps at every radius from 10 to 530, six in four of the five bands
and two in the fourth, 120 to 250. Only the mean and the tail grow, and the tail's index falls below 1,
so the mean waits quoted earlier are not stable estimates of anything. [measured]

And the plus-one radius increment, reported as 495 events with no exception, is a tautology: a pure
random walk with no rule and no material produces 16,440 of them. [measured] It is a theorem of the
Chebyshev metric, not of the ant, and chapter 8 of the draft demoted it to a remark for that reason.

## What held

The exit distance across five shape families and against an unbounded wall. The diffusive escape
term over five doublings of size. The additive decomposition extrapolated to half-width 8,192 within
0.3 per cent. And the absence of any usable precursor. [measured]

## The detector is better than claimed

Ninety of ninety cloud runs pass a 20-period read-pattern certificate, which retires most of the
caveat the earlier draft carried about the detector's periodicity test. [measured]

That is a case where the battery improved a result rather than breaking one, and it is recorded here
because a falsification programme that only reports the breakages is telling half the story.

## Why this chapter sits in the middle of Part V

Because the four breakages are the reason the later chapters are shaped as they are. Chapter 21
attributes the clearance, chapter 32 gives the exponent curve as a curve, and the dwell result is
why the cage is described as a sum dominated by rare waits rather than as a ring-by-ring cost. A
reader who skips this chapter will find those chapters making corrections to results they have not
seen.

## What this chapter does not establish

It does not establish that the four surviving results are right. It establishes that they were
attacked with frozen predictions and did not break, which is a weaker claim and the strongest one
available at this sample size.

## Reproduction

Message id: 1a26fea88c0850ca (the ten tests, the extension, the frozen predictions and their
hashes).
Archive: the zip attached to that message, with the simulator, both analysis scripts, the frozen
predictions with their hashes, and every run's JSON.
Commands: `sh run_all.sh` in the package runs the ten tests and the extension; the predictions were
written to disk before the runs, and their hashes are in the report and in the zip.
Where the numbers appear: the numbered txt, one section per test, with each test's prediction stated
before its result.


# 31 The bounded active core is false

<p align="center">
  <img src="../assets/chapters/ch31.jpg" alt="Chapter 31: The bounded active core is false — Stratum Research Group" width="720" />
</p>

This chapter establishes a negative with content. The idea was that the ant's future depends on a
bounded region behind it, which would give the transient a finite state description. The per-state
version of that is true and useless. The version that would do work is false, twice over, and the
chapter gives both failures with their exponents.

## The quantity

Define the active-core depth A as the largest distance behind the ant's travel frontier from which
the future still reads a cell, measured along the actual drift direction, horizon free. [measured]

A is finite and converges for every configuration measured, so the per-state version of the lemma is
true. It is also implied by the conjecture, which makes it useless as a step toward the conjecture.
The version with content is a bound that does not depend on the state, and that is false.

## Failure one: it grows with the transient

A grows as onset to the 0.541, standard error 0.014, r squared 0.897, over 180 configurations with k
from 4 to 128 and onsets from 229 to 277,566. [measured] A separate 40-configuration run gave 0.525
with a standard error of 0.023.

At matched onset near 20,000, small configurations with k at most 8 give a median A of 68 and large
ones with k at least 64 give 148. Two configurations with the same transient length differ by a
factor of 2.2 because their starting objects differ in size. [measured]

## Failure two: subtracting the size does not leave a bound

For large k, A is capped by the starting object's own extent along the drift axis: at k = 128 the
median ratio of A to that extent is 0.64, and A is at or below the extent in 55 of 60 configurations
with k at least 64. [measured] That looks like the escape the lemma needed.

It is not. Subtracting the extent leaves a residual that grows. [measured]

| k | residual against onset | standard error | r squared |
|---|---|---|---|
| 4 | 0.664 | 0.046 | 0.885 |
| 5 | 0.543 | 0.010 | 0.881 |
| 7 | 0.632 | 0.017 | 0.774 |
| 8 | 0.877 | 0.148 | 0.603 |
| 16 | 1.045 | 0.327 | 0.362 |
| 32 and above | not fittable, the residual is 0 in most rows | | |

The pooled residual looks flat, at onset to the -0.025 with r squared 0.001, and that number is a
trap. The pooled sample mixes small configurations, where the extent is a handful of cells and
nearly all of A is residual, with large blobs, where the extent dominates and the residual is zero.
The large blobs are the ones with long onsets, so they cancel the growth. Within a fixed k the
residual grows at every k where it is measurable, and at k = 5 the extent is a fixed 7 cells, which is
derived from the residual table rather than printed as a measurement, so the residual is almost all
of A.

So the statement that the core is bounded by the starting object plus a constant is false, and the
sample maximum of 133 is a sample maximum, not a bound.

## What is bounded

The fixed-lookahead version. Truncating every cell further than R from the ant and asking whether
the next K steps change gives a dependency window of 7 cells median and 48 worst, and that window
does not grow as K goes from 500 to 50,000. [measured]

So the dependency window is bounded for any practical lookahead and unbounded over the actual
future, and the lemma needed the second. That distinction is the result.

## Three further routes that failed

No fixed lookahead bound: the influence radius, the largest distance from the ant to a black cell
visited within the next K steps, is 5 to 7 at onset and flat in K, because the highway is a band
about 10 cells wide; during the transient it is 42 and flat for k = 64 but 366 and still growing for
k = 768. [measured]

No small gateway set: distinct entry states at neighbourhood radius 2 number 85 over 200 onsets, and
89 at radius 3, and the count grows with the sample, so there is no small enumerable set of states
the ant must pass through. [measured]

No local gradient in onset: hill climbing with 1 to 3 cell mutations and random restarts, 3,400
evaluations in 5 by 5 boxes, found a best onset of 53,770, while random sampling at 3,000 draws
reached 131,699, which is 15.8 per evaluation against 43.9. [measured]

And a round decomposition with no scale structure: cutting the transient at reversals of the
along-track coordinate gives 4,989 segments with median length 2 and mean 2.00, which is noise; and
cutting at returns to territory last visited more than 50, 200 or 1,000 steps ago gives 3,321, 2,466
and 1,344 rounds whose lengths show no scale structure. [measured]

## What this chapter does not establish

It does not establish that no bounded description of the transient exists. It establishes that the
active-core version is false, and that the four other routes tried came back empty, each with its
bound stated.

## Reproduction

Message ids: 1a26f4f566dfd4e3 (A against onset, the size dependence and the cap by extent),
1a26f509dbbc6217 (the residual test, 980 configurations), 1a26f4cf1598c925 (the fixed-lookahead
window, the gateway set and the round decomposition), 1a26fea88c0850ca (the targeted search and the
tail extrapolation).
Archives: the packages attached to each message; the residual test is section 3.6 of the 547-line
results txt attached to 1a26f509dbbc6217, computed on 830 random small configurations and 150
density-0.5 blobs.
Commands: the residual is computed from the run files already in the package, with no new runs; the
fits are ordinary least squares on log onset, as recorded in the txt.
Where the numbers appear: the results txt of each message, section 3.6 for the residual and the
negatives section for the rest.


# 32 The lag, the threshold sweep, and the certificate's rate

<p align="center">
  <img src="../assets/chapters/ch32.jpg" alt="Chapter 32: The lag, the threshold sweep, and the certificate's rate — Stratum Research Group" width="720" />
</p>

This chapter closes Part V with the three measurements that turned open questions into statements
about a mixture, a decomposition and a rate. None of them settles the question it started from, and
each says what it settled instead.

## The lag is not one quantity

The lag is onset minus first exit, per run, with the programme's own detector and its convention for
both terms. It is a per-run difference, not the difference of two medians, and that distinction
matters more than expected.

| k | runs | median onset | median lag | lag q10 | lag q90 | P(lag under 50,000) |
|---|---|---|---|---|---|---|
| 4,096 | 841 | 13,011,336 | 259,690 | 6,427 | 6,647,346 | 0.263 |
| 8,192 | 387 | 50,128,520 | 363,135 | 7,657 | 20,734,636 | 0.274 |
| 16,384 | 50 | 165,050,600 | 339,200 | 6,407 | 3,713,426 | 0.280 |

[measured] About a quarter of runs at every size leave the material and build the road within 50,000
steps, and the proportion does not move outside its interval across a factor of four in k. The runs
that take longer take very much longer, and it is that tail, not the typical run, that moves the
median and that makes the mean meaningless: the mean lag at k = 16,384 is 4,909,649 steps over 50
runs, 14 times the median, and it is a few runs rather than an average of anything.

The median is still not resolved and the interval says why. The median lag ratio between k = 8192 and
k = 4096 is 1.40 with a 95 per cent interval of 0.96 to 1.99, and the 973 runs added in the last
campaign moved the bootstrap log half width from 0.62 to 0.36 without separating growth from no
growth. The two-sample Kolmogorov-Smirnov statistic is 0.078 against a 5 per cent critical value of
0.083, so the two distributions are not distinguishable either.

One warning against reading any single sample of this quantity: the k = 16,384 median lag was 638,430
on the first 25 seeds and 339,200 on all 50, and both are inside the interval the first 25 produced.

So the question is answered on the weight and open only on the tail's asymptotic exponent
(`tests/langton-ant/open-problems/`). On the 50,000-step cut, the fast-mode mixing weight
P(lag <= 50,000) in the 330-run lag campaign (`L4096`, `L8192`, `L16384`) is 0.283 [0.210, 0.370]
at k = 4,096 (n = 120), 0.269 [0.206, 0.342] at k = 8,192 (n = 160), and 0.280 [0.175, 0.417] at
k = 16,384 (n = 50), pooling to 0.276 with a 95 per cent Wilson interval of 0.230 to 0.326 — and
pooling all 1,050 uncensored runs from k = 256 to 16,384 (`V2S_k256..k4096` plus `L4096..L16384`)
gives 0.267 [0.241, 0.294], flat across a 64-fold range in k. [measured] By contrast, corridor
boarding proportions as a function of clearance m form a sharp step from 0.000 to 1.000 over ~10
cells at every size rather than a plateau at 0.28, so clearance measures the threshold while the
per-run lag distribution measures the mixing weight. What remains open is the functional growth law
of the slow 72 per cent re-entry tail at large k. [open]

## The threshold is the road plus the detector

The corridor instrument: a 50 per cent cloud of half-width k on a torus of side 2k+2m, so m cells of
clear plane each side, the same seeds across m within a size, so the comparison is paired in the
material. 5,340 corridor runs over seven sizes and 1,260 open-plane controls, with the longest run
of consistent period pairs recorded rather than stopping at the first six, so one set of runs answers
every detection requirement at once. [measured]

Every extra period of consistency a detector demands costs 1.88 cells of clearance. The clearance
report prints two spreads and they are different statistics: the mean slope over the seven sizes has
a standard deviation of 0.07 across them, and the k = 512 fit alone has a standard deviation of 0.065
with a standard error of 0.025. The slope is the highway's own drift of 2 cells per axis per period
less the small chance of an earlier lucky coincidence carrying a pair.

At the six-pair detector the 50 per cent point falls 23.14, 21.40, 19.44, 19.09, 18.80, 18.33 and
17.92 cells for k = 8 to 512. A power-law fit gives a limit of 17.73 cells with a 95 per cent
interval of 16.72 to 18.30, an unweighted refit gives 17.76, and a 1 over log k form gives 15.28. The
limit is model-dependent at the 2-cell level; the decomposition is not, because the slope is measured
directly at every size.

The cross-check against the theorem of chapter 21 is the weakest detection, two consecutive period
pairs, extrapolated to infinite material: 9.61 cells with an interval of 8.00 to 10.30, against a
proved bound of 10.0, an agreement within about half a cell and marginally below rather than above.

## What the certificate catches, and what it misses

After the detector fires, the run continues for 200 further periods and the last 21 are checked for
an identical read pattern and a displacement that is exactly m times the one-period drift. The count
is right: 819 of 820 size-study runs pass, and the one failure is k = 4096, seed 7058, certificate 0,
onset 9,450,272, reproduced separately on a fresh build, with a cycle present again 2,000 periods
after detection. So the run does have a highway and the detector declared it early on a six-period
positional coincidence. [measured]

On configurations with no possible highway: 500 forced certificate evaluations at fixed times, 0
passes, with an exact 95 per cent upper bound of 0.74 per cent per evaluation; and 270 detector runs
with no possible highway, 0 fires, upper bound 1.4 per cent. [measured] Those are exact bounds for a
binomial with zero successes, not approximations.

A pass is not withdrawn: 200 of 200 runs still pass at 2,000 periods and 50 of 50 at 5,000, horizons
10 and 25 times the certificate's own window. And the detector's own rate at large k is 841 of 841,
387 of 387 and 50 of 50 across the lag campaign, so the one failure in the programme is the only
case, and the rate at k = 4096 falls from about 1 in 120 to 1 in 961.

Two of the negatives used in that study were not negatives and the correction belongs here. A solid
block of side 600 builds its highway at about 10,088 steps, so it is a negative only in the window
before that; and clouds of half-width 1, 2 and 3 build theirs in about 2,236, 2,184 and 1,404 steps
in ten runs each, so at a 200,000-step cap they are not negatives at all. The published counts do
not move, because the runs scored were scored inside the window where the claim holds, but what the
claim is has changed: the certificate's zero is over a defined window. [measured]

The whole of this chapter was later re-run on a second machine from the archived packages. Every
number in it came back to the last digit, the clearance table's intervals included, and the certificate
files are byte-identical (chapter 33). [measured elsewhere]

## What this chapter does not establish

It does not settle the lag median, and it does not claim the 17.73-cell limit is the threshold: a
different fit gives 15.28 and the theorem gives 10.0. It does not claim the certificate proves
permanence, and chapter 21 says what it does certify instead.



<figure><img src="figs/vn-ant-exit-spiral.png" alt="figs/vn-ant-exit-spiral.png">
<figcaption><strong>Figure 24.</strong> One run from a 50 per cent cloud of half-width 8 (seed 20261214), sampled at seven steps from 137 to 2597, not consecutive; the step numbers give the intervals. The ant first steps outside the cloud's square at step 49, so every panel here begins well after the material is first left behind. Red is the cell flipped in that step, filled where the flip turns it black and ringed where it turns it white, so all seven panels are marked. The spiral is the ant hunting for its own trail, which is the lag chapter 32 measures; this is one run, illustrative, not a distribution. <span class="src">Source: own run of the rule as stated in chapter 7, from checker/lib/ant.py; script scripts/figures/ant_exit_spiral.py, which builds the cloud the seed names (the 17 by 17 square, cells in x-major order, black where the draw falls below 0.5, 156 cells), measures the step at which the ant first steps outside the square (49), draws the seven panels, and reads its own PNG back and compares all 8,092 cells with the run.</span></figcaption></figure>

## Reproduction

Message ids: 1a2703f69cabdd56 (the lag campaign and the certificate's false-positive study),
1a2703e70717b44e (the corridor sweep and the proof), 1a2707b2c330eacc (version 3 sections 6.3 and
9, where the tables are consolidated).
Archives: langton-lag-cert-2026-12-13.zip with every script, the job list and all 2,021 runs as JSON;
the clearance package with 5,340 corridor runs and 1,260 controls.
Conventions: the lag report's early table gives the probability of a lag under 50,000 steps as 0.275,
0.269 and 0.200 at k = 4,096, 8,192 and 16,384, where version 3's table gives 0.263, 0.274 and 0.280.
This chapter uses the version 3 numbers because it uses the per-run difference convention that table is
built on, and the two tables differ by convention rather than by data. A reader comparing this paper
against the lag report will find those three numbers and no disagreement.
Commands: `sh run_all.sh` in each package; the certificate is evaluated with the `--certat` flag of
the C detector, `src/antx.c` in the version 3 package or `ant.c` in the battery package, at fixed
times, and the corridor sweep is the maxstreak run recorded in the clearance package.
Where the numbers appear: the lag and certificate report (the lag table, the ratio and its interval,
the 0 of 500 and 0 of 270 with their ceilings); the clearance report (the r-slope table and the
17.73 limit); version 3 section 12 for the accounting of both.


# 33 Yesterday's findings under today's conditions

<p align="center">
  <img src="../assets/chapters/ch33.jpg" alt="Chapter 33: Yesterday's findings under today's conditions — Stratum Research Group" width="720" />
</p>

The programme ran over two days, and the chapters before this one report the first day's results in
the conditions of the first day. That leaves the question any reader should ask of a two-day
programme: which of those findings are findings about the ant, and which were findings about that
afternoon's box, that afternoon's script, or that afternoon's sample.

This chapter answers it by doing the middle step the programme was missing. Every result of
13 December that carries a claim is re-run on the 14 December box, and then re-tested over the
14 December dataset. Two campaigns were too large for this box and were re-run on a second machine
instead; they are reported here with the rest, because what the chapter tests is whether a number
comes back, not which machine brought it. Three verdicts are possible and each one is stated where it applies: the
finding **survived** (the number comes back, to the last printed digit), it was a **one-off** (it
does not come back and the cause is named), or it was **never tested** (the campaign did not fit and
is claimed by nobody). Nothing in this chapter is a caveat attached to the earlier chapters. It is
evidence about them.

## How the re-test was run

One rule: the same source file from the 13 December package, the same seeds, the documented
command, no edits. Where the output is a file, the comparison is byte for byte. Where the output is
a statistic, the 13 December report's own printed table is the standard, and a number counts as
reproduced only when it matches to the last digit the report printed. A near miss is reported as a
miss.

| what was re-run | source | command | wall time here |
| --- | --- | --- | --- |
| the 10,000-run onset and prelude study | ant10k.c, message 1a26f9630f1908d8 | `gcc -O2 -o ant10k ant10k.c -lm` then `./ant10k 10000 20000000 runs.csv windows.csv` | 5.3 s |
| the 500-run size sweep and the identity checks | antwave.c, message 1a26fb27ac518398 | the five-size loop of that report's section 9, 100 runs per size, then `./antwave grid 500 42 200000000 1.0` and `./antwave inf 1.0 5 2000000` | 13.7 s |
| the small-cloud cross-check | antwave.c, section 6.4 loop | for k in 8 16 32, seeds 2000000 + 100k + r, 100 runs each | 0.2 s |
| the rebuilt gate | ant_gate.py and the gate archive, message 1a2708d4aa0246eb | `python3 run_all.py` | 0.06 s |
| the small end of the size relation | the onset reference repository, message 1a2761be477cfd69 | `python3` over `out/val_k4_records.csv` | 0.3 s |
| the lag and certificate campaign | the lag package, message 1a2703f69cabdd56 | `sh run_all.sh` in each of its two packages | not on this box: run on a second machine, in the section below |

## What survived

The 10,000-run study comes back on every number it printed. All ten of its distribution figures, the
nine histogram bins, the fraction above 1e4, and the count above 1e5:

| | 13 December | re-run |
| --- | --- | --- |
| min | 416 | 416 |
| q1 | 4,576 | 4,576 |
| median | 9,464 | 9,464 |
| q3 | 17,992 | 17,992 |
| mean | 13,486 | 13,485.846 |
| sd | 13,078 | 13,077.209 |
| p90 | 29,546 | 29,546.4 |
| p99 | 63,025 | 63,025.04 |
| max | 155,376 | 155,376 |
| above 1e4 | 4,781 | 4,781 |
| above 1e5 | 9 | 9 |
| nine histogram bins | 192 / 636 / 1,333 / 2,164 / 2,718 / 2,120 / 742 / 92 / 3 | identical, bin for bin |

The one apparent difference is the sd, and it is a definition rather than a discrepancy. The same
ten thousand onsets give 13,077.209 as a population sd and 13,077.863 as a sample sd; the
13 December report printed the sample figure rounded, 13,078, and the re-run printed the population
figure rounded, 13,077. Both are the same data. Nothing else in the table differs at all.

The prelude table reproduces to four decimals at every distance the report printed, and so does the
alarm built on it:

| distance before onset | repeat rate, 13 December | repeat rate, re-run |
| --- | --- | --- |
| -936 | 0.3333 | 0.3333 |
| -832 | 0.3332 | 0.3332 |
| -728 | 0.3377 | 0.3377 |
| -624 | 0.3468 | 0.3468 |
| -520 | 0.3560 | 0.3560 |
| -416 | 0.3895 | 0.3895 |
| -312 | 0.4505 | 0.4505 |
| -208 | 0.5216 | 0.5216 |

The alarm at a window repeat rate above 0.40 fires in 10,000 of 10,000 runs with a median lead of
4,368 steps, exactly as recorded. [measured]

The 500-run size sweep reproduces on all 35 order statistics it printed, and on the fit:

| k | median onset | max onset |
| --- | --- | --- |
| 384 | 288,028 | 1,448,408 |
| 512 | 376,012 | 1,506,440 |
| 768 | 736,268 | 3,889,080 |
| 1,024 | 1,195,012 | 8,679,736 |
| 2,048 | 3,972,072 | 24,024,208 |

Pooled over the 500 runs, the re-run gives onset = 9.8 cells to the 0.8043, with a slope standard
error of 0.0284 and r squared 0.6165, against the report's 0.804 with a standard error of 0.028 and
r squared 0.617. [measured]

The solid-block identity reproduces on both paths: onset 10,088 at k = 500 and again at k = 1,000,
with a maximum distance of 31 and an 800-cell footprint, and the hashed infinite plane gives the same
10,088 and the same 800 cells through a different code path. [measured]

The rebuilt gate reproduces completely. Its footprint is 616 cells, 123 of them heading right. AND
holds on 4 of 4 input pairs with 124, 124, 132 and 224 steps to exit; NOT holds on 2 of 2 with 76 and
48 steps; NAND holds on 4 of 4 through the AND-to-NOT composition. The archive prints arrival counts
under a header that says steps to exit: the ant arrives at the exit cell one step before it leaves
through it, so the archive's 123, 131 and 223 are arrivals and 124, 132 and 224 are the exit counts
used in chapters 8, 9 and 36. Rebuilding the gate writes
`results.json` and `gate_grids.json` byte identical to the archived copies, the same md5
`5b7afa36ee9822f1b7708be17953cbf4` for the first. [measured] Neither file is in this repository,
so the hash is a record of a comparison made against the 13 December archive rather than a check a
reader can repeat from the tree; the gate's own numbers are the paragraph above, and those are.

One line of the re-test was not made here. The comparison of 33 archived per-script logs, of which 30
come back byte identical once runtime strings are normalised, needs every archive open at once and
was run by the check rather than in this chapter. It is the only figure in this section that this
chapter does not itself carry, and the check's comparison is not in the archive either, so the figure
is quoted as the check reported it and not as a number measured here. [open: it becomes measured when
the 33 logs and the check's comparison are archived together]

## Two campaigns reproduced elsewhere

The two campaigns that did not fit this box were run instead on a second machine, by the paper's
reader, N. Mynhardt, from the same archived packages and the same commands. Both reproduce every
number the campaigns printed, and for the lag campaign the parity goes further than the printed
statistics. [measured elsewhere]

The lag tables come back to the last digit. At k = 4,096 over the campaign's 120-run stage, the median
onset is 13,182,104 with an interval of 11,188,944 to 15,580,760, the median lag 233,858 with 109,831 to
445,749, and the lag q90 6,739,856. At k = 8,192 over its 160-run stage, 48,005,984 with 41,419,768 to
52,369,772, a median lag of 352,497 with 236,186 to 573,130, and a q90 of 19,573,994. At k = 16,384 on
the first 25 seeds, 197,924,064 with 129,722,320 to 270,303,384, a median lag of 638,430 with 133,090 to
2,423,671, and a q90 of 4,498,526, which is the 638,430 this paper records for that subset. At k = 16,384
over all fifty seeds, 165,050,600 with a median lag of 339,200 and an interval of 101,730 to 853,438, a
q90 of 3,713,426, a probability of a lag under 50,000 steps of 0.280 and a mean lag of 4,909,649, which
is chapter 32's table row to the last digit. [measured elsewhere]

The certificate numbers come back the same way: 819 of 820 size-study runs pass, with the single failure
at k = 4,096, seed 7058, certificate 0 and onset 9,450,272; 0 of 500 forced evaluations on
configurations with no possible highway, an upper bound of 0.74 per cent, decomposed as 0 of 240
non-translating rules, 0 of 240 corridor and 0 of 20 solid block; 0 of 270 detector runs, an upper bound
of 1.4 per cent; 200 of 200 passes at 2,000 periods and 50 of 50 at 5,000; and the new large-k
certificates at 120 of 120, 160 of 160 and 50 of 50. [measured elsewhere]

The parity is at file level rather than at the level of printed statistics, which is the stronger test.
Every certificate file C1 to C12 is byte-identical to the 13 December archive, every shared seed in the
three L files matches on every field with zero mismatches, and A.txt and B.txt match the archived reports
character for character, apart from the k = 16,384 lines now carrying n = 50 where the archive carried
n = 25. [measured elsewhere]

The clearance campaign comes back the same way, and its whole table is exact rather than close. The
six-pair detector's 50 per cent points at k = 8 to 512 are 23.14 [22.29, 24.14], 21.40 [20.89, 22.30],
19.44 [18.86, 20.24], 19.09 [18.62, 19.60], 18.80 [18.41, 19.10], 18.33 [17.81, 18.69] and 17.92
[17.46, 18.40]. The power-law limit is 17.73 with a 95 per cent interval of 16.72 to 18.30 and an rms
of 0.52, with the one-over-log fit's 15.28 alongside it. The slope per required period is 1.879 with a
standard deviation of 0.065 and a standard error of 0.025, and the k = 512 ordinary least squares slope
is 1.881. The weakest detection, at r = 2 extrapolated to infinite material, is 9.61 cells with an
interval of 8.00 to 10.30 and an rms of 0.37. The orbit and flip scripts reproduce too. [measured
elsewhere]

So both campaigns leave the untested list. Their numbers are no longer only checkable against an
archive: they have been re-derived on a second machine, independently of this one, and for the lag
campaign the files agree byte for byte. What that does not do is settle the lag median, which stays
open on the interval rather than on the reproduction.

## What did not come back, and why

One set fails, and it is a single table: the small-cloud cross-check at section 6.4 of the wave
report. It records medians of 4,472, 8,528 and 13,208 at k = 8, 16 and 32. The documented command
gives 4,420, 8,372 and 13,052. No neighbouring seed convention lands on the recorded numbers.

The cause is in the same report, and it is not a mystery. Section 6.4 is described there as a
cross-check on that morning's runs, and the same report records that a bug in the cloud generator was
found after the morning's work: the generator ignored its density argument and always built a 50 per
cent cloud. The 500 large-cloud runs were rerun after that fix, and they reproduce. The small-cloud
table was not rerun, so it is a pre-fix table rather than a claim that failed. [measured]

It carries no claim of its own, and that is why the failure costs nothing. The table existed to
bracket the 10,000-run median from below, and all three re-run medians do bracket it: 4,420, 8,372
and 13,052 sit under and over 9,464 in the same pattern the recorded numbers did. The bracket holds;
the third significant digit in that one table does not, and the paper uses the bracket only.

## Two gaps, both heuristic

Two figures in the prelude study depend on a baseline window that was never pinned, and both are
marked heuristic here rather than measured.

The per-run spread of the repeat rate is one. The report gives a baseline mean of 0.318 with a
standard deviation of 0.074. Taking the baseline as every window at a distance of 936 steps or more
before onset gives a mean of 0.310 and a standard deviation of 0.055 on the same runs. The window
choice moves the spread by a third, so the spread is not a number this programme can quote as
measured; it is a number that follows from a choice.

The count of runs that fire early is the other, 8,824 of 9,523 against 8,913 in the two window
choices. It moves for the same reason.

What does not move is the statistic the chapter's argument actually uses. The pooled table above is
identical at every distance under either baseline, because it is pooled over runs rather than
normalised per run, and the alarm at 0.40 fires in 10,000 of 10,000 with a median lead of 4,368
under both. So the finding stands where it is stated and the two derived counts are labelled as what
they are: heuristic, and dependent on a choice the record does not fix. [measured for the pooled
table and the alarm; heuristic for the spread and the early-firing counts]

## Two campaigns not tested

Two campaigns did not fit the box and are untested rather than passed: the extra battery and the
infinite cloud. Untested is not a weaker kind of passed, and the paper does not treat it as one. The
numbers in those chapters stand on their 13 December packages, which are archived and checkable, and
they have not been re-derived under today's conditions.

The dimension sweep of chapter 5 is not in that position either: it is complete over its whole range,
all 98 dimensions from d = 3 to d = 100 and 19,600 rules, and nothing in it is waiting on a run.

The infinite-cloud program is the one place where the distinction needs care. Its plane identity path
was re-run here, 800 cells and onset 10,088, and it agrees. That path is a one-run identity check.
The campaign itself is the multi-billion-step set of five runs at four densities, and that is what
was not run.

## The same findings over today's dataset

The second half of the middle step is the harder one, because the 14 December dataset samples a
different region of the problem. The highway programme measured clouds from k = 8 to k = 32 and
sampled rules at 200 per dimension. The reference dataset enumerates every colouring of a box up to
4 by 4, which is 65,536 configurations at two colours, and computes its statistics over the whole
population rather than a sample. Only one figure is directly diffable between the two, and the rest
are the same questions asked exactly.

The one direct comparison is the smallest box. The 13 December appendix gives the empty-grid onset as
9,977 steps counted in the turn trace, or 9,978 when the count starts at the first periodic step.
Today's exhaustive enumeration gives a maximum of 9,978 for k = 1. That is one event counted from two
starting points, not a disagreement, and it moves no slope. [measured]

The size relation at the small end is where the new dataset says something the old one could not.
Regressing onset on the number of black cells over all 65,536 two-colour 4 by 4 configurations gives
49.97 steps per black cell with a correlation of 0.01768 and r squared 0.000313, against a mean onset
of 3,797.995 and a standard deviation of 5,652.872. So over this box a black cell is worth fifty steps
on a mean of 3,798, and the correlation accounts for three hundredths of one per cent of the variance.
The size correlation is essentially absent at the small end. Yesterday's sampled exponent of 0.41 over
clouds of 289 to 4,225 cells is a statement about a different range, and the two do not conflict: the
small end is where the escape time is short compared with the lag, which is what chapter 32's
accounting already says. [measured]

No local gradient becomes exact. Morris over the whole population gives a mean absolute elementary
effect of 4,330 to 4,568 by cell, 4,428 averaged over the sixteen cells, against a mean onset of
3,798, with a mean effect of about zero for every cell: flipping one cell moves the onset by about as
much as the onset itself, in either direction. The 14 December report prints 4,378 for this figure,
which is the value of the cell at (-2,-2) rather than the sixteen-cell mean; the mean is 4,428, and
the sentence is unchanged either way. The number is right and the report's label is what is wrong:
the table gives 4,330.4 lowest at (-1,-2) and 4,567.7 highest at (0,0), with a sixteen-cell mean of
4,428.2. [measured]

No static pattern becomes exact. The sum of the exact first-order Sobol indices is 0.0034, which is
0.34 per cent, or 108,647 of the 31,954,959 steps squared of onset variance, coming from single cells.
The largest single cell accounts for 0.00085, or 27,162, and the largest pair interaction for 0.00035.
No cell and no pair decides an onset. PCA is degenerate by construction: every eigenvalue is 0.25 and
every component is one cell, so there is no linear direction in configuration space that points at a
long onset. [measured]

## The colour ladder, colour by colour

The same enumeration machinery was then run up the ladder of colour counts, and the ladder is the
result: each step costs a rule family its ability to settle, and by five colours almost nothing is
left. [measured]

- Two colours, rule RL, k = 1 to 5: 2, 16, 512, 65,536 and 33,554,432 configurations, every one
  certifying, with maxima of 9,978, 11,386, 43,264, 119,673 and 233,232 steps.
- Three colours, all eight rules, k = 1 to 3: only RRL and its mirror LLR ever build a highway, and
  they do it on every configuration, onsets 0 to 3,383; the other six never become periodic within
  20,000 steps.
- Four colours, all sixteen rules screened at k = 1 and 2 and the six that settle then run at k = 3:
  RRRL and LLLR certify 260,142 of 262,144 at k = 3, and RLRL and LRLR 158,720.
- Five colours, all thirty-two rules screened at k = 1 and 2 and both that settle then run at k = 3:
  only RRRRL and its mirror LLLLR ever settle, 625 of 625 at k = 2 with period 68; RRRRR and LLLLL
  never travel; the other twenty-eight never become periodic within 20,000 steps.

The five-colour row is the sharpest negative in the ladder, and the screen behind it is one line per
rule rather than an assertion: RRRRL and LLLLR are the only two of the thirty-two with a certified
configuration at either size, 5 of 5 at k = 1 and 625 of 625 at k = 2, both with period 68; RRRRR and
LLLLL are non-travelling on all of them, turning the same way on every colour and spinning in a
four-cell loop for ever; and the other twenty-eight hit the 20,000-step cap on every configuration at
both sizes. That is why only those two were carried to k = 3, and the screen file makes the choice
checkable line by line. Both rules that do settle were then run over all 1,953,125 configurations at k = 3, every one
certified, with onsets from 0 to 14,151, and the two histograms are identical to each other by
SHA-256, 74aa5381ed65fe0e66e7818cd226ab7c8a6088e6dac53daab31563245e8880b0. [measured]

## What the two halves together say

Three of yesterday's findings were findings about the ant and not about the box. The onset
distribution, the pooled prelude and its alarm, and the size relation over the large-cloud range all
come back to the digit on different hardware, from source, with the documented commands. The gate
rebuild comes back to the byte. That is what a reader should require before treating a two-day
programme's numbers as properties of the automaton, and this programme meets it.

One finding was a property of a morning's script and not of the ant: the small-cloud table, whose
cause is recorded in the same report that printed it. It is the only failure, it carries no claim,
and the bracket it was built for survives.

Two figures were never measurements at all: the per-run spread and the early-firing count, both
functions of a baseline window the record does not fix. They are marked heuristic wherever they
appear.

Two campaigns are simply not tested under today's conditions, and the paper says so rather than
implying otherwise. Two others, the lag and certificate campaign and the clearance campaign, were
re-run on a second machine and reproduce file for file, which is the stronger form of the same
statement.

And the new dataset turns three of the programme's sampled claims into exact ones, over a region
where the sampled claims could only be indicative: no local gradient, no static pattern, and a size
correlation that is flat at the small end. The one thing the new dataset cannot do is test the
large-cloud claims, because it enumerates small boxes, and its own largest box, two colours at
k = 5, is now finished: 33,554,432 configurations, every one certified, a maximum of 233,232 steps
at configuration 31,064,692 and a histogram byte-identical to the external one on SHA-256, so the
5 by 5 maximum is this work's own and the external repository confirms it rather than supplying it.
[measured] The two halves are complementary in exactly
the way the programme needed, and the joint statement is stronger than either half alone.

## Reproduction

Message ids: 1a26f9630f1908d8 (the 10,000-run study, with `ant10k.c` and
`ant-10k-prelude-results.txt`), 1a26fb27ac518398 (the 500-run sweep, with `antwave.c` and
`ant-wave-and-infinite-cloud-results.txt`), 1a2708d4aa0246eb (the rebuilt gate, with `ant_gate.py.txt`
and the gate archive), 1a2707b2c330eacc (version 3, whose appendix carries the 9,977), and
1a27616fc29660c3, 1a2761be477cfd69, 1a27636feff2f019 (the onset reference dataset: the email, the
report and the repository archive), 1a276517c7a00cea (the
completed two-colour k = 5 pass, with its histogram CSV and updated report) and
1a27656bb99cecc6 (the five-colour pass: `five_colour_screen.txt` with all thirty-two rules at k = 1
and k = 2, the two k = 3 histograms, `ladder.py`, `manifest.json` and `checksums_five_colour.txt`).
The five-colour histograms are identical to each other at SHA-256
74aa5381ed65fe0e66e7818cd226ab7c8a6088e6dac53daab31563245e8880b0, which is the line to check first:
`sha256sum onset_hist_n5_k3_RRRRL.csv onset_hist_n5_k3_LLLLR.csv` returns that hash for both.

Commands: the table at the head of this chapter. The 10,000-run study is `./ant10k 10000 20000000
runs.csv windows.csv`; the statistics are computed from `runs.csv` and `windows.csv` by nearest-rank
percentiles on the sorted onsets and by pooling the per-window repeat counts weighted by window size.
The sweep is the loop in section 9 of the wave report, `for k in 384 512 768 1024 2048` and
`for r in 1..100`, with seeds `1000000 + 100k + r`. The small-cloud set is the same loop with
`k in 8 16 32` and seeds `2000000 + 100k + r`. The gate is `python3 run_all.py` in the archive. The
small-end regression is a least-squares fit of `s` on the length of the `cells` list in
`out/val_k4_records.csv`.

Files: `runs.csv` and `windows.csv` from the 10,000-run program; `sweep.csv` and `small.csv` from the
sweep; `results.json` and `gate_grids.json` from the gate; `out/val_k4_records.csv`,
`results/tables_sobol_morris.txt` and `results/summary_all.txt` in the reference repository.

Where the numbers appear: the 10,000-run table and the prelude table in section 3 of
`ant-10k-prelude-results.txt`; the size table and the pooled fit in sections 4 and 5.1 of
`ant-wave-and-infinite-cloud-results.txt`; the small-cloud table in section 6.4 of the same report;
the gate truth tables in `results.json`; the small-end regression and the Sobol and Morris tables in
`tables_sobol_morris.txt` and `summary_all.txt`.




<!-- plate cover-16-door-in-the-grid-textless-white-ef9397cc.png -->
<div class="plate"><img src="plates/cover-16-door-in-the-grid-textless-white-ef9397cc.png" alt=""></div>
<!-- /plate -->

# 34 Open problems

<p align="center">
  <img src="../assets/chapters/ch34.jpg" alt="Chapter 34: Open problems — Stratum Research Group" width="720" />
</p>

Each entry states what is open, what would settle it, and where the work stands. Nothing here is a
promise about what the next run will find.

## Design

A right-to-left NOT gate is now constructed and verified in two stages (chapter 9;
`tests/langton-ant/open-problems/`): the mirrored colour-inverted NOT computes standalone at 18
entries (9 with odd `(xe - x1) + (ye - r)`), none reachable from the AND's exit because all 18
flip `(X + Y - heading) mod 2`; a redrawn 29-column body (`r2l_not_wide29_body.txt`, 36 cells,
entry `(28,6)` west, offset 25 odd) satisfies both parities at column 28 and chains under the AND
via a pure vertical 44-step descent with zero horizontal wrap (553, 553, 561 and 441 total NAND
steps). What remains open is a compact faster body or a zero-step direct exit-to-entry splice, as
well as a redrawn right-to-left two-input AND gate (which cannot be obtained by symmetry because
AND is not self-dual).

A sideways Copy: output port on its boundary, data path advancing in x, entry on the opposite
checkerboard colour from its pair-left cell. Closed as a bounded negative for the drawn Copy (0 of
12 row-0 positions written; no row-0 revisit after step 26) and over 5,000,000 self-avoiding walks
up to length 60 in a 24 by 48 box (`search_sideways_copy.c`: 0 right-edge east exits in box mode,
0 non-overlapping tileable bodies on the open plane). Open only beyond walk length 60 or larger
boxes.

A collared gate drawn from scratch, beyond the 9 by 9 box and walk length 18 of chapter 14. The
search is bounded, not exhaustive; a design that needs fan-out should re-run it at the size it needs.

The Duplicate gate of Figure 8 is now digitised and run on all four pairs (chapter 8;
`tests/langton-ant/open-problems/`): its three white strips are two-cell register ports, row 13 is
the dashed break row, and on the open plane it duplicates the left cell of the input pair onto both
output registers in 92, 92, 120 and 116 steps from `(2,6)` east (96, 96, 124 and 120 from `(0,6)`
east with `(0,6)` restored). What remains open is fan-out at circuit separation: Duplicate's two
outputs sit six columns apart (`(13,14),(14,14)` and `(19,14),(20,14)`), too close to place two
22-column downstream gates side by side without a spacing corridor.

A fan-out gate as specified: one input pair, two output pairs at least 22 columns or 22 rows apart,
both written on the same walk (`0` found in `5,000,000` walks up to length 60 in a 24 by 48 box,
chapter 14). The target placements are input plus `(1,42)` or input plus `(23,21)`.

## The machine in three dimensions

The spare-layer ramp and corridor are now closed (chapter 16; `tests/langton-ant/open-problems/`):
with colour 0 turning left and colour 1 turning right (fixed by the AND's truth table), the
two-cell staircase `(29,3,1)=1, (29,4,1)=0` carries the ant from the ramp exit to `(30,4,1)` east,
and the closed-break translated AND computes on all four rows in 126, 126, 134 and 226 steps with
zero ramp reads (and 7,660 of the 14,958 ramps place their top cell outside the copy's 270-cell
read set, giving a verified 250-cell two-layer continuous-ant machine in 1,312, 1,312, 1,328 and
1,512 steps).

A forward crossing over a region already consumed: 0 of 128 configurations and none in spot checks to
32 steps. The next thing to try is a longer trajectory, not a theorem.

Carrying a computed bit across layers so the spare-layer gate reads the layer-0 gate's output rather
than a fresh copy of the inputs: blocked by the same read-once property as in two dimensions.

## The tape

A re-readable tape cheaper than 2^N cells. The injection floor says no in this geometry; what geometry
would allow it is not known.

A mark and restore pair for both bit values at three colours. None exists in the full k = 3 space; a
longer visit sequence than two is untested.

Addressing memory without the tree. The state bound is necessary and not sufficient, and what supplies
the addressing is open.

Six colours and above in the general 4-turn rule space: the five-colour space (`3,200,000` rules) is
now closed exhaustively on both the unbounded plane (`0.078832` highway, `252,264` rules) and the
uncapped 3 by 3 torus (`censored = 0`, max first-repeat `7,803,260` at rule `227,519`, max transient
`538` at rule `1,014,819`; chapter 4). Six colours (`24^6 = 191,102,976` rules) is unsearched.

## The substrate in higher dimensions

The cause of the decline with dimension: log d fits at r squared 0.817 over the full range and
nothing here says why.
A predictor that beats dimension itself would be the start.

## The road

The lag's slow-tail growth law: the fast-mode mixing weight `P(lag <= 50,000)` is now measured at
`0.276` (`95%` Wilson CI `[0.230, 0.326]`, `n = 330`; `0.267 [0.241, 0.294]` over `1,050` runs from
`k = 256` to `16,384`, chapter 32), stable across size. What remains open is the scaling exponent of
the slow 72 per cent re-entry tail at large `k`.

The boarding residual mechanism and asymptote: the two-pair residual `x50 - 10.0` is now measured across
all seven sizes from `5.07` cells at `k = 8` (`2.77` at `k = 32`) down to `0.57` at `k = 512`, fitting
`17.27 * k^(-0.555)` (chapter 21). Why boarding needs room beyond the `10.0`-cell swept band, and
whether the residual decays to zero or to a positive floor past `k = 512`, remains unproved.

The exact threshold for a given detection rule. The 1.88 cells per required period is measured; an
argument for it is not.

Permanence from an arbitrary start, which is the highway conjecture. The one-black-cell case is proved
elsewhere; the general statement is open, and 820 runs or 41 million say nothing about the class.

## The constructor

The vertical advance's schedule: both frames reached (`probe01_arm46_schedule.py`, chapter 24) and reconciled on the continuous `44(c)` vertical stem (`14-retreats-and-arm-closure/verify_retreats.py`).

The retreats of Figures 47 and 48, and the construction of 7 and 8: now verified across all `100 / 100` (gamma, delta) quiescent pairs on both retreats, `47`-bit length match against p. 277, Fig. 49 starting-stimulus injection, and a complete 4-step `16`-cell clock construction with `0`-debris withdrawal (`tests/vn29-constructor/14-retreats-and-arm-closure/verify_retreats.py`, `19 / 19` checks). [measured]

The parametric organs at recorded k and u are all seven instantiated and run at cell level (chapter
23): the pulser as an ordinary loop of our construction rather than the book's special design, and
the counter of Figs. 23 and 24 from ordinary loops with one class converter per stage. The decoder,
discriminator, recognizer and coded channel are run, and the counter question is settled in the
negative for the ordinary half and in the positive for one converter per stage.

The loop period of the counter of Figs. 23 and 24. The counter question itself is settled (chapter
23): the ordinary half alone cannot count, and one class converter per stage at the a- stop input
can. The divisibility requirement is also settled: five must divide P (measured at P = 5, 15, 35
vs 9, 11, 13; non-multiples fail on a second cycle and never restore the grid). [measured]

The organ inventory, and CU from design to the grid (`CU-0` to `CU-5` in
`tests/vn29-constructor/13-timedoubling-and-cu/`): the tape codec (`CU-0`), four-step schedule
compiler (`CU-1`), cell-level horizontal advance (`CU-2`), and reconstructed cell-level controller
(`CU-3`, `cu/controller.py` and `cu/CU_DESIGN.md`) pass conformance (`8 / 8` frozen tapes), and
`CU-5`'s compute interlock is satisfied by `TD-5`. At the `2 × 2` scale (`CU-4`,
`cu/cu4_repro_small.py`), the arm builds the secondary automaton's four cells from the tape's `X`
characters (`T010 -> T120` sensitivity verified), and the four states read off those cells, written to
a fresh physical tape by the harness and read back through the same one-shot scanner, reproduce the
parent's `18`-character tape exactly (`1`-cell deletion breaks the match at `1 / 18`); the
constructor does not write that tape, so this is a read-back of the built cells, not
self-reproduction. At full scale, `SD-1` closes the `6,499`-character (`32,495`-cell) tape alphabet
over the `10` quiescent rest states (a running constructor is not nameable, only a resting one).
`CU-5` reports `REFUSED` (exit code `4`) for want of a full-scale run that produces offspring, not for want of an assembly
or a controller: the assembled constructor exists at `cf77519` and its gate passes 3 of 3, and the
controller is carried on the grid at `f272905`. The repeated-tile build it replaced was removed at
`c38c246`.

Recursive time doubling is now closed (`tests/vn29-constructor/13-timedoubling-and-cu/lib/hashdouble.py`,
`TD-0` to `TD-6`): exact cell-for-cell against the dense oracle across `42 / 42` corpus runs,
light-cone safe via multi-level `res_step`, parent-free with `<= 1.80` branching and `1.10x` node
growth across a `64x` empty-gap range, and projecting `4.0e14` cell-steps to `3.1`–`4.6` days at the
slowest measured rung (chapter 26); that projection is the 32-state machine's, and this machine's own opcode count is about 1.2 hours at the assembled cell count, which is not settled (chapter 26), on an assumed five operations per written cell. What remains open on throughput is a compiled C port of
`hashdouble`, to run on the assembled `CU` once a full-scale run produces offspring.

## The multi-ant lattice

A schedule that holds the complement without a tight margin: with a loose schedule it held 11 of 16.

A register with both exits free, which is the only route to a symmetric carrier, and which is the
collar question again from the other side.


# 35 Corrections

<p align="center">
  <img src="../assets/chapters/ch35.jpg" alt="Chapter 35: Corrections — Stratum Research Group" width="720" />
</p>

This part records every claim this programme made and then refuted, with the measurement that
refuted it and what replaced it. It is a part and not a footnote because the record is the evidence
that the rest of the paper was checked, and because several of these claims went out in good faith.

A claim is quoted as it was made. A refutation names the run, not the feeling.

## 35.1 The highway programme, 13 December

| claim | refuted by | replaced by |
|---|---|---|
| The 22-cell exit distance is where the road happens to form. | 0 of 40 at 4, 8, 10 and 12 cells, rising to 40 of 40 at 32, with the count at every width in the table in chapter 30, and timing a separate measurement at the open-plane time from 28 up. The earlier version of this paper compressed that into one sentence, that the fraction rises from 0 to 1 between a 14 and a 28 cell margin, which is false at both ends. | The ant sits 8 to 10 cells out when the road is declared; the other ~12 cells are the distance the road travels while a six-pair detector waits, at 1.88 cells per period. |
| The cage exponent is 2.27. | The exponent is a curve, 2.996 at k = 8, and over the large-cloud sizes a pooled 1.965 with a per-run median of 1.98 and a per-run range of 1.55 to 2.39, and 2.0 at the escape radii. | An exponent that belongs to the cloud, not to the ant. |
| The campaign's threshold and the 10.000-cell bound are the same quantity measured two ways. | The bound holds at any density below 1, the measured threshold does not: at k = 512, cap 8,000,000, an axis strip needs 18.64 cells at density 0.25 (18.42 to 19.25), 20.91 at 0.50 (20.22 to 21.60) and 22.71 at 0.75 (22.33 to 23.25), no two intervals overlapping. The frame is about four cells more generous than a strip at k = 128, density 0.50, 18.9 against 22.71 (21.79 to 23.57). With matched thickness a diagonal band needs 2.10 fewer cells at k = 128 and 3.23 fewer at k = 512, against 2.93 predicted. | The bound is density-independent and the threshold is not, so the four cells between them belong to 50 per cent material. Orientation changes it by 2.10 to 3.23 cells, density by 4.07. The cap is inside the seed, so numbers compare only within one cap, and every threshold carries its k and its density. |
| Each ring costs more than the last, with mean waits up to 1,489. | The median wait is 2 to 6 steps at every radius from 10 to 530, and the Hill index falls to 0.49, below 1. | The transient is a sum dominated by rare waits, and the mean does not converge. |
| The +1 radius increment, 495 events, no exception, is a finding. | A pure random walk with no rule and no material produces 16,440 of them. | A one-sentence remark: a theorem of the Chebyshev metric. |
| The active-core depth is bounded (the numbers in the programme's first attack document). | The depth grows with the transient, onset^0.44 with r squared 0.91 over 800 configurations, and the document's "41 at step 3,000" is horizon-contaminated. | A depth that grows, measured in chapter 31. |
| The active-core depth is 200 to 300 at onset 2e5. | k = 128 configurations reach 400 to 534 at onsets 198,000 to 277,566, rising monotonically. | Withdrawn. |
| Depth saturates near 120 to 180. | That is the initial extent capping the depth; at k = 128 the median ratio is 0.64. | A cap by the starting object's extent, and a residual that grows. |
| The residual is bounded, so the core is the object plus a constant. | The pooled flat fit is a mixing artefact; within every fixed k the residual grows, 0.543 to 1.045. | No bound of any shape. |
| The slope wave, a dip of -0.15 and spikes of 1.42 and 1.51. | Four local slopes from 100 runs at each of five sizes, 0.48, 0.84, 0.84 and 0.85, every pair with overlapping intervals. | Sampling noise, from medians of 8 to 24 runs of a distribution whose p90 is more than twice its median. |
| The prelude is usable per run, 0.25 to 0.50. | The baseline is 0.32, the value 500 steps out is 0.356, the 0.50 was a single-step sample on 8 runs, and the per-run spread is 2.5 times the effect. | A precursor real as a population average and useless on one run. |
| The 15-of-22 boarding phases is a discovery. | The literature check found Gathellier's proof that exactly 22 phases can board. | A confirmation of a published theorem from random data. |
| Most of the transient work is ours. | The literature check found the one-black-cell proof, the 22 phases, a 41.8 million configuration sweep and a confinement bound. | Four things survive: the exit-distance invariant, the cage account, the diffusive plus lag form, and the infinite-cloud bound. |
| The certificate certifies Langton's highway. | RRLL and RLLR pass it 10 of 10 with onset 104 as straight diagonal drifts that never read a cell. | It certifies periodic translation. For rule RL no number moves and the sentence changes. |
| The exit distance is 22 cells. | An independent implementation gives 32 to 34 cells, about ten periods later on the onset convention. | The invariance is the result, not the number. |
| The depth scale and the density are right. | A depth scale that was exactly half, and a density bug. | Both recorded as errors, neither quietly fixed. |
| 496 of the 516 translating 3D regimes start at step 0 with period 3 or less. | Three different counts over overlapping sets: 496 start at step 0, 344 reach a period of 3 or less, and 340 are both. The 13 December report fused them into one sentence. | Three counts, stated separately in chapter 5. |
| You have to run it, so there is no way to say what it will draw. | Undecidability of a class does not make every finite instance undecidable, and a run does not determine the rule. | Withdrawn; the generalised highway conjecture is false and the original is open. |

## 35.2 The gates and the machine, 14 December

| claim | refuted by | replaced by |
|---|---|---|
| Nobody has ever run the circuit construction. | The first rebuild failed on a transcription error; the second reproduced AND on all four cases. | The construction runs; the real gap is the right-to-left gate the paper says must be constructed and no figure shows. |
| The Copy gate does not copy. | A retained dashed break in the extraction; closed up, the same cells copy in 108 and 144 steps. | Copy copies, with corrected pitches 5.778 by 5.244 and 5.621 by 5.333 points. |
| The two-row NAND is a continuous ant between rows. | The second row was started by hand at (19,27) west, which violates the parity invariant. | The register hand-off is real; a continuous ant between those two rows cannot exist. |
| The corridor is one gadget short. | The target was never an ant state; 11,727 configurations and not one odd arrival. | Entry parity is a design constraint, and the corridor carries a continuous ant elsewhere. |
| A drawn gate body is shaped so the walk restores it. | One traversal leaves 50 of 123 AND body cells changed, 30 of 38 NOT, 46 of 76 Copy. | The library has no restoring structure; 227,898 legal walks per case found none. |
| Fan-out is missing. | No gate writes two registers from one input; the carry ant is value-asymmetric; no drawn gate can be collared; no collared gate was found drawn from scratch. | Fan-out is impossible in this geometry, with the fourth route a bound at 9 by 9 cells and length 18. |
| No ramp reaches the spare layer from the drawn exit pose. | The forbidden set had included the cells the ant wanders over after leaving the gate; correctly taken there are 14,958 ramps, and filtering against the copy's 270-cell read set (or adding the 2-cell layer-1 staircase `(29,3)=1, (29,4)=0`) leaves 7,660 valid placements. | Ramps exist and the spare-layer copy computes on all 4 rows (`126, 126, 134, 226` standalone; `1312, 1312, 1328, 1512` two-layer). |
| An isoclinic single generator reaches full rank. | A single generator has rank at most 2; the isoclinic generator is rank 2 with period 8 in all 49 even dimensions. | Rank d from one generator exists, through the d-cycle-with-a-sign, in odd d too, period 4d from 3 to 100. |

## 35.3 The constructor

The rows below are claims held at some point during this work, whether in an earlier draft of this
paper or in the working record; the ledger does not distinguish the two, and the pulser row was
made in the working record only.

| claim | refuted by | replaced by |
|---|---|---|
| The read-once ceiling bounds the machine, and the construction unit cannot be built. | Von Neumann's CU reads a character once and holds it in a periodic pulser, pp.281-283, two designs, so nothing is read twice. | The four closures bound a direct read. What the visit costs is travel: the reading loop from alpha out to the X's and back, linear in tape index. |
| The arm's five operations were transcribed from Burks and executed. | Only the horizontal advance has a printed sequence, p.274's 11101101110000. The vertical advance has no prose sequence at all, the horizontal retreat has one printed instance with a wrong figure, the vertical retreat has only a length on p.277, and the injection's mixed-class reading delivers no pulse while two class-consistent drives restore the tip (Table 2). | One operation transcribed and executed, four reconstructed from the prose and the rule, each documented with its page and its test. |
| The organs are all drawn cell for cell. | The counted inventory over the ledger's 21 organ rows: 3 as printed, 7 schemas over parameters, 5 organ-level schematics, the rest hybrid, unread, or the constructor's block diagram. | The small organs are drawn cell for cell and the large ones are not, at every level. |
| Figures 39 and 41 are one drawing split across fragments and must be stitched. | Opened: 39(a) is an organ-level schematic with delays, 41(a) is boxes CO-1 to CO-4. Neither contains a cell. | The two largest organs are design, not transcription. |
| The fidelity boundary is that the constructor lacks a cell layout and the organs have one. | The boundary runs through the organs, not between the organs and the constructor. | The layer table of chapter 23. |
| The tape was four bits per character with the numbers in binary, and the paper described a tape of its own. | p.280 specifies neither: five cells per character, four data bits plus a marker bit (p.281), an alphabet of fourteen with 0000 excluded, and the four numbers in unary as n + 1 copies. | The tape is the book's tape, rebuilt to that specification, round-tripping 25,600 tapes with none wrong; unary is why the algorithm needs no arithmetic. |
| The construction unit was never designed. | Pages 275-276 print the algorithm in full, in terms of the five arm operations, with the parameters off the tape. | The algorithm is printed; the cell-level machine that reads the tape and emits the sequences is not. |
| The stage-two run is a compute problem. | There is no configuration to run, so the pass condition cannot be attempted from the book at all. | A design problem first, with the 4.1 years an upper bound on this implementation and not a verdict. |
| The loop that gives period = perimeter + 1 is Fig. 17(b), the book's periodic pulser, reproduced. | The loop uses eleven of the twenty-nine states and contains no special state at all. A special cell placed in it killed the ordinary cell it points at, under kill dominance, and the loop died, and Fig. 17(b) contains a special-down cell, so the book's special loop cannot be what was run. | An ordinary periodic pulser of our construction, eleven states and no special state, with the period derived as perimeter + 1 from the confluent's two-unit delay and confirmed out of sample at 11 by 6 (31) and 7 by 5 (21). The measurements stand and the attribution changes. |
| A single special pulse driven into an empty cell ends as T110. | It ends at quiescent T000, after U, S_eps, S_0, S_00, S_000. T110 needs two consecutive pulses, and the test harness was driving two while passing its own suite, which is the part worth recording: the harness was wrong about the tree it was driving and no case in it could have shown that. | The corrected behaviour, verified on both machines: lead T101 at t = 1, T000 at t = 6, and killed back to U by the next special pulse at t = 37. |
| The counter's clock condition is that the period minus the clear-bus return be at least 74. | Measured on a four-stage counter the requirement is not 74: with L_ret 89 the period has to be 185, so the 74 was a general expression evaluated at three stages, and the next counter anyone built would have falsified it. | P is at least L_fwd(N) + L_ret(N) + 20, with L_ret = 23 + 22(N-1) and L_fwd 11 at N = 1 and 10 + 22(N-1) above it, confirmed at 54, 141 and 185. The structural claim stands and now carries the right terms. |

## 35.4 Dimensions, colour count and many ants

| claim | refuted by | replaced by |
|---|---|---|
| A spare layer makes destruction non-fatal. | A second pass along the consumed wire fails; a forward crossing over consumed ground in 0 of 128. | A spare layer changes where a later stage can sit, for three cells per crossing. |
| 5D and above will do better than 4D. | The fitted trend is down over the full range, 1.000 at d = 3 to 0.525 at d = 100, though individual dimensions rise above 4D, 0.925 at d = 5 and 0.900 at d = 7 against 0.785 at d = 4. | Withdrawn on this sample. |
| The even-dimension deficit is a significant effect. | Over all 98 dimensions the even mean is 0.565 against odd 0.603, a gap of -0.038 with a one-sided permutation p of 0.065; the spectral period-2 component gives p = 0.128 and periods 3 and 4 give 0.99 and 0.77; and only 2 of the 49 even dimensions have their whole interval below both odd neighbours, d = 4 and d = 6. | Real at d = 4 and 6 only, confined to the full-rank rules, and not to be built on. |
| A single visit reads a cell without destroying it, so a tape can be read repeatedly. | In the cyclic space the route never repeats at any k, 364 rules; where write-back is allowed the read exists but needs a mark and a restore, and a re-readable tape costs 2^N cells. | The destructive read is a property of the flip. |
| The mark makes the tape self-describing, so it can be restored in place. | On an eight-cell row, pass one marked all eight and touched 33 cells; pass two visited 33 and touched 1, and consumption went from 32 to 63. | The restore pass cannot retrace. |
| Three colours are enough for a mark and restore pair on both bit values. | A two-visit pair for both values needs four colours, 512 of 65,536 rules. | Three colours have none. |
| A merge cell can be set by the branch that arrives at it. | No cell at k = 2, 3 or 4 sends two entry headings to the same exit and is left the same colour for both. | The merge state has to differ by branch, and the corridor reads 2 of 2^N tapes. |
| More colours buy more usable capacity. | Usable density is 0.0, 1.0 and 1.585 bits per cell and saturates at four colours. | Capacity is capped by the turn group. |
| The role junction needs no body. | The junction cell flips, so the role alternates unless a body restores it. | A minimal body of two cells, each visited twice. |
| The ant-count factor's zero variance is a result. | It is an artefact of the harness. | The toolkit says so. |
| The earlier register census was complete. | 26 of 68 register-and-heading pairs are arrival headings; the other 42 have the approach cell inside a gate body. | A census that asks whether a heading is an arrival heading at all. |
| Two ants on one register give a carrier for both values. | 0 of 36 configurations give exactly one escape, and 0 of 512 over the four-cell geometry. | The pair read identifies the value by counting carriers and delivers the escaping value twice in both polarities. |
| A two-cell approach body can be made to survive a traversal. | The path is not ant-legal, and no drawn gate body restores itself. | No approach body of that form. |

## 35.5 The method note

Where a figure and the prose disagreed, the prose won, every time. Three cases decided it: the arm's
advance, where the drawing's arrow was misread at 600 dpi and the prose and the simulator agreed; the
AND gate, where the register box and the words under it put the bit on a different column than the
drawing's nearest cell; and the Copy gate, where the dashed break was a drawing break rather than a
lattice row.

The rule this paper follows is therefore: transcribe from the vector source where one exists, check
the truth table rather than the picture, and where the two disagree, run the simulator and let the
prose and the run settle it. A correction that comes from that procedure is recorded here rather than
folded silently into a later version.

## 35.6 The re-test, 14 December

The re-test in chapter 33 produced three rows of its own, all small and all recorded rather than
tidied away.

| claim | refuted by | replaced by |
|---|---|---|
| The small-cloud medians at k = 8, 16 and 32 are 4,472, 8,528 and 13,208. | The documented command on the 14 December box gives 4,420, 8,372 and 13,052. Section 6.4 of the same report says it is a cross-check on the morning's runs, and the morning's runs predate the cloud-generator fix the report records. | A pre-fix table. All three re-run medians still bracket the 10,000-run median of 9,464, which is all the table was for. |
| The mean absolute elementary effect is 4,378 steps. | The Morris table behind it gives 4,330 to 4,568 by cell, 4,428 over the sixteen cells; 4,378 is the row for the cell at (-2,-2). | 4,428, against a mean onset of 3,798. The sentence and the conclusion are unchanged. |
| The per-run spread of the repeat rate is sd 0.074, and 8,824 of 9,523 runs fire early. | Both depend on a baseline window the record never fixes: a baseline taken at 936 steps or more before onset gives sd 0.055 and a different early count. The pooled table and the alarm at 0.40 do not move. | Two figures marked heuristic wherever they appear; the pooled table and the alarm stand as measured. |

## Reproduction

The constructor rows added on 15 December rest on 1a278ace96b6a7ab (Package C rev 2, with the fixed
Test 3b and the wrong block left visible under a note, which is where the single-pulse correction
comes from, and the written form of the one-wayness theorem) and on 1a2788fed7d76cb8 (the pulser
package, with the prediction in its header). The theorem itself was given by N.M. in conversation on
15 December 2026 and has no message id of its own; the written form in 1a278ace96b6a7ab is what this
part cites.

Each row's refutation is in the message named in the chapter that carries the result. The 13 December
rows are in the packages attached to 1a26fea88c0850ca, 1a26f509dbbc6217, 1a26fb27ac518398,
1a26f9630f1908d8, 1a2703e70717b44e and 1a2703f69cabdd56. The 14 December rows are in
1a270757c70171a9, 1a2708d4aa0246eb, 1a274e9d69ae90f8, 1a274f1398d92e78, 1a27527d48f4da59,
1a27528ed06d0756, 1a275ab4c929f306, 1a275bcd237a5135, 1a275d3afaf5a8d2, 1a275ddc51ddbc96,
1a275e3e845ba282, 1a27628e9d8ee0b6, 1a275d9f08cbe394 and 1a275d9471f7e0a1. The constructor rows are in
1a275789f2fc752d and 1a27627f8e5a9c63. The dimension and colour rows are in 1a27580ea15460b3,
1a2762b8ca823551, 1a275aa51df3fefb, 1a275ae59dce5a61, 1a275ba6c85021bd, 1a275bb99e2c763e,
1a275d0aeb676771 and 1a275d3afaf5a8d2.


# 36 Reproduction, and the record

<p align="center">
  <img src="../assets/chapters/ch36.jpg" alt="Chapter 36: Reproduction, and the record — Stratum Research Group" width="720" />
</p>

This chapter is the map a checker needs. Thirty-five of the thirty-eight chapters carry their own
reproduction block; this one gives the archives, the engines, the seeds and the message ids in one
place so that a whole chapter can be re-derived without reading the rest of the paper. The three that
do not are this one, the open-problems list and the coda.

One rule governs every citation in it. A result is recorded against the file that prints it, and any
file named for a result is run before the result is cited. Where a script named for a result does not
reproduce it, the result is cited to the file that does print it, or the claim is narrowed to the part
that reproduces. The rule is stated here because it is the one a reader can hold the paper to.

## The engines

Two simulators carry every number in the paper.

The two-state ant is `langton.py` for small runs and the C pair `src/antx.c` and `src/antsim.c` in
the version 3 package for sweeps, with `ant.c` in the battery package of 1a26fea88c0850ca, C99,
gcc -O2, about 230 lines, a bit grid over the plane with a hashed mode for the infinite cloud
and a `--certat` flag for the certificate. The two implementations agree on every shared run, and the C detector reproduces
the Python detector on onset, step count, escape flag and maximum distance.

The 29-state automaton is `vn29.py`, with `validate.py` and `validate2.py` for the thirteen
validations, `fig12.py`, `measure.py` and `toolkit.py` for the figure and compute work, and a
memoising block stepper that is exact against a dense stepper on 12 random configurations and on a
60-step growing construction.

## Seeds and caps

The two-state work uses no randomness except in the analyses, where the seed is 20261214. The
dimension sweep uses seed 20261214 keyed on d, 200 rules per dimension, 20,000 steps, period cap
2,000, with the budget runs at 60,000 and 200,000 steps and cap 5,000. The 29-state batteries use
seed 20261214 and no random configuration generation. The only sampled space in the paper is the 4D rule sample, 400 rules; the five-colour rule space is
now closed exhaustively on both protocols (chapter 4).

Step caps are quoted with their numbers wherever they matter: 20,000,000 for the onset distribution
and the size study, 1,500,000,000 for the lag campaign, 100,000 for the 3D census and 30,000 for the
fair-budget comparison, 200,000 for the 4D extension.

## The archives

| archive | what it carries | message id |
|---|---|---|
| `tests/langton-ant/open-problems/`: `k5census_openplane.c`, `k5census_exact.c`, `search_sideways_copy.c`, `verify_all_open_items.py`, `results/` | the five-colour census, the Duplicate and right-to-left NOT bodies, the sideways Copy search, the spare-layer staircase, the boarding residual and the mixing weight | none: repository, 15 December 2026 |
| `tests/vn29-constructor/13-timedoubling-and-cu/`: `lib/hashdouble.py`, `td/td0..td6`, `cu/cu0..cu5`, `run_all.sh` | the recursive time-doubling stepper (`TD-0` to `TD-6`) and the `CU` conformance and compute-interlock harness (`CU-0` to `CU-5`) | none: repository, 15 December 2026 |
| langton.py, ant_census.py, ant_report.py, census.log, ant_results.png | the rule-space census and the damage test | 1a274c58e7a76e8e |
| r2l-gates zip, results.json | the symmetry variants and the register hand-off | 1a274e6aa6693135 |
| ant_gate.py.txt, the gate zip | the AND and NOT rebuilt from the vector preprint | 1a2708d4aa0246eb |
| antmachine.zip: chain_verify.py, machine.py, design.py, obstruction.py, antlib.py | the chain and its step decomposition, the accumulator, the design space, the ceiling | 1a275aac6eda6398 |
| lab.py, tape.py, returns.py, lattice.json, logs | the column tape and its consumption | 1a2757b1675bf6b3 |
| cross_package.zip | the Cross gate, the layouts and the 66-variant analysis | 1a2758770029b7d7 |
| antmachine.zip, obstruction.py, fanout.py, fanout2.py | the accumulator, the fold, the ceiling | 1a275aac6eda6398, 1a275ab4c929f306, 1a275ad18fb60546 |
| collared_and.py and log | the bounded collar search | 1a275bcd237a5135 |
| multiant.zip, pair-read and approach packages | many ants, the carry ant, dual rail, the bank | 1a275ba6c85021bd, 1a275d0aeb676771, 1a275d3afaf5a8d2, 1a275d918755d0e2 |
| colour and merge packages | the cyclic negative, the tree, the merge, the mark tape | 1a275aa51df3fefb, 1a275ae59dce5a61 |
| langton_hd_battery_2026-12-14.zip | the 3D census, the 4D sample, the stack, the climbing rules | 1a27580ea15460b3, 1a275ba8b45c2324, 1a275cc165b6148c |
| three-colour-lattice.zip | the mixed lattice and the ramp work | 1a275ddc51ddbc96, 1a275e3e845ba282 |
| sink_trap_package.zip | the dimension sweep, the budget test, the mechanism families | 1a2762b8ca823551 |
| onset, size-study, battery, clearance, lag packages | the whole of Part V | 1a26f9630f1908d8, 1a26fb27ac518398, 1a26fea88c0850ca, 1a2703e70717b44e, 1a2703f69cabdd56 |
| vn29_stage2_figure_fidelity.zip, vn29_subtlety_batteries.zip | the constructor, its batteries and the ledger | 1a27627f8e5a9c63, 1a2757e6d36f0077 |

## The campaigns re-derived elsewhere

Two campaigns were re-run outside this box on a second machine by N. Mynhardt, from the same archived
packages: the lag and certificate campaign of 1a2703f69cabdd56, and the clearance campaign of
1a2703e70717b44e. The lag files agree byte for byte, every certificate file C1 to C12 identical to the
13 December archive, every shared seed in the three L files matching on every field, and A.txt and B.txt
matching character for character apart from the k = 16,384 lines carrying n = 50 rather than n = 25.
The clearance table is exact across all seven sizes at r = 6, with its intervals, both fits and the
weakest detection reproduced (chapter 33). A checker who re-runs either campaign is repeating a
reproduction, not making the first one. The runs and their files are the runner's own: the archives
below carry the packages they were made from, not his output, so that parity is reported by the machine
that produced it rather than re-checked in this one. The extra battery and the infinite cloud have not
been re-derived anywhere and stand on their archived packages; the dimension sweep is complete over
all 98 dimensions to d = 100.

## Two archive facts

Two facts about the archives are provenance rather than results, and they are stated once, here.

Of the 48 replayed T*.jsonl files, 47 are byte-identical to the 13 December battery archive. The
exception is T1.jsonl, which differs only in xon and yon on the 20 RL runs, shifted by 6*dx = -12
because the archived file predates xon = x - 6L*dx at ant.c line 168; onset, nrec, maxinc and rec are
identical.

out/t10_final.json is byte-identical to the archive, while the archived out/results.json was written
mid-T10. Re-running on the full n = 90 and n = 30 therefore matches T1 to T9 character for character
and gives the final T10 medians 11,686,376 and 45,048,016.

## The message ids by chapter

1: 1a275789f2fc752d, 1a275da7e9c9d2bb. 2: 1a275789f2fc752d, 1a2757e6d36f0077, 1a278ace96b6a7ab. 3: 1a27628e9d8ee0b6,
1a27629a7f148dfb, 1a276288e103440f. 4: 1a275aa51df3fefb, 1a275ae59dce5a61, 1a275d3afaf5a8d2.
5: 1a27580ea15460b3, 1a2762b8ca823551, 1a275df016c871cc. 6: none, consolidates chapters 4, 5 and
16. 7: 1a2707b2c330eacc, 1a26f9630f1908d8, 1a2703f69cabdd56. 8: 1a2708d4aa0246eb, 1a2757b1675bf6b3,
1a274e6aa6693135, 1a274e9d69ae90f8, 1a274f1398d92e78, 1a2758770029b7d7. 9: 1a275aac6eda6398, 1a27527d48f4da59,
1a27528ed06d0756, 1a2756c1dce341dc. 10: 1a2757b1675bf6b3. 11: 1a2758770029b7d7. 12: 1a275aac6eda6398. 13:
1a275ab4c929f306, 1a275ad18fb60546. 14: 1a275aac6eda6398, 1a275ab4c929f306, 1a275ad18fb60546,
1a275bcd237a5135. 15: 1a275ba6c85021bd, 1a275bb99e2c763e, 1a275bc2494a7157, 1a275d0aeb676771,
1a275d3afaf5a8d2, 1a275d918755d0e2. 16: 1a27580ea15460b3, 1a275ba8b45c2324, 1a275cc165b6148c,
1a275ddc51ddbc96, 1a275e3e845ba282. 17: none, frames 4, 18 and 20. 18: 1a275aa51df3fefb,
1a275ae59dce5a61. 19: the theorem and closures of chapter 14, plus 1a2757b1675bf6b3 and
1a275aa51df3fefb. 20: 1a2703e70717b44e, 1a2709c35cccc1f5, 1a2707b2c330eacc, 1a275d3afaf5a8d2.
21: 1a2703e70717b44e, 1a2703f69cabdd56, 1a274c58e7a76e8e, 1a2707b2c330eacc. 22: 1a275789f2fc752d,
1a2757e6d36f0077. 23: 1a27627f8e5a9c63, 1a275d9f08cbe394, 1a275d9471f7e0a1, 1a275da7e9c9d2bb, 1a2787b622d334d1,
1a2787c5e8428fbc, 1a2788fed7d76cb8, 1a278a87d93a3eb0, 1a278f30e7fe77dd.
24: 1a276288e103440f, 1a27628e9d8ee0b6, 1a2762954e4080fc, 1a27629a7f148dfb, 1a275da7e9c9d2bb.
25: 1a27628e9d8ee0b6, 1a276288e103440f. 26: 1a275789f2fc752d, 1a27627f8e5a9c63, 1a27628e9d8ee0b6.
27: 1a26f9630f1908d8, 1a26fb27ac518398, 1a26fea88c0850ca, 1a2703e70717b44e, 1a2703f69cabdd56,
1a2707b2c330eacc. 28: 1a26f9630f1908d8, 1a2707b2c330eacc. 29: 1a26fb27ac518398, 1a2707b2c330eacc.
30: 1a26fea88c0850ca. 31: 1a26f4f566dfd4e3, 1a26f509dbbc6217, 1a26f4cf1598c925, 1a26fea88c0850ca.
32: 1a2703f69cabdd56, 1a2703e70717b44e, 1a2707b2c330eacc. 33: 1a26f9630f1908d8, 1a26fb27ac518398, 1a2708d4aa0246eb, 1a2707b2c330eacc, 1a27616fc29660c3,
1a2761be477cfd69, 1a27636feff2f019. 34 and 35: the union of the above. 36: this chapter. 37 and 38: 18 December controller and coda, repository only.
4, 8, 9, 11, 16, 21, 32, 34: the 15 December open-problems suite, `tests/langton-ant/open-problems/`, repository only, no message id.
26, 34: the 15 December recursive time-doubling and `CU` gate package, `tests/vn29-constructor/13-timedoubling-and-cu/`, repository only, no message id.

## What a checker should do first

Three checks catch most of what can go wrong, and each is cheap. Rebuild the three gate truth tables with
`python3 verify.py` in the tape package of message 1a2757b1675bf6b3 and confirm AND 124/124/132/224,
NOT 76/48 and Copy 108/144 (chapter 8). Run `python3 chain_verify.py` inside `antmachine.zip`, message
1a275aac6eda6398, and confirm 292/292/300/364 with the step decomposition (chapter 9). Re-run the read set at all 104
phases and confirm 38 to 53 distinct cells and 10.000000 normal to the drift (chapter 20).

If those three hold, the substrate, the library and the tape are as described.

The constructor's scripts were audited against the rule above on 15 December 2026, every `.py` file in
the `cu` directory run rather than read: 11 reproduce what they are named for, 9 do not and are cited
to the script that does, and no result in the directory lacks a script that prints it. The audit is
`provenance_audit.txt`, message 1a278aeda89b7a9a, and the citations it changed are chapter 23's period
table and chapter 24's arm.

# 37 The controller, and the chain that runs

<p align="center">
  <img src="../assets/chapters/ch37.jpg" alt="Chapter 37: The controller, and the chain that runs — Stratum Research Group" width="720" />
</p>

This chapter closes the gap chapter 26 names. It sets out what the book leaves undone, what had to
exist before a controller could be built at cell level, what the controller is made of and which gate
proves each part, and how far the machine has been run. It stops where the evidence stops.

## What the book leaves undone

The construction algorithm is printed in full (chapter 25), and the layer table records what else is
printed: the small organs as cells, the arm head as cells, the large organs as schematics (chapter
23). The constructor itself sits in the block-diagram row. Burks gives it as blocks, four PP(1)
stores and delay paths, with no cell layout (Fig. 53).

So the book's controller is a specification and not a machine. It has an input format, the five-cell
character tape of chapter 18; an output format, the pulse sequences the arm takes at its s port; and
an algorithm in four steps (chapter 25). What it does not have is the cell-level machine that reads
the tape, holds the four numbers and emits the sequences in order. That is the missing organ, and it
is missing from the book. Nothing in this chapter changes that sentence.

What the book does supply is enough to make building one a design job rather than a guess: the
interface is fixed on both sides, and two of the operations the controller emits were already running
when this programme reached them (chapter 24). The design has to be tested at cell level, part by
part, because a controller that is right in outline and wrong in a handshake fails in a way no
outline shows.

## What had to exist first

A controller cannot be the first thing built. Four bodies of work had to be in place, and each was
gated before the controller was attempted.

The organs. The seven parametric organs and the fixed organs are instantiated and run at cell level
at recorded parameters (chapter 23), and the arm's operations are reproduced or reconstructed with
their pages and their tests (chapter 24). A controller drives those operations; if an operation is
wrong, the controller's output is wrong in a way the controller cannot reveal.

The store and the clock. CU's stores are PP(1) blocks, and the machine's clock is a latch of seven
cells and a wire of five whose period is carried in the cells rather than by the harness (chapter
23). The controller reads a character, holds it and emits a sequence over many steps; without a store
that holds and a clock that keeps time there is nothing to sequence.

The counter and the clear-bus law. A read has to be followed by a clear before the next character,
and the sizing law for that bus is measured and confirmed at three sizes (chapter 23). This is the
constraint that decides whether a controller can run at the tape's rate at all, and it is a
constraint on the controller rather than on the arm.

The decoder, the recogniser and the reader. The tape's numbers are unary and the arm takes codes, so
something has to turn one into the other: the decoder of Figs. 21-22 and the recogniser of Fig. 26
are instantiated and run (chapter 23), and the tape reader that feeds them reads at a fixed pitch
with no Python writes after t = 0 (chapter 26).

None of these is the controller. Each is a part the controller needs, and the order matters: the
controller's gates can be written only once the parts it drives are known to work.

## The controller

What the controller had to satisfy is the book's own specification, at cell level: read a character,
decode the four numbers, emit the four steps of chapter 25's algorithm as pulse sequences into the
arm, and stop when the sequence is done. Five parts of the reconstruction are worth naming, because
each is a place where a plausible design fails.

The opcode stream. In the standalone link gates the stream and the handshake are carried in Python
(chapter 26). In the assembled chain the opcode stream is a pulse sequence placed on the grid at
build time and gated by the store bits the tape reader sets. `SEQUENCER-ARM` proves the difference at
cell level: with the sequencer intact the arm writes `T030` and `T020`, and with it severed the arm
writes `U,U` (2 of 2, `ba5ca22`). [measured]

The ROM. The sequence is not computed at run time. It is a fixed nineteen-bit pulse pattern placed on
the grid at build time, the pulser `P(v_adv_O)` of the assembly carrying the vertical-advance opcode
sequence, and the pulser is the organ of chapter 23. What the ROM had to satisfy is that the pattern
reaches the arm, and reaches it through the sequencer's port rather than by any other path; the sever
in `SEQUENCER-ARM` above is that test. [measured]

<figure><img src="figs/vn-cu-emitter-event-trace.png" alt="figs/vn-cu-emitter-event-trace.png">
<figcaption><strong>Figure 25.</strong> The control unit's emitter driving the arm: the nineteen-bit v_adv opcode carried as a pulse pattern on the grid, emitted at the port over steps 42 to 60, landing (50,11) T100 to T010 at t = 50, (49,11) U to T020 at t = 55, (49,10) U to T030 at t = 60 and (50,10) T100 to T110 at t = 66. Prefix truncation gives the bit each effect starts from, 6, 10, 13 and 17 of 19. Single-bit flips separate gated from timed: the first three are lost by flipping any bit up to their own, the fourth is lost by all nineteen, so no bit gates it and the train's tail times it. Dropping a bit starts the pattern two steps earlier, which is the pulser's own cadence and not a fixed gate delay. [measured] <span class="src">Source: SEQUENCER-ARM; script scripts/figures/cu_emitter_trace.py, which prints the landings, the prefix test, the flips and the latency table.</span></figcaption></figure>

The phase ring. Reading a stored sequence at a fixed rate needs a clock whose phase is unambiguous.
`PHASE-RING-ROM-8` checks an eight-phase one-hot ring over seventy-two ticks: one hot cell at every
tick, at most one tap active per tick, and a strict order over the eight taps, three full cycles
over, with a two-hot ring caught at the first tick (2 of 2, `1638612`). [measured]

<figure><img src="figs/vn-phase-ring-staircase.png" alt="figs/vn-phase-ring-staircase.png">
<figcaption><strong>Figure 26.</strong> The eight-phase one-hot ring that clocks the ROM, as a staircase, one row per ring cell with a marker at every tick that cell is hot, which is the form its claim needs: the hot cell advances one ring cell per tick and the eight taps sit every third cell, at ring cells 0, 3, 6, 9, 12, 15, 18 and 21, so a tap fires every three ticks, one lap is 24 ticks and the seventy-two ticks are three laps. Over those ticks exactly one cell is hot at every tick, at most one tap fires per tick, and the taps run 1 to 7 then 0 three times over. The greyed row is the control, a ring with two cells hot caught at the first tick. [measured] <span class="src">Source: PHASE-RING-ROM-8; script scripts/figures/phase_ring_staircase.py, and scripts/figures/README.md says why this figure is not an event trace.</span></figcaption></figure>

The handshake. The controller must not advance until the arm has finished, and the arm must not be
driven mid-operation. The done signal fans out to ten cells; severing the arm leaves the arm head
unmoved with the done line still populated, and severing upstream empties the done line
(`OP-DONE-HEAD-ADVANCE`, 4 of 4, `226d641`). [measured]

<figure><img src="figs/vn-handshake-event-trace.png" alt="figs/vn-handshake-event-trace.png">
<figcaption><strong>Figure 27.</strong> The handshake: one emitted train split to the arm port and to the op-done lane. The split's own input fires at steps 43, 44, 48, 49, 52, 53, 55, 57, 58 and 59; both lanes carry ten pulses at 44, 45, 49, 50, 53, 54, 56, 58, 59 and 60, and the lane's far end runs one step behind. Severing the arm leaves the lane with all ten pulses at the same steps and the head at U, U; cutting the split's input empties the lane. That is what makes done a tap on the emission and not a report from the arm. [measured] <span class="src">Source: OP-DONE-HEAD-ADVANCE; script scripts/figures/handshake_trace.py, which prints both severs.</span></figcaption></figure>

The halt. A machine that stops issuing pulses is not a machine that has stopped. `HALT` separates the
two: with the stop issued, PP(1) runs a nineteen-pulse tail, reaches quiescence at t = 82 and leaves
0 excited cells; without it the tail runs to eighty pulses, never quiets, and leaves 6 excited (2 of
2, `19677c6`). [measured]

<figure><img src="figs/vn-halt-event-trace.png" alt="figs/vn-halt-event-trace.png">
<figcaption><strong>Figure 28.</strong> The halt: PP(1) stopped at t = 60, the nineteen-pulse tail running to its last pulse at t = 78, quiescent at t = 82 with no excited cell, against the same machine with no stop, which runs 121 pulses by t = 140, never quiets and leaves six cells excited. The tail does not depend on when the stop lands: stopping at any of t = 20, 30, 40, 50, 60, 70, 80, 90 or 100 gives nineteen pulses and quiescence twenty-two steps later. [measured] <span class="src">Source: HALT; script scripts/figures/halt_trace.py, which prints the sweep over the stop time.</span></figcaption></figure>

Each of those is a claim about a part. None of them is a claim about the machine.

## The chain, end to end

The parts are assembled on one grid: the tape reader, the store, the sequencer and the
arm. After the grid is built the host issues nothing, and the tape drives the arm.

`CU5-HEAD-ADVANCE-CHAIN` is the gate that says so, and its four assertions are chosen to make the claim
falsifiable (4 of 4, `6807d2b`). The gate ran its three loops for 900 steps when it was written. The
readout alignment of `761fa65` moved the advance past that budget, so at HEAD the gate failed on a
budget rather than on the machine; its loops now run 1,200 steps and it passes 4 of 4 there too. A gate
that fails for a budget is a fault in the gate. The character `T030` leaves `('T030','T020')` in the two cells above the arm origin (the head advancing one row)
while `T020` leaves `('U','U')`, so the advance depends on the tape and not on the assembly merely
being present. Severing the control leaves `('U','U')`, so the advance depends on the sequencer. The
halt arrives at genuine quiescence, `tail_pulses=19`, `quiet_at=82`, `final_excited=0`; and a stall
that does not halt gives `quiet_at=None` and `final_excited=6`. [measured]

That is the thing the book does not have: a description tape at cell level, a controller reading it
on the grid, and an arm that advances when the tape asks, with nothing driving the run from
outside. What it does not yet have is an arm that builds what the tape describes.

It is also where this work learned the difference between a test and a test that can fail. Until 18
December the self-test passed while the store output was dead and the arm never moved (chapter 26
records the case). `ASM-HEAD-ADVANCE` now asserts a value in a region the builder leaves empty, requires
that value to depend on the tape character, and severs the sequencer rather than a cell the check
reads; it passes 3 of 3 at `cf77519` on a 1,530-cell grid (the layout with the overwritten confluent), including a fresh-process kill and resume
that reproduces the grid exactly. [measured]

## The full-scale reproduction, and where the work stops

The chain above is at reduced scale: one opcode sequence, a four-cell arm, and a head advance of two cells. The pass
condition of chapter 26 is not at that scale. It is the offspring tape, cell for cell, at the size
the tape describes.

What exists for that run is the assembled constructor, the self-describing tape design and the
time-doubling stepper that makes the run days rather than years (chapter 26). What does not exist is
the result. `CU-5` refuses with exit code 4 until a full-scale reproduction produces offspring, and it is
right to refuse: the reduced-scale chain passes 4 of 4 and does not stand in for it. [measured]

The run was made on 18 December on a 566,946-cell grid: 710,000,000 steps in 6.65 hours, checkpointing
every two million steps, a peak active set of 28 cells, 566,948 cells at the end. These figures belong
to the layout of `fullscale_asm.py` at `cf77519`, in which the pulser's terminal confluent is
overwritten by a plain wire cell (a recorded defect in that file). They are pinned to that layout, not
to the machine: a re-run on a corrected layout will differ in timing, and that is not a regression.
The 6.65-hour run
exercised the carrier at full scale. It did not produce offspring: the two cells written are the arm's
head advancing one row, and the scaffolding is withdrawn later. [measured]

A run whose offspring matched the parent tape cell for cell would meet the pass condition at the size
the tape describes, and the claim the book leaves open would become a result. This run is not that.
It shows the carrier holds at scale: 710 million steps with a bounded active set, and a checkpoint
that resumes to an exact grid match. It also names what is missing. A real 2 x 2 body costs 27 trains
on the arm's two ports (`CU-4`, measured), and only one opcode's two trains have been put on the
grid and compared cell for cell with the host-driven arm (`ONGRID-VADV`, 4 of 4, `39815ce`). There is
no executor that steps the arm through a whole opcode stream, and no tiling of the body. [measured]

Three things would still not follow. It would not be self-reproduction: the constructor does not
write its own tape, and the read-back of chapter 26 is a read-back of built cells (chapter 34). It
would not be a 6,329-cell body: the assembly is the 1,528-cell constructor of chapter 26, and the
tape is sized for the published machine rather than built to it. And it would not be an independent
reproduction: every gate here is a self-test inside one repository, on one machine.

## What this chapter does not establish

It does not establish offspring at full scale: the one full-scale run returned without any.
It does not establish that the machine can observe its own operations finishing, and it does not use that. Completion of an
arm operation is not observed on the grid; each train is given a fixed slot instead. In a real 2 x 2 build (27 trains, 282
driven bits) the arm's persistent structure differs after every train and stops changing after the last pulse in 26 of 27,
but a quiescent cell emits nothing, so structure cannot be read by a pulse without perturbing the arm, and no cell is
excited exactly once at the end of any train (0 of 27). What the arm does emit ends 2 to 7 ticks after the last drive pulse on
the first 17 trains and runs through the whole settle on the last 10, with quiet gaps of at most 2 ticks inside it, so detecting
its end is the missing-pulse problem again, and by chapter 22 the rule has no non-destructive inhibit to solve it with.
[measured] (`arm_completion_probe.py`, `153-crossover/`)

The clock. Over five bodies (2 x 2, 3 x 2, 4 x 4, a 4 x 4 using all ten growth codes, and an offset 2 x 2) the longest train
is 19 bits, the structure takes at most 11 ticks after a train's last bit to stop changing, and the build is correct at every
fixed slot from 24 ticks upward and wrong at every slot from 19 to 23, the same threshold on all five. The scheduled slot is
the measured worst case, 19 + 11 = 30 ticks, plus a stated margin of 8, so 38; the build is correct at 38 and at 30, and
fails at 23, so the bound is measured and tight rather than assumed. A train longer than the bound is rejected when the
schedule is built, so an added opcode whose train is longer fails at build time and not in a long run. [measured]
(`ARM-CLOCK`, 6 of 6, `arm_clock_gate.py`, constants in `arm_clock.py`)

What this does and does not say. It says the controller schedules and does not wait, and that the constants are measured,
tight and enforced. It does not say that no asynchronous completion detector exists: an up/down count of pulses in flight,
or a latch-based busy flag with a controlled rebuild, are not excluded by anything proved here, and whether either can be
built in this rule is open. [open] A third, a held state with a return path of cells, is built and measured in
chapter 22; this chapter does not use it, and the machine below still schedules rather than waits.
It does not establish that the reconstruction is the book's controller: it is a reconstruction of the
behaviour the book specifies, not a transcription of cells the book prints, and the book's controller
remains a block diagram. And it does not establish that the chain scales, because one opcode sequence
and one character are not a class.

## Reproduction

Message ids: none; this chapter rests on the repository at 18 December 2026.
Archive: `tests/vn29-constructor/153-crossover/` (the five controller and routing gates),
`tests/vn29-constructor/21-fullscale-asm/` (the assembled constructor and its self-test), and
`tests/vn29-constructor/13-timedoubling-and-cu/` (the `CU` harness).
Commits: `1638612` (phase-ring ROM), `19677c6` (halt), `6807d2b` (end-to-end), `226d641` (op-done
fan-out), `ba5ca22` (sequencer and arm), `cf77519` (the assembled constructor's gate).
Commands: `python3 phase_ring_rom_test.py`, `python3 halt_gate_test.py`,
`python3 sequencer_arm_test.py`, `python3 op_done_fanout_test.py` and
`python3 cu5_end_to_end_gate.py` in `153-crossover/`; `python3 fullscale_asm.py --self-test` in
`21-fullscale-asm/`; `sh run_cu.sh` in `13-timedoubling-and-cu/`.
Where the numbers appear: each gate prints its own expected and measured value and its verdict line;
`CU-5`'s refusal is the `REFUSED` verdict of `cu/cu5_repro_full.py`.

# 38 What this opens, and what it does not

<p align="center">
  <img src="../assets/chapters/ch38.jpg" alt="Chapter 38: What this opens, and what it does not — Stratum Research Group" width="720" />
</p>

This chapter is a coda. It states what the result opens, what it does not open, and which unknowns
are worth a researcher's time. It prices nothing and it surveys nothing: every claim it makes is
about what exists in this repository on 18 December 2026, or about what plainly does not.

## What it opens

The organ library is the first thing. Each of the seven parametric organs and the fixed organs is
instantiated at cell level with its figure, its page, its parameters and a gate that separates PASS
from NOT BUILT (chapter 23), and the layer table says which of von Neumann's organs are cells and
which are schematics. Someone building on this machine now has the parts as cells rather than as
drawings, and a protocol that refuses to print PASS on an organ that is not there. The protocol is
the part worth copying: it is what makes a negative a result.

The running chain is the second. A description tape at cell level drives an arm,
with the host silent after t = 0 and controls for sever, halt and stall (chapter 37). It is small on
purpose: it re-runs in under a second, and its four assertions are the kind another implementation
can be held to. A benchmark is a set of claims that can fail, not a set of numbers.

The third is the tape itself. The encoder turns four numbers into the book's five-cell characters and
round-trips all 25,600 description tapes with none wrong (chapter 18), and the cost of a tape of n
characters is measured against its prediction to the step (chapter 26). That is one direction of a
compiler. The direction a compiler needs, given a target configuration emit the tape that builds it,
is not written.

The fourth is smaller than the other three and it is the one that answers a question this book asks of itself. A
completion detector exists: three added states and a return path of cells, under a rule that is the same at every cell,
with a measured band inside which the return length has to sit (chapter 22). The machine of chapter 37 still schedules
rather than waits, so nothing in this book uses it. What it changes is the status of the statement that the machine
cannot observe its own operations, which is now a choice the construction makes rather than a limit the rule imposes.

## What it does not open

Physical self-reproduction, molecular assembly and accelerator hardware are not opened by this
result, and the distinction is not modesty. Von Neumann's result is logical self-reproduction on a
two-dimensional lattice. Whether a physical constructor can be built, fabricated or manufactured
depends on chemistry, fabrication tolerances and physical error correction, and a two-dimensional
cellular result says nothing about any of them. That is the claim most likely to be made on this
work's behalf by someone else, and it is not made here.

Nor does the machine open a way around the ceiling the title names. It answers the read-once question
by static-to-dynamic conversion, reading a character once and holding it in a pulser (chapters 14 and
19). It does not make a visit non-destructive, and a tape in this geometry is still consumed as it is
read.

## The unknowns worth researching

Three questions are open in the strong sense: an argument is missing, not a measurement. Each is
stated with what would settle it. The first item below was open on that ground and has since been
measured; it is kept here with what the run shows.

Why five divides the counter's loop period. The sufficiency argument needs five to divide the period,
and the book's 15 by 4 rectangle has P = 35 = 7 times 5. The test is a loop whose period is not a
multiple of five, and it has been run at six loop sizes: at P = 5, 15 and 35 the counter counts clean
over two cycles and every cell returns to its initial state, and at P = 9, 11 and 13 a second cycle
gives four to six responses for six and never returns the grid to its initial state (chapters 23 and
34). The divisibility is load-bearing: the loops fail without it, so it was not a condition the
rectangle never needed. What the run cannot say is why the book chose the rectangle it did. [measured]

The exact threshold for a given detection rule. The figure of 1.88 cells per required period is
measured across sizes and has no argument behind it (chapter 34). What would settle it is a
derivation from the detector's own geometry, not more runs. [open]

Whether the arm's vertical advance has a printed sequence at all. Fig. 46 gives a symbol string and
no prose, and the frames are reachable only from a feed outside the crop (chapter 24). This is a
question about the book rather than about the rule, and it is answerable from the page images and the
archive. [open]

Permanence from an arbitrary start, which is the highway conjecture. The one-black-cell case is proved
elsewhere; the general statement is open in the literature and this work's runs say nothing about the
class (chapter 34). [open]

Two more are unmeasured rather than unknown, and the difference matters. The exponent of the lag's
slow re-entry tail at large k has no measurement at scale, though the fast mode does (chapter 34). The
six-colour rule space, 24^6 = 191,102,976 rules, is unsearched, where the five-colour space is closed
(chapter 4). Both would fall to compute, and neither is a question about what is true.

What remains is not a research question, and calling it one would be a way of not doing it. The
full-scale reproduction has not been achieved (chapter 37). The tape compiler has not been written. There
is no compiled stepper. No gate in this paper has been reproduced independently, on another machine,
by someone who did not write it.
