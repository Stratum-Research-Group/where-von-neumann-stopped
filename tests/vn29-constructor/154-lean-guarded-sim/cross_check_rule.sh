#!/bin/sh
# VN29-RULE-HASH gate: the Lean rule and vn29.py's rule must agree on all 29^5
# neighbourhoods. Both sides enumerate in the same order and hash the outputs with
# the same 64-bit FNV step, so a single differing neighbourhood changes the hash.
# The Python side takes about 100 s; the Lean side is compiled and takes about 3 s.
set -e
cd "$(dirname "$0")"
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_PATH=".:${LEAN_PATH}"

lake build >/dev/null
lean_line=$(./.lake/build/bin/enum | head -1)
py_line=$(python3 enum_rule_hash.py | head -1)
echo "lean:   $lean_line"
echo "python: $py_line"

lean_hash=$(printf '%s\n' "$lean_line" | sed 's/.*hash //')
py_hash=$(printf '%s\n' "$py_line" | sed 's/.*hash //')
lean_count=$(printf '%s\n' "$lean_line" | sed 's/.*count \([0-9]*\).*/\1/')
py_count=$(printf '%s\n' "$py_line" | sed 's/.*count \([0-9]*\).*/\1/')

if [ "$lean_count" != "20511149" ] || [ "$py_count" != "20511149" ]; then
  echo "VN29-RULE-HASH: FAIL, enumeration incomplete ($lean_count lean, $py_count python, want 20511149)"
  exit 1
fi
if [ "$lean_hash" != "$py_hash" ]; then
  echo "VN29-RULE-HASH: FAIL, the two rules disagree somewhere in the 29^5 neighbourhoods"
  exit 1
fi
echo "VN29-RULE-HASH: PASS, 20511149 neighbourhoods, hash $lean_hash on both sides"
