/-
VN29-STATEMENT: the canonical statement a proof must match, written once and
imported by the check. The check does not count imports or grep for `sorry`: it
makes the compiler compare the named theorem's type with this statement, and it
reads the axiom set the proof actually rests on.
-/
import Vn29Rule

namespace Vn29

/-- The statement: the guarded (sparse) and unguarded (dense) simulations agree
after every number of steps, on every configuration of the infinite grid. -/
def Statement : Prop := ∀ (n : Nat) (c : Config), runSparse n c = runDense n c

/-- The statement of the per-cell lemma the agreement rests on. -/
def ColdLemma : Prop := ∀ (own : St) (nb : Dir → St), hot own = false →
  (∀ d, hot (nb d) = false) → next own nb = own

end Vn29
