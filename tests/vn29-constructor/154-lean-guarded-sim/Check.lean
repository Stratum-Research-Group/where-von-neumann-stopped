/-
VN29-COMPARATOR: the named proof must carry the canonical statement, and it must
rest only on the permitted axioms.

A wrong or weakened statement fails to compile here, because the `example` is
checked against `Statement` definitionally. The axiom set is printed for the
runner to compare; `sorryAx` appears in it if the proof is unfinished, so a
`sorry` cannot pass as a proof.
-/
import Statement

namespace Vn29

-- the statement check: this line is the whole of it
example : Statement := run_agree
example : ColdLemma := next_self_of_cold

-- the axioms the two proofs rest on
#print axioms run_agree
#print axioms next_self_of_cold

end Vn29
