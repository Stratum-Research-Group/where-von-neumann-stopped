"""Loading the project's own rule and counter harness.

The branch checks the project's rule; it does not carry a copy of it. Two things are
established before anything is loaded:

  * every vn29.py in the repository is byte-identical, so "the rule" means one thing
    and not nine drifting copies;
  * the counter harness (chain4_measure.py, pp1.py) is imported from the repository's
    own package, unmodified, so the counter measurements are the ones the paper's
    numbers came from and not a re-implementation of them.
"""

import glob
import hashlib
import importlib
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(_HERE))
RULE_DIR = os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity")
COUNTER_DIR = os.path.join(REPO, "tests", "vn29-constructor", "08-n-stage-counter-sizing-law")


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def rule_copies():
    """Every vn29.py under tests/, with its digest. The rule must be one rule."""
    return sorted(glob.glob(os.path.join(REPO, "tests", "**", "vn29.py"), recursive=True))


def verify_rule_is_one_rule():
    copies = rule_copies()
    if not copies:
        raise RuntimeError("no vn29.py found under %s/tests" % REPO)
    digests = {}
    for p in copies:
        digests.setdefault(_sha256(p), []).append(p)
    if len(digests) != 1:
        raise RuntimeError("the rule has drifted: %d distinct vn29.py under tests/"
                           % len(digests))
    return copies[0], next(iter(digests)), len(copies)


_CACHE = {}


def load():
    """Import the project's vn29, pp1 and chain4_measure, once.

    Returns a namespace with vn29, pp1, chain4_measure and the provenance line.
    """
    if _CACHE:
        return _CACHE
    canonical, digest, n = verify_rule_is_one_rule()
    for d in (COUNTER_DIR, RULE_DIR):
        if d not in sys.path:
            sys.path.insert(0, d)
    vn29 = importlib.import_module("vn29")
    if os.path.dirname(os.path.abspath(vn29.__file__)) != RULE_DIR:
        raise RuntimeError("imported vn29 from %s, not from the canonical %s"
                           % (vn29.__file__, RULE_DIR))
    pp1 = importlib.import_module("pp1")
    chain4 = importlib.import_module("chain4_measure")
    _CACHE.update(vn29=vn29, pp1=pp1, chain4_measure=chain4,
                  provenance="%d identical copies of vn29.py, sha256 %s"
                             % (n, digest[:16]))
    return _CACHE
