"""The badge ladder, and the rule that earns a badge from evidence.

A claim is a statement, a badge, and the obligation that badge carries. This module
holds the ladder and the earning rule. It knows nothing about any particular claim:
the claims live in checker/claims/ and are registered through checker/lib/registry.py.

The four badges, and what each one obliges:

    proved    the claim is discharged over its whole domain: exhaustion over a
              complete finite space, or a derivation checked case by case. Every
              case in the domain is visited and the count is printed.
    measured  a run reproduces the claim's number, at a scope that is named.
    bounded   a search over a named finite space that is not the claim's whole
              domain. The result is a bound within that space, and the space and
              its size are named.
    open      none of the above: no check, a failed check, a check that cannot
              fail, or a sweep that did not finish its domain.

Two rules are enforced here rather than left to whoever writes a claim.

  1. A check that cannot fail is not a check. Every check carries a negative
     control, and a control that does not go red makes the check inadmissible.
     An inadmissible check contributes nothing, so a claim resting only on it is
     open.

  2. A partial sweep cannot carry a claim whose domain it does not finish. A
     check reports its domain and how much of it it visited. If it visited less,
     its support is capped at BOUNDED and the claim cannot be proved on it. If a
     claim's whole evidence is partial, the claim is open.

The earning rule is: the badge a claim earns is the weakest support among its
admissible checks, and any inadmissible or failed check forces OPEN. A claim never
earns more than the evidence, and never earns a badge the paper did not claim
without saying so: the comparison is reported as an over-claim or an under-claim.
"""

PROVED = 3
MEASURED = 2
BOUNDED = 1
OPEN = 0

NAMES = {PROVED: "proved", MEASURED: "measured", BOUNDED: "bounded", OPEN: "open"}


def name(badge):
    return NAMES[badge]


class Control:
    """A negative control: a case that must go red for the check to mean anything.

    `red` is true when the control did what a control has to do, which is fail the
    assertion the check makes. A control that passes is a control that cannot
    distinguish anything, and the check it guards is inadmissible.
    """

    def __init__(self, name, red, detail=""):
        self.name = name
        self.red = bool(red)
        self.detail = detail

    def __repr__(self):
        return "Control(%r, red=%r)" % (self.name, self.red)


class Result:
    """One check's outcome, with the evidence that earned it.

    scope    what was searched or run, in words
    domain   the size of the space the check claims to cover, or None if the
             check does not claim coverage
    visited  how many cases of that space were actually visited
    expected what the check asserts
    observed what it saw
    support  the strongest badge this evidence could carry on its own
    """

    def __init__(self, name, label, support, scope, domain, visited,
                 expected, observed, ok, control=None, controls=None, note="",
                 corroborating=False):
        controls = list(controls or [])
        if control is not None:
            controls.append(control)
        if not controls:
            raise ValueError("%s: a check with no negative control is not a check" % name)
        if support not in NAMES:
            raise ValueError("%s: unknown support %r" % (name, support))
        if domain is None:
            raise ValueError("%s: a check must declare its domain (its own scope, "
                             "not the claim's) so a partial run can be caught" % name)
        if visited < 0 or domain < 1:
            raise ValueError("%s: bad domain/visited %r/%r" % (name, domain, visited))
        self.name = name
        self.label = label
        self.support = support
        self.scope = scope
        self.domain = domain
        self.visited = visited
        self.expected = expected
        self.observed = observed
        self.ok = bool(ok)
        self.controls = controls
        self.control = controls[0]
        self.note = note
        # A corroborating check must pass, but it cannot lower the badge: a run that
        # confirms a derivation is not what the derivation rests on.
        self.corroborating = bool(corroborating)

    @property
    def partial(self):
        return self.visited < self.domain

    @property
    def controls_red(self):
        return all(c.red for c in self.controls)

    @property
    def admissible(self):
        return self.controls_red and self.ok and not self.partial

    def support_earned(self):
        """The support this check actually carries, after the two rules."""
        if not self.controls_red:
            return OPEN
        if not self.ok:
            return OPEN
        if self.partial:
            return min(self.support, BOUNDED)
        return self.support


class Verdict:
    def __init__(self, badge, reasons, comparison, problems):
        self.badge = badge
        self.reasons = reasons
        self.comparison = comparison      # "earned" | "over-claim" | "under-claim"
        self.problems = problems          # branch-health problems, not paper findings

    def __repr__(self):
        return "Verdict(%s, %s)" % (name(self.badge), self.comparison)


def earn(claim, results):
    """Turn a claim's results into the badge they earn.

    Returns a Verdict. `problems` lists anything that means the branch itself is
    not sound (a failed check, a control that did not go red, a partial sweep, a
    check with no control). Those make the gate exit non-zero. An over-claim is a
    finding about the paper, not a branch fault, and does not.
    """
    problems = []
    reasons = []

    if not results:
        return Verdict(OPEN, ["no checks attached"], "over-claim" if claim.claimed > OPEN else "earned", [])

    weakest = PROVED
    load_bearing = 0
    for r in results:
        for c in r.controls:
            if not c.red:
                problems.append("%s: control %r did not go red (%s); the check cannot "
                                "fail, so it is inadmissible"
                                % (r.name, c.name, c.detail))
        if not r.ok:
            problems.append("%s: check failed: expected %r, observed %r"
                            % (r.name, r.expected, r.observed))
        if r.partial:
            problems.append("%s: partial sweep, %d of %d cases visited; a partial sweep "
                            "cannot carry a claim over the whole space"
                            % (r.name, r.visited, r.domain))
        if r.corroborating:
            continue
        load_bearing += 1
        weakest = min(weakest, r.support_earned())

    if problems:
        badge = OPEN
    elif load_bearing == 0:
        badge = OPEN
        problems.append("every check is corroborating; nothing carries the claim")
    else:
        badge = weakest
        reasons.append("weakest load-bearing support across %d check%s, %d corroborating"
                       % (load_bearing, "" if load_bearing == 1 else "s",
                          len(results) - load_bearing))

    if badge < claim.claimed:
        comparison = "over-claim"
    elif badge > claim.claimed:
        comparison = "under-claim"
    else:
        comparison = "earned"

    return Verdict(badge, reasons, comparison, problems)
