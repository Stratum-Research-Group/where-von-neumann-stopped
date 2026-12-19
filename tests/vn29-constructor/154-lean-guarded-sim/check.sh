#!/bin/sh
# VN29-COMPARATOR gate: build the rule, check the statement, check the axioms.
#
# Two things are checked and nothing else:
#   1. the named theorems carry the canonical statement in Statement.lean
#      (Check.lean's `example` lines fail to compile if they do not), and
#   2. the axioms they rest on are within the permitted set.
# It does not count imports and it does not grep for `sorry`: an unfinished proof
# shows up as `sorryAx` in the axiom list and fails here.
set -e
cd "$(dirname "$0")"
LEAN=${LEAN:-lean}
PERMITTED="propext Classical.choice Quot.sound"

echo "toolchain: $($LEAN --version)"
export LEAN_PATH=".:${LEAN_PATH}"
$LEAN -o Vn29Rule.olean Vn29Rule.lean
$LEAN -o Statement.olean Statement.lean

out=$($LEAN Check.lean)
printf '%s\n' "$out"

if printf '%s\n' "$out" | grep -q "uses 'sorry'"; then
  echo "VN29-COMPARATOR: FAIL, the proof is unfinished"
  exit 1
fi

lines=$(printf '%s\n' "$out" | sed -n 's/.*depends on axioms: \[\(.*\)\]/\1/p')
if [ -z "$lines" ] && ! printf '%s\n' "$out" | grep -q "does not depend on any axioms"; then
  echo "VN29-COMPARATOR: FAIL, no axiom line found, the check did not run"
  exit 1
fi

bad=""
count=0
for a in $(printf '%s\n' "$lines" | tr ',' '\n' | sed 's/^ *//; s/ *$//' | grep -v '^$' | sort -u); do
  count=$((count + 1))
  case " $PERMITTED " in
    *" $a "*) ;;
    *) bad="$bad $a" ;;
  esac
done
if [ -n "$bad" ]; then
  echo "VN29-COMPARATOR: FAIL, axioms outside the permitted set:$bad"
  exit 1
fi
echo "VN29-COMPARATOR: PASS, statement matches and the $count axioms used are within [$PERMITTED]"
