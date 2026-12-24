#!/bin/sh
# Negative controls for the comparator gate. Both must be REJECTED.
#   1. a false statement (the sparse and dense runs are not definitionally equal)
#   2. an unfinished proof (sorry), which shows up as sorryAx in the axiom list
set -e
cd "$(dirname "$0")"
LEAN=${LEAN:-lean}
export LEAN_PATH=".:${LEAN_PATH}"

cat > /tmp/neg_false.lean <<'EOF'
import Statement
example : Vn29.Statement := fun n c => rfl
EOF
if $LEAN /tmp/neg_false.lean >/tmp/neg_false.out 2>&1; then
  echo "NEG-1 FAIL: a false statement was accepted"
  exit 1
fi
echo "NEG-1 ok: a false statement is rejected"

cat > /tmp/neg_sorry.lean <<'EOF'
import Statement
theorem bogus : Vn29.Statement := by sorry
#print axioms bogus
EOF
out=$($LEAN /tmp/neg_sorry.lean 2>&1)
if printf '%s\n' "$out" | grep -q "sorryAx"; then
  echo "NEG-2 ok: an unfinished proof carries sorryAx in its axiom set"
else
  echo "NEG-2 FAIL: an unfinished proof did not report sorryAx"
  exit 1
fi
echo "NEGATIVE CONTROLS: PASS (the gate can reject)"
