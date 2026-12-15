"""Claim registration.

A claim is a definition, not a program. To add one, write a function that returns
a list of badge.Result objects and decorate it:

    from checker.lib.badge import PROVED
    from checker.lib.registry import claim

    @claim(
        id="some.claim",
        statement="one sentence, in the form a reader could falsify",
        claimed=PROVED,                 # the badge the paper prints for it
        obligation="what proved obliges here",
        source="paper/where-von-neumann-stopped.md, chapter N",
    )
    def some_claim():
        ...
        return [Result(...), ...]

That is the whole cost of the next claim: a definition and its checks. Nothing in
checker/lib/ changes, and the counter does not learn anything new.
"""

REGISTRY = []


class Claim:
    def __init__(self, id, statement, claimed, obligation, source, fn):
        self.id = id
        self.statement = statement
        self.claimed = claimed
        self.obligation = obligation
        self.source = source
        self.fn = fn

    def run(self):
        return self.fn()

    def __repr__(self):
        return "Claim(%s)" % self.id


def claim(id, statement, claimed, obligation, source):
    def deco(fn):
        if any(c.id == id for c in REGISTRY):
            raise ValueError("duplicate claim id %r" % id)
        REGISTRY.append(Claim(id, statement, claimed, obligation, source, fn))
        return fn
    return deco


def get(claim_id):
    for c in REGISTRY:
        if c.id == claim_id:
            return c
    raise KeyError(claim_id)


def all_claims():
    return list(REGISTRY)
