/-
VN29-RULE: the 29-state ordered four-neighbour rule, and the theorem that the
sparse step (which only looks at cells near an excited cell) agrees with the
dense step on every configuration, not on a sample of them.

This is the guarded-simulator pattern from PaperLib/Dynamics/CellularAutomaton/
Bitboard.lean applied to von Neumann's rule: a transition relation, a guard that
says when a cell can change, and an iteration, with the agreement between the
guarded and unguarded iterations proved rather than measured.

Lean 4 core only: no Mathlib.
-/
set_option linter.unusedVariables false

namespace Vn29

/-- The four directions, in the order the rule uses: east, north, west, south. -/
inductive Dir where
  | E | N | W | S
  deriving DecidableEq, Repr

/-- The opposite direction. -/
def opp : Dir → Dir
  | .E => .W
  | .N => .S
  | .W => .E
  | .S => .N

/-- The 29 states: unexcitable, 16 transmission, 4 confluent, 8 sensitized. -/
inductive St where
  | U : St
  | T : Bool → Dir → Bool → St   -- class, output direction, excitation
  | C : Bool → Bool → St         -- present excitation, next excitation
  | S : Fin 8 → St               -- the eight sensitized states
  deriving DecidableEq, Repr

/-- The sensitized tree of Figure 10, as given data: state, arriving bit, successor. -/
def sens : Fin 8 → Bool → St
  | 0, false => .S 1
  | 0, true  => .S 2
  | 1, false => .S 3
  | 1, true  => .S 4
  | 2, false => .S 5
  | 2, true  => .S 6
  | 3, false => .S 7
  | 3, true  => .T false .W false
  | 4, false => .T false .S false
  | 4, true  => .T true .E false
  | 5, false => .T true .N false
  | 5, true  => .T true .W false
  | 6, false => .T true .S false
  | 6, true  => .C false false
  | 7, false => .T false .E false
  | 7, true  => .T false .N false

/-- A cell is hot when its own state can change with no excitation arriving. -/
def hot : St → Bool
  | .U => false
  | .T _ _ e => e
  | .C e ep => e || ep
  | .S _ => true

/-- Fold a Bool-valued function over the four directions. -/
def anyDir (f : Dir → Bool) : Bool :=
  f .E || f .N || f .W || f .S

/-- An excited transmission state in direction `d` aimed at this cell. -/
def arriving (nb : Dir → St) (d : Dir) : Bool :=
  match nb d with
  | .T _ a true => a == opp d
  | _ => false

/-- An excited transmission state of a different class aimed at this cell. -/
def killing (u : Bool) (nb : Dir → St) (d : Dir) : Bool :=
  match nb d with
  | .T u' a true => (u != u') && (a == opp d)
  | _ => false

/-- An excited transmission state of the same class aimed at this cell. -/
def receiving (u : Bool) (nb : Dir → St) (d : Dir) : Bool :=
  match nb d with
  | .T u' a true => (u == u') && (a == opp d)
  | _ => false

/-- An excited confluent next door (it fires into either class). -/
def confl (nb : Dir → St) (d : Dir) : Bool :=
  match nb d with
  | .C true _ => true
  | _ => false

/-- The excitation of an ordinary transmission state aimed at this cell, if any. -/
def inc (nb : Dir → St) (d : Dir) : Option Bool :=
  match nb d with
  | .T false a e => if a == opp d then some e else none
  | _ => none

/-- At least one ordinary transmission state is aimed at this cell. -/
def hasInc (nb : Dir → St) : Bool :=
  anyDir (fun d => (inc nb d).isSome)

/-- Every ordinary transmission state aimed at this cell is excited. -/
def allInc (nb : Dir → St) : Bool :=
  (inc nb .E).getD true && (inc nb .N).getD true &&
  (inc nb .W).getD true && (inc nb .S).getD true

