# Figure 49, the starting-stimulus injection as printed: the divergence, measured

Record, 24 December 2026, at `242cafd`. There is no event-trace figure for this operation.
Chapter 24 carries the injection as unread, and the one reading available here delivers no
pulse at all. This is the run instead.

Script: `scripts/figures/injection_divergence.py`. Command:
`python3 scripts/figures/injection_divergence.py`. Run time under a second.

## The block and the pass condition

Burks Fig. 49 as the retreat suite builds it: the starting stimulus has to set a receiver of
two cells, `(-2,4)` and `(-2,5)`, from below, and leave the arm tip as it found it.

    receiver   (-2,4) and (-2,5)
    arm tip    (-1,3) T100   (-1,4) T100
               ( 0,3) T110   ( 0,4) T010
    ports      o  (1,4)  below the tip's right column, ordinary-up
               s  (1,3)  below the tip's left column, special-up

A pass is one excited pulse arriving at `(-2,5)`, the far cell of the receiver, with the tip
restored.

## The three readings and what each does

| reading | receiver | starting pulse at (-2,5) | tip afterwards |
| --- | --- | --- | --- |
| as read at 600 dpi, three stimuli of mixed class | T000 | none | (-1,4) left at T120, not restored |
| class-consistent, ordinary stimulus: 110001 into o, 1 into o, 11011 into s | T000 | one, at t = 22 | restored, all four cells |
| class-consistent, special stimulus: 11100 into o, 1 into s, 11011 into o | T100 | one, at t = 22 | restored, all four cells |

## The divergence, for the reading that fails

The mixed-class reading kills the tip's right column and rebuilds it as ordinary-up: `(-1,4)`
runs T100, U at t = 2, S_eps, S_0, S_00, S_000, and holds T010 from t = 7. The receiver never
fires in the forty steps that follow, and the drive ends with `(-1,4)` at **T120**, special
left, where the figure and the pass condition both want T100. So the reading fails twice: no
stimulus is delivered, and the arm is left in a state it did not have before.

The working drives differ from it in one respect only, the class of the stimulus. In the
ordinary one the first stimulus is 110001 rather than 11100; the receiver fires at t = 21 into
`(-2,4)` and at t = 22 into `(-2,5)`, one pulse, and the tip's right column is rebuilt to T100
by t = 38. In the special one the middle pulse goes into s rather than o and the receiver is a
special cell; the same two steps carry the pulse and the same four cells come back.

So the block is not the problem and the pass condition is met by two drives. What fails is one
reading of the stimulus' class, and the reading is mixed where both working drives are
consistent.

## Why there is no figure

Chapter 24 records the injection as unread, and this run does not read it either: it shows
that one reading fails and that two class-consistent reconstructions work. A trace of either
reconstruction would draw a drive nobody has read off the page, which is the same overclaim
the vertical advance record refuses. What would make it drawable is the page at a resolution
that settles the class of the three stimuli. The repository holds no page image, only the
transcriptions, so the record stops here.

The one thing this record does settle is a claim the paper can use: the injection is not a
block that fails, it is a stimulus whose class has to match the receiver's. Both classes work
when they match, and the mixed reading works in neither direction.
