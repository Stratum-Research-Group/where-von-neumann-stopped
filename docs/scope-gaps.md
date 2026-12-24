# Scope Gaps (Chapter 26)

Three things that would still not follow from a full-scale run that produced offspring (`cbc473a`):

## 1. Self-Reproduction
- **What exists**: `fullscale_asm.py` (`2,095` constructor cells + `32,495` tape cells at `CHAR_PITCH=95`, `34,592` live cells in steady state) and `CU-4` (`2x2` body from `27` host-driven trains).
- **The gap**: The constructor does not write its own tape; `read_back` reads built cells, and `vn29` cannot self-iterate (`rule_monotonicity_gate.py`).
- **Closing requirement & gate**: The arm must write the `6,499`-character (`32,495`-cell) self-describing tape onto physical tape `L` and read it back cell-for-cell (`CU-5` gate: `offspring_tape == parent_tape` with `ActiveGrid.set` locked out after `t=0`).
- **Current claim**: Externally clocked one-shot sequence (`34,592` cells, `active=224`).
- **Post-gate claim**: Self-reproducing constructor writing its own `32,495`-cell description tape.

## 2. The 6,329-Cell Body
- **What exists**: The assembled constructor is `1,528` cells (`cf77519`), not `6,329` (the published `32`-state Nobili–Pesavento body).
- **The gap**: Missing cell-level organs for a `6,329`-cell body (full multi-opcode decode, non-destructive `vn29` inhibit/edge detector, and tape-write loop).
- **Closing requirement & gate**: Build and wire the missing organs at cell level and pass `FULL-CHILD` / `TILING-6329` with `ActiveGrid.set` locked out after `t=0`.
- **Current claim**: `1,528`-cell constructor assembly (`FULL-CHILD` / `TILING-6329` PASS on `main`).
- **Post-gate claim**: Full `6,329`-cell body constructed on-grid without host writes.

## 3. Independence
- **What exists**: All gates are self-tests inside one repository (`where-von-neumann-stopped`) on one Python/Lean toolchain.
- **The gap**: Independent third-party reproduction from the paper's text alone, or a clean-room implementation.
- **Closing requirement & gate**: External clean-room run of `checker/chk.py gate` (`20,511,149` `29^5` tuples, `5,153,632` `22^5` `E0`-closure tuples) and `tests/vn29-constructor/154-lean-guarded-sim` (`leanprover/lean4:v4.36.0`, hash `4939036776235510387`).
- **Current claim**: Cross-checked between independent Python and Lean 4 implementations inside the repo (`4939036776235510387`).
- **Post-gate claim**: Independently reproduced outside the repository.