/-- The rule: one cell's next state from its own state and its four neighbours. -/
def next (own : St) (nb : Dir → St) : St :=
  match own with
  | .U => if anyDir (arriving nb) then .S 0 else .U
  | .S i => if anyDir (arriving nb) then sens i true else sens i false
  | .T u a e =>
      if anyDir (killing u nb) then .U
      else if anyDir (fun d => receiving u nb d && (a != d)) then .T u a true
      else if anyDir (fun d => confl nb d && (a != d)) then .T u a true
      else .T u a false
  | .C e ep =>
      -- a confluent is killed by an excited *special* transmission state, which is
      -- the class opposite to ordinary: killing false, not killing true
      if anyDir (fun d => killing false nb d) then .U
      else .C ep (hasInc nb && allInc nb)

/-- A configuration of the infinite grid, quiescent outside the support. -/
abbrev Config := Int → Int → St

/-- The four neighbours of a cell: east, north, west, south. -/
def nbOf (c : Config) (p : Int × Int) : Dir → St
  | .E => c (p.1 + 1) p.2
  | .N => c p.1 (p.2 + 1)
  | .W => c (p.1 - 1) p.2
  | .S => c p.1 (p.2 - 1)

/-- The unguarded (dense) step: every cell is recomputed. -/
def stepDense (c : Config) : Config := fun x y => next (c x y) (nbOf c (x, y))

/-- A cell is a candidate when it or a neighbour is hot. -/
def cand (c : Config) (p : Int × Int) : Bool :=
  hot (c p.1 p.2) || anyDir (fun d => hot (nbOf c p d))

/-- The guarded (sparse) step: only candidates are recomputed. -/
def stepSparse (c : Config) : Config :=
  fun x y => if cand c (x, y) then next (c x y) (nbOf c (x, y)) else c x y

/-- A cold state is one of three shapes. -/
theorem cold_cases {s : St} (h : hot s = false) :
    s = .U ∨ (∃ u a, s = .T u a false) ∨ s = .C false false := by
  cases s with
  | U => exact Or.inl rfl
  | T u a e =>
      cases e with
      | false => exact Or.inr (Or.inl ⟨u, a, rfl⟩)
      | true => simp [hot] at h
  | C e ep =>
      cases e with
      | false =>
          cases ep with
          | false => exact Or.inr (Or.inr rfl)
          | true => simp [hot] at h
      | true => simp [hot] at h
  | S i => simp [hot] at h

/-- A cold neighbour never has an excited transmission state aimed at this cell. -/
theorem arriving_cold {nb : Dir → St} {d : Dir} (h : hot (nb d) = false) :
    arriving nb d = false := by
  rcases cold_cases h with h | ⟨u, a, h⟩ | h <;> simp [arriving, h]

/-- A cold neighbour never kills. -/
theorem killing_cold {nb : Dir → St} {d : Dir} {u : Bool} (h : hot (nb d) = false) :
    killing u nb d = false := by
  rcases cold_cases h with h | ⟨u', a, h⟩ | h <;> simp [killing, h]

/-- A cold neighbour never excites. -/
theorem receiving_cold {nb : Dir → St} {d : Dir} {u : Bool} (h : hot (nb d) = false) :
    receiving u nb d = false := by
  rcases cold_cases h with h | ⟨u', a, h⟩ | h <;> simp [receiving, h]

/-- A cold neighbour is never an excited confluent. -/
theorem confl_cold {nb : Dir → St} {d : Dir} (h : hot (nb d) = false) :
    confl nb d = false := by
  rcases cold_cases h with h | ⟨u, a, h⟩ | h <;> simp [confl, h]

/-- A cold neighbour aimed at this cell carries no excitation, if it carries anything. -/
theorem inc_cold {nb : Dir → St} {d : Dir} (h : hot (nb d) = false) :
    inc nb d = none ∨ inc nb d = some false := by
  rcases cold_cases h with h | ⟨u, a, h⟩ | h
  · simp [inc, h]
  · cases u
    · by_cases hd : a = opp d <;> simp [inc, h, hd]
    · simp [inc, h]
  · simp [inc, h]

