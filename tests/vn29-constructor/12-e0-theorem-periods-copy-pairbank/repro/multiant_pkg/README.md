# The multiple-ants package

Source: email message `1a275ba6c85021bd`, 14 December 2026, `multiant.zip` and its loose
attachments. Committed unchanged, including every log and table.

`multiant.py`, `machine.py`, `antlib.py`, `design.py` are the engine and the gate bodies.
`rules.py`, `rules3.py`, `interfere.py`, `rendezvous.py`, `carry.py`, `carry_geo.py`,
`design_rules.py` are the seven rule-set programs, each with its own log beside it.
`report.txt` is the package report, sections 3 to 9: the five interleavings and the 2.00x
speed-up (part A of `interfere.log`), the 12 of 12 probes (part B), the 11 of 22 rendezvous
sequences (`rendezvous.log` part A), and the carry ant's 494 cells and about 500 steps
against a second pass at 942 and 3,106.

`sh run_all.sh` regenerates every log and table.

`multiant.py` here is byte-identical to `../pairbank_pkg/multiant.py`, which was already in
the tree.
