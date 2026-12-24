# VN29 in Lean: the guarded simulator, and a comparator gate

## Toolchain

**Lean 4.36.0** (`leanprover/lean4:v4.36.0`, commit 611c117), installed by this
agent with elan during the run. The box did **not** have Lean 4.33.1, or any Lean
at all: `which lean lake elan` returned nothing and there was no `~/.elan`, so
4.36.0 was fetched and made the default. Everything below was built with it:

```
elan toolchain install leanprover/lean4:v4.36.0
elan default leanprover/lean4:v4.36.0
```

Lean 4 core only. No Mathlib, no dependencies, no network at build time.

## What is here

| file | what it is |
|---|---|
| `Vn29Rule.lean` | the 29 states, the ordered four-neighbour rule, the guarded and unguarded steps, the theorems |
| `Statement.lean` | the canonical statements a proof must match |
| `Check.lean` | the statement check, by the compiler |
| `check.sh` | the comparator gate: build, check statement, check axioms |
| `negative_controls.sh` | two controls that must be rejected |
| `Enum.lean` | enumerates all 29^5 neighbourhoods and hashes the outputs |
| `enum_rule_hash.py` | the same enumeration and hash over `vn29.py`'s rule |
| `cross_check_rule.sh` | the gate that compares them |

## The guarded-simulator pattern

From the description of `PaperLib/Dynamics/CellularAutomaton/Bitboard.lean`: a
transition relation, a guard saying when a cell can change, an iteration, and a
reject-at-border test, with agreement between the guarded and unguarded
iterations proved rather than sampled.

- `next : St → (Dir → St) → St` is the rule: unexcitable, sensitized (the given
  Figure 10 tree), transmission with kill and reception, confluent with the
  double delay.
- `hot : St → Bool` is the guard: a state that can change with nothing arriving.
- `cand` marks a cell when it or a neighbour is hot; `stepSparse` recomputes only
  those cells; `stepDense` recomputes all of them.
- `border_stays_quiescent` is the reject-at-border test: a quiescent cell with
  four quiescent neighbours stays quiescent.

## What is proved

| theorem | statement |
|---|---|
| `cold_cases` | a cold state is `U`, or `T u a false`, or `C false false` |
| `arriving_cold`, `killing_cold`, `receiving_cold`, `confl_cold`, `inc_cold` | a cold neighbour never arrives, kills, excites, or carries excitation |
| `conjunction_cold` | with every neighbour cold, no confluent conjunction fires |
| `next_self_of_cold` | a cold cell with cold neighbours does not change |
| `stepSparse_eq_stepDense` | the guarded step equals the unguarded step, for every configuration |
| `run_agree` | the guarded and unguarded simulations agree after every number of steps |
| `border_stays_quiescent` | the border guard |

`stepSparse_eq_stepDense` and `run_agree` are quantified over **every**
configuration of the infinite grid and every step count. This replaces the
sampled dense/sparse agreement in `replay_verifier.py` (`--cross`) with a theorem
for the Lean rule.

## The comparator gate

`check.sh` does two things and nothing else:

1. **Statement.** `Check.lean` contains `example : Statement := run_agree` and
   `example : ColdLemma := next_self_of_cold`. If the named proof does not carry
   the canonical statement, that line does not compile. There is no import
   counting and no grep for `sorry`.
2. **Axioms.** `#print axioms` is parsed and every name must be in
   `{propext, Classical.choice, Quot.sound}`. An unfinished proof shows `sorryAx`
   and fails.

Measured: `run_agree` depends on `[propext, Quot.sound]`, `next_self_of_cold` on
`[propext]`, both within the permitted set.

`negative_controls.sh` shows the gate can reject: a false statement
(`fun n c => rfl` against `Statement`) fails to compile, and a `sorry` proof
reports `sorryAx`.

## The rule cross-check: the Lean rule is the Python rule

The theorems are about `Vn29.next`. That it is the same function as `vn29.py`'s
`transition` is now checked rather than assumed, by enumerating **all 29^5 =
20,511,149 neighbourhoods** on both sides in the same order (own state, then
east, north, west, south) and folding every output into one 64-bit FNV hash.

```
lean count 20511149 hash 4939036776235510387
python count 20511149 hash 4939036776235510387
VN29-RULE-HASH: PASS, 20511149 neighbourhoods, hash 4939036776235510387 on both sides
```

`./cross_check_rule.sh` runs it: the Lean side is compiled and takes 3 s, the
Python side about 60 s. A hash equality is evidence, not a proof: two different
rules could collide, and the probability of a 64-bit collision is negligible but
not zero. What it does establish is that the two rules agree on every input the
rule has, which is the whole of its domain.

**It found a real defect.** The first Lean rule had the confluent kill inverted:
it wrote `killing true` (kill on an excited *ordinary* neighbour) where the rule
kills on an excited *special* one. Found at own = `C(0,0)`, neighbours
`(E=U, N=U, W=U, S=T(0,1,1))`, where Python fires the confluent to `C(0,1)` and
the Lean rule returned `U`, and at `S=T(1,1,1)`, where Python kills and the Lean
rule did not. Localised by hashing one own-state at a time, then one neighbour
block at a time. The theorem `next_self_of_cold` was unaffected, which is the
point: a proof about the wrong rule is still a proof about the wrong rule.

## What this does not establish
2. **The guard is proved, the gate list is not.** `cand` is proved sound for this
   rule. A future state that changes with no hot neighbour would break it, which
   is exactly the defect the Python sparse engine had.
3. **No Mathlib.** Nothing here uses or needs it; a Mathlib-based development
   would let the statement be stated over `Finsupp` configurations instead of a
   function `Int → Int → St`.
4. **The PaperLib and Comparator sources were not on the box.** Neither
   `PaperLib/Dynamics/CellularAutomaton/Bitboard.lean` nor
   `ten-proofs/ComparatorChallenges` nor
   `leanmathlibs-proofed-what-to-take-2026-12-19.txt` was present, so the pattern
   was implemented from its description and the comparator is this repo's own,
   not the challenge harness.

## Run

```
cd tests/vn29-constructor/154-lean-guarded-sim
./check.sh              # the comparator gate, exit 0 on pass
./negative_controls.sh  # both controls must be rejected
./cross_check_rule.sh   # Lean rule against vn29.py's rule, all 29^5 (about 60 s)
```

## Verified on main

The checks above were run on the branch before the merge. On the merged tree the user re-ran all
four at `2059486` and all four passed with the numbers recorded above: the comparator gate
(`check.sh`), the rule cross-check (`cross_check_rule.sh`) with `count 20511149` and
`hash 4939036776235510387` on both sides, and both negative controls rejected by
`negative_controls.sh`. The verification therefore stands on `main`, and it was made by the user's
run, not by the branch author's.

The Python side of the rule hash was re-run again on a fresh clone of `2059486` and prints
`python count 20511149 hash 4939036776235510387`, the same number. The Lean side needs the Lean
toolchain; the machine that holds this checkout did not have it, so the Lean half is the user's run
above.