/-- With every neighbour cold, no confluent conjunction can fire. -/
theorem conjunction_cold {nb : Dir → St} (h : ∀ d, hot (nb d) = false) :
    (hasInc nb && allInc nb) = false := by
  have hE := inc_cold (h .E); have hN := inc_cold (h .N)
  have hW := inc_cold (h .W); have hS := inc_cold (h .S)
  rcases hE with hE | hE <;> rcases hN with hN | hN <;>
    rcases hW with hW | hW <;> rcases hS with hS | hS <;>
      simp only [hasInc, allInc, anyDir, hE, hN, hW, hS] <;> decide

/-- A cold cell whose neighbours are all cold does not change. -/
theorem next_self_of_cold (own : St) (nb : Dir → St) (h1 : hot own = false)
    (h2 : ∀ d, hot (nb d) = false) : next own nb = own := by
  have aE := arriving_cold (h2 .E); have aN := arriving_cold (h2 .N)
  have aW := arriving_cold (h2 .W); have aS := arriving_cold (h2 .S)
  have cj := conjunction_cold h2
  rcases cold_cases h1 with hU | ⟨u, a, hT⟩ | hC
  · subst hU; simp [next, anyDir, aE, aN, aW, aS]
  · subst hT
    have rE := receiving_cold (u := u) (h2 .E); have rN := receiving_cold (u := u) (h2 .N)
    have rW := receiving_cold (u := u) (h2 .W); have rS := receiving_cold (u := u) (h2 .S)
    have fE := confl_cold (h2 .E); have fN := confl_cold (h2 .N)
    have fW := confl_cold (h2 .W); have fS := confl_cold (h2 .S)
    have qE := killing_cold (u := u) (h2 .E); have qN := killing_cold (u := u) (h2 .N)
    have qW := killing_cold (u := u) (h2 .W); have qS := killing_cold (u := u) (h2 .S)
    simp [next, anyDir, qE, qN, qW, qS, rE, rN, rW, rS, fE, fN, fW, fS]
  · subst hC
    have kE := killing_cold (u := false) (h2 .E); have kN := killing_cold (u := false) (h2 .N)
    have kW := killing_cold (u := false) (h2 .W); have kS := killing_cold (u := false) (h2 .S)
    simp [next, anyDir, kE, kN, kW, kS, cj]

/-- The guarded step agrees with the unguarded step, cell by cell, always. -/
theorem stepSparse_eq_stepDense (c : Config) : stepSparse c = stepDense c := by
  funext x y
  by_cases h : (hot (c x y) || anyDir (fun d => hot (nbOf c (x, y) d))) = true
  · simp [stepSparse, stepDense, cand, h]
  · have hhot : hot (c x y) = false := by
      cases hc : hot (c x y) <;> simp [hc] at h ⊢
    have hnb : ∀ d, hot (nbOf c (x, y) d) = false := by
      intro d
      cases hd : hot (nbOf c (x, y) d) with
      | false => rfl
      | true =>
          exfalso
          have hone : anyDir (fun e => hot (nbOf c (x, y) e)) = true := by
            cases d <;> simp [anyDir, hd]
          simp [hone] at h
    simp [stepSparse, stepDense, cand, h, next_self_of_cold (c x y) (nbOf c (x, y)) hhot hnb]

/-- Run the guarded simulation for `n` steps. -/
def runSparse : Nat → Config → Config
  | 0, c => c
  | n + 1, c => runSparse n (stepSparse c)

/-- Run the unguarded simulation for `n` steps. -/
def runDense : Nat → Config → Config
  | 0, c => c
  | n + 1, c => runDense n (stepDense c)

/-- Iteration: the guarded and unguarded simulations agree after every step. -/
theorem run_agree : ∀ (n : Nat) (c : Config), runSparse n c = runDense n c
  | 0, c => rfl
  | n + 1, c => by
      rw [runSparse, runDense, stepSparse_eq_stepDense]
      exact run_agree n (stepDense c)

/-- The border guard: a quiescent cell with quiescent neighbours stays quiescent. -/
theorem border_stays_quiescent (c : Config) (x y : Int)
    (h : c x y = .U) (hn : ∀ d, nbOf c (x, y) d = .U) : stepDense c x y = .U := by
  simp [stepDense, next, anyDir, arriving, h, hn]

end Vn29
