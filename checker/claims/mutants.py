"""Deliberately wrong readings of the rule, kept here so they can be used as controls.

Each mutant differs from the real rule in exactly one place, and says which. They exist
for one purpose: to be run through the same detector as the real rule and come back
red. A detector that cannot see a mutant cannot see a defect either, so a green line
from it means nothing.

Every mutant delegates to vn29.transition for everything it does not deliberately
change, so a mutant cannot accidentally be a different rule in some other respect.
"""

from lib import rule

vn29 = rule.load()["vn29"]


def confluent_forces_excitation(s, nb):
    """Wrong reading: the confluent's first delay register is dropped.

    The confluent is C_{e e'} with two units of delay. This reading returns C_{1 e'}
    always, so a quiescent confluent reports present excitation and its successors
    land in E0 from E0-free neighbourhoods.
    """
    v = vn29.transition(s, nb)
    if vn29.is_C(s) and v != vn29.U:
        return vn29.C(1, vn29.c_parts(v)[1])
    return v


def quiescent_confluent_excites(s, nb):
    """Wrong reading: a confluent excites its neighbours whether or not it is excited.

    The rule has a confluent emit only when its present-excitation register is set.
    This reading drops that condition, so a T cell beside a quiescent confluent is
    excited and T_{0,a,1} appears from E0-free neighbourhoods.
    """
    v = vn29.transition(s, nb)
    if vn29.is_T(s):
        u, a, e = vn29.t_parts(s)
        if e == 0:
            for i, n in enumerate(nb):
                if vn29.is_C(n) and a != vn29.NB_ORDER[i]:
                    return vn29.T(u, a, 1)
    return v


def sensitized_index_off_by_one(s, nb):
    """A missing case: U receiving an excitation returns S(8), which is 29, not a state.

    This is the shape of a table with a hole in it: a branch that produces a value
    outside the alphabet. A completeness sweep has to catch it.
    """
    if s == vn29.U:
        for i, n in enumerate(nb):
            if vn29.is_T(n):
                _u, _a, e = vn29.t_parts(n)
                if e == 1 and _a == vn29.OPP[vn29.NB_ORDER[i]]:
                    return 29
    return vn29.transition(s, nb)


def growth_tree_wrong_last_case(s, nb):
    """Wrong reading: 1111 grows special-down instead of the confluent.

    S_11 on a set bit goes to T_130 rather than C_00. This is the kind of reading that
    still grows, still passes pulses, and is caught only by the book's own table.
    """
    if s == vn29.S_11:
        bit = 0
        for i, n in enumerate(nb):
            if vn29.is_T(n):
                _u, _a, e = vn29.t_parts(n)
                if e == 1 and _a == vn29.OPP[vn29.NB_ORDER[i]]:
                    bit = 1
                    break
        if bit == 1:
            return vn29.T(1, 3, 0)
    return vn29.transition(s, nb)


def no_turn_rule(x, y, d, black):
    """A walker that flips and steps without turning. For the parity invariant."""
    return d
