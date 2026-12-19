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

## What this does not establish

1. **The Lean rule and the Python rule are not proved equal.** The theorems are
   about `Vn29.next` in `Vn29Rule.lean`. That this function is the same rule as
   `vn29.py`'s `transition` is assumed, not proved. Closing it needs either an
   extraction of the Python rule into Lean or a shared enumeration: evaluate
   `next` over all 29^5 combinations in both and compare a hash.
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
./check.sh              # the gate, exit 0 on pass
./negative_controls.sh  # both controls must be rejected
```
