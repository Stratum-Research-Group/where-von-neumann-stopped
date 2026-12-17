# checker — the claims branch

The counter counts. This branch carries the claims.

`tests/` runs the project's simulations and prints gate lines. It does not know what a
claim is, and this branch does not change it: the counter here is a dumb one, it runs
checks and counts them and it cannot promote or withhold anything. The claims, the
badges, and the rule that earns a badge from evidence live here, in one place, and a new
claim costs a definition rather than a new program.

    python3 checker/chk.py list                 the claims this branch knows
    python3 checker/chk.py claim e0.closure     one claim, its controls, its badge
    python3 checker/chk.py gate                 every claim, counted, exit code
    python3 checker/chk.py selftest             the branch's own machinery, made to go red

## The four badges, and what each one obliges

| badge | obligation |
|---|---|
| `proved` | the claim is discharged over its whole domain: exhaustion over a complete finite space, or a derivation checked case by case. Every case visited, the count printed. |
| `measured` | a run reproduces the claim's number, at a scope that is named. |
| `bounded` | a search over a named finite space that is not the claim's whole domain. The result is a bound within that space, and the space and its size are named. |
| `open` | none of the above: no check, a failed check, a check that cannot fail, or a sweep that did not finish its domain. |

The badge a claim earns is the weakest support among its load-bearing checks. A
corroborating check must pass but cannot lower the badge: a run that confirms a
derivation is not what the derivation rests on. Any failed check, any control that did
not go red, and any partial sweep forces `open`, whatever else passed.

The claim's declared badge is the one the paper prints for it. The gate reports the
comparison as `earned`, `over-claim` or `under-claim`. An over-claim is a fact about the
paper, not a fault in the checker, so it does not change the exit code.

## Two rules the branch enforces rather than documents

**A check that cannot fail is not a check.** Every check carries at least one negative
control: a case that must come back red. The counter prints the control line before the
check line and refuses to print `ok` for a check whose control stayed green. A check
whose control does not fire is inadmissible, contributes nothing, and leaves its claim
open.

**A partial sweep cannot carry a claim over the whole space.** Every check declares its
own domain and reports how much of it it visited. A sweep that visits 5,000,000 of
5,153,632 tuples reports a partial sweep, its support is capped at `bounded`, and a
claim resting only on it is `open`. This is the reason the E0 check prints the count
next to the answer.

`chk.py selftest` proves both rules by construction: three synthetic claims, one with a
failing assertion, one with a control that never fires, one with a partial sweep, all
declaring `proved`. All three have to be refused, and the selftest fails if any comes
back green.

## Adding a claim

A claim is a definition. Put it in `checker/claims/`, import it in
`checker/claims/__init__.py`, and nothing in `lib/` changes.

```python
@registry.claim(
    id="some.claim",
    statement="one sentence a reader could falsify",
    claimed=PROVED,                  # the badge the paper prints
    obligation="what proved obliges here",
    source="paper/where-von-neumann-stopped.md ch. N",
)
def some_claim():
    ...
    return [Result(name="XX-1", label="...", support=PROVED, scope="...",
                   domain=N, visited=N, expected="...", observed="...", ok=True,
                   controls=[Control("a case that must go red", red=...)]),
            ...]
```

## What CHK-1 carries

Here `proved` means exhaustion over a finite domain with the count printed.

| claim | paper | earned | why |
|---|---|---|---|
| `e0.closure` | proved | proved | all 22^5 = 5,153,632 E0-free neighbourhoods visited, 0 successors in E0 |
| `ch9.chaining-rule` | proved | proved | the invariant from the rule over all 2 colours x 4 headings; all five table rows obey the parity rule |
| `ch9.offset-provenance` | measured | measured | one gate body is in the repository (the drawn AND): its offset is derived from the body and the gate runs at that entry |
| `counter.period-law` | measured | measured | loop period 2(w+h)-3 at seven sizes; the switch at L_fwd+L_ret+20 measured on both sides at N = 1, 2, 3, 4 |
| `vn29.table` | proved | proved | all 29^5 = 20,511,149 tuples have a successor; the book's nine printed rows reproduce 9 for 9 |

Two of the five disagree with the paper's own badge, and both are reported as findings
rather than fixed here: `vn29.table` is under-claimed (the table is exhaustive, not
sampled), and nothing is over-claimed.

## The honest gaps

- **Four of chapter 9's five offsets are not re-derived.** Only the drawn AND's body is
  text in the repository. The mirrored NOT, mirrored OR and rotated NOT rows are checked
  against the rule using their printed offsets, which is a check that the table obeys the
  rule and not a check that the offsets are the gates' geometry. `ch9.offset-provenance`
  carries `measured` for exactly that reason.
- **The counter law is measured at four stage counts, not for all N.** `buildN` is the
  branch's generalisation of the repository's `build3`, and it is only allowed to speak
  for other N because `buildN(3)` is cell-for-cell identical to `build3` (CPL-2). The
  repository's own N = 4 build differs from this one (its bus enters one column further
  right, L_ret 90), so the N = 4 row here is a different build from the one the paper
  measured at 187.
- **The table check is as wide as the book's printed table.** Nine rows is the whole of
  page 275's growth table, and it is not a claim about the parts of Figure 9 that the
  book states in prose: kill dominance and the confluent's conjunction are chapter 22's
  batteries' business and this check does not touch them.
- **`proved` here means proof by exhaustion over a finite domain, not a formal proof.**
  Nothing in this branch is a Lean obligation. What it establishes is that a finite claim
  was closed over its whole domain with the count printed, which is what the paper's own
  `proved` badges for these claims rest on.

## Runtime

`chk.py gate` takes about 55 s, most of it the single exhaustive pass over 29^5 tuples
that the E0 claim and the table claim share. `chk.py selftest` takes under a second.
