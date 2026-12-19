/-
VN29-RULE-HASH: enumerate all 29^5 neighbourhoods of the Lean rule and hash the
outputs, in the same order the Python side uses, so the two rules can be compared
without proving them equal. Same 64-bit FNV basis and prime, same wrap.
-/
import Vn29Rule

namespace Vn29

def dirNat : Dir → Nat
  | .E => 0
  | .N => 1
  | .W => 2
  | .S => 3

def toNat : St → Nat
  | .U => 0
  | .T u a e => 1 + 8 * (if u then 1 else 0) + 2 * dirNat a + (if e then 1 else 0)
  | .C e ep => 17 + 2 * (if e then 1 else 0) + (if ep then 1 else 0)
  | .S i => 21 + i.val

def dirOf : Nat → Dir
  | 0 => .E
  | 1 => .N
  | 2 => .W
  | _ => .S

def ofNat (n : Nat) : St :=
  if n = 0 then .U
  else if n ≤ 16 then
    .T (decide (1 ≤ (n - 1) / 8)) (dirOf (((n - 1) % 8) / 2)) (decide ((n - 1) % 2 = 1))
  else if n ≤ 20 then
    .C (decide (1 ≤ (n - 17) / 2)) (decide ((n - 17) % 2 = 1))
  else
    match n - 21 with
    | 0 => .S 0
    | 1 => .S 1
    | 2 => .S 2
    | 3 => .S 3
    | 4 => .S 4
    | 5 => .S 5
    | 6 => .S 6
    | _ => .S 7

/-- The encoding round-trips, so the hash covers the states it says it covers. -/
theorem ofNat_toNat (s : St) : ofNat (toNat s) = s := by
  cases s with
  | U => rfl
  | T u a e => cases u <;> cases a <;> cases e <;> rfl
  | C e ep => cases e <;> cases ep <;> rfl
  | S i =>
      obtain ⟨k, hk⟩ := i
      match k, hk with
      | 0, _ => rfl
      | 1, _ => rfl
      | 2, _ => rfl
      | 3, _ => rfl
      | 4, _ => rfl
      | 5, _ => rfl
      | 6, _ => rfl
      | 7, _ => rfl

def hashAll : UInt64 := Id.run do
  let mut h : UInt64 := 1469598103934665603
  for own in [0:29] do
    for n0 in [0:29] do
      for n1 in [0:29] do
        for n2 in [0:29] do
          for n3 in [0:29] do
            let nb : Dir → St := fun d =>
              ofNat (match d with
                     | .E => n0
                     | .N => n1
                     | .W => n2
                     | .S => n3)
            h := h * 1099511628211 + (toNat (next (ofNat own) nb)).toUInt64
  return h

/-- Per-own hashes, so a disagreement can be localised to one state. -/
def hashOwn (own : Nat) : UInt64 := Id.run do
  let mut h : UInt64 := 1469598103934665603
  for n0 in [0:29] do
    for n1 in [0:29] do
      for n2 in [0:29] do
        for n3 in [0:29] do
          let nb : Dir → St := fun d =>
            ofNat (match d with
                   | .E => n0
                   | .N => n1
                   | .W => n2
                   | .S => n3)
          h := h * 1099511628211 + (toNat (next (ofNat own) nb)).toUInt64
  return h

def count : Nat := 29 * 29 * 29 * 29 * 29

end Vn29

def main : IO Unit := do
  IO.println s!"lean count {Vn29.count} hash {Vn29.hashAll}"
  for own in [0:29] do
    IO.println s!"own {own} {Vn29.hashOwn own}"
