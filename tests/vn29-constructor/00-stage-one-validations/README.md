# Stage one: the simulator's thirteen validations

`validate.py` and `validate2.py` are the two scripts chapter 4 names. They were supplied as
attachments of the email of 14 December 2026, message id `1a275789f2fc752d`, subject "von Neumann
29-state automaton: simulator and validation runs (stage one)", and are committed here so that the
commands in the paper's reproduction block can be run from the repository.

One edit was made to each on commit: the import path. Both scripts carried
`sys.path.insert(0, "/downloads/vn/code")`, an absolute path from the machine they were written on;
each now inserts its own directory instead, so they import `vn29.py` from
`../01-stage2-figure-fidelity/`, the same simulator the rest of the constructor work uses.

Run at HEAD:

    python3 validate.py     -> 9/9 validations passed
    python3 validate2.py    -> 4/4 passed

which is the thirteen the paper counts. The output differs from the archived `validation-output.txt`
in nine lines, all of them the two section headers the archive prints and the wall-clock timings in
V8 (dense 0.66 s against 0.69 s, 7.4x against 7.8x); every pass, fail and measured count is
identical.
