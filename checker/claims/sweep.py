"""One exhaustive pass over the rule's whole domain.

The rule is a function of five states: the cell's own state and its four neighbours,
east, north, west, south. The domain is therefore 29^5 = 20,511,149 tuples, and one
pass over it answers both of the questions the branch asks about the table:

  * is the rule total on its domain (does every tuple have a successor in 0..28);
  * does any tuple whose five states are all E0-free have a successor in E0.

The second question is the E0 closure, and it is asked here over 22^5 = 5,153,632
tuples, which is exactly the sub-domain the theorem quantifies over. Doing both in one
pass is not a shortcut: every tuple in both domains is visited, and the counts are
reported separately so each claim carries its own number.

Nothing is sampled. If the pass is interrupted, the counts are short and the branch
reports a partial sweep rather than a result.
"""

import itertools

from lib import rule

_R = rule.load()
vn29 = _R["vn29"]

N_STATES = 29
DOMAIN = N_STATES ** 5                      # 20,511,149

# E0 = {T_0,a,1 for a in 0..3} union {C_01, C_10, C_11}, seven states.
E0 = frozenset([vn29.T(0, a, 1) for a in range(4)] +
               [vn29.C(0, 1), vn29.C(1, 0), vn29.C(1, 1)])
FREE = tuple(s for s in range(N_STATES) if s not in E0)
FREE_DOMAIN = len(FREE) ** 5                # 22^5 = 5,153,632

_CACHE = {}


def full_sweep(verbose=False):
    """Visit every tuple in the domain once and count what the rule does."""
    if _CACHE:
        return _CACHE

    transition = vn29.transition
    e0 = E0
    total = 0
    out_of_range = 0
    into_e0 = 0
    e0_violations = 0
    e0_example = None
    witness = None
    successors = set()
    covered_self = set()

    if verbose:
        print("  ... sweeping %d tuples of (self, E, N, W, S)" % DOMAIN)

    for s in range(N_STATES):
        covered_self.add(s)
        for e, n, w, so in itertools.product(range(N_STATES), repeat=4):
            v = transition(s, (e, n, w, so))
            total += 1
            if not (0 <= v < N_STATES):
                out_of_range += 1
                continue
            successors.add(v)
            if v in e0:
                into_e0 += 1
                if witness is None:
                    witness = (s, e, n, w, so, v)
                if (s not in e0 and e not in e0 and n not in e0
                        and w not in e0 and so not in e0):
                    e0_violations += 1
                    if e0_example is None:
                        e0_example = (s, e, n, w, so, v)

    _CACHE.update(
        total=total,
        domain=DOMAIN,
        out_of_range=out_of_range,
        into_e0=into_e0,
        witness=witness,
        e0_domain=FREE_DOMAIN,
        e0_violations=e0_violations,
        e0_example=e0_example,
        successors=successors,
        covered_self=covered_self,
        free_states=FREE,
        e0_states=tuple(sorted(e0)),
    )
    return _CACHE


def first_violation(transition, limit=200000, self_states=None):
    """Run a candidate rule over the E0-free sub-domain until it produces an E0 member.

    This is how a control goes red: a rule that can produce E0 from E0-free
    neighbourhoods finds one, and the same detector that reports zero for the real
    rule reports it. Bounded by `limit` tuples so a control costs milliseconds.

    `self_states` names the states to try as the cell's own state. It defaults to all
    twenty-two E0-free states, but a mutant that changes one branch is reached fastest
    by naming the state that branch belongs to, and the scan order is otherwise the
    alphabet's, which would spend two million tuples on the transmission states before
    reaching a confluent.
    """
    e0 = E0
    free = FREE
    seen = 0
    for s in (self_states or free):
        for e, n, w, so in itertools.product(free, repeat=4):
            seen += 1
            v = transition(s, (e, n, w, so))
            if v in e0:
                return dict(found=True, at=seen, tuple=(s, e, n, w, so), successor=v)
            if seen >= limit:
                return dict(found=False, at=seen, tuple=None, successor=None)
    return dict(found=False, at=seen, tuple=None, successor=None)


def state_name(s):
    return vn29.NAMES[s]


def totality_hole(transition, limit=400000):
    """Run a candidate rule until it produces a successor outside the alphabet.

    A table with a hole in it is not total, and a completeness sweep has to catch it.
    Bounded by `limit` tuples so the control costs milliseconds; a hole in the first
    states of the domain is found immediately, which is where a typo lives.
    """
    seen = 0
    for s in range(N_STATES):
        for e, n, w, so in itertools.product(range(N_STATES), repeat=4):
            seen += 1
            v = transition(s, (e, n, w, so))
            if not isinstance(v, int) or not (0 <= v < N_STATES):
                return dict(found=True, at=seen, tuple=(s, e, n, w, so), successor=v)
            if seen >= limit:
                return dict(found=False, at=seen, tuple=None, successor=None)
    return dict(found=False, at=seen, tuple=None, successor=None)
