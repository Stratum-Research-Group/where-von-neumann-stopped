"""The dumb counter.

It runs checks, prints gate lines and counts them. It has no idea what a badge is:
it cannot see a claim, it cannot promote one, and nothing here can withhold one.
That is deliberate. The counter's job is to count; the claims and their badges live
in checker/lib/badge.py and checker/claims/.

A gate line is:

    <gate id>  <label>  <observed>  <expected>  ok|RED

and a control line is printed before the check it guards, always, so that no green
line appears before the control that makes it mean something has gone red.
"""

WIDTH_LABEL = 58
WIDTH_VALUE = 22


def _fmt(gate_id, label, observed, expected, verdict):
    return "%-10s %-*s %*s %*s  %s" % (gate_id, WIDTH_LABEL, label,
                                       WIDTH_VALUE, observed, WIDTH_VALUE, expected, verdict)


class Count:
    def __init__(self):
        self.ok = 0
        self.red = 0
        self.controls_red = 0
        self.controls_green = 0
        self.lines = []

    def add(self, verdict, control=None):
        if control is not None:
            if control.red:
                self.controls_red += 1
            else:
                self.controls_green += 1
        if verdict == "ok":
            self.ok += 1
        else:
            self.red += 1

    def summary(self):
        return ("gates: %d ok, %d red; controls: %d went red, %d did not"
                % (self.ok, self.red, self.controls_red, self.controls_green))


def emit(result, gate_id, count):
    """Print one check: its control first, then the check itself.

    The check's own line is only allowed to print `ok` if its control went red.
    If the control did not, the line prints RED and the check is inadmissible.
    """
    all_red = True
    for k, c in enumerate(result.controls):
        tag = gate_id + "c" + ("" if k == 0 else str(k + 1))
        print(_fmt(tag, "control: " + c.name,
                   "red" if c.red else "green", "red",
                   "ok" if c.red else "RED"))
        if c.detail:
            print("           ^ %s" % c.detail)
        count.add("ok" if c.red else "RED", control=c)
        all_red = all_red and c.red

    if not all_red:
        print(_fmt(gate_id, result.label, "not run", "run",
                   "RED (control did not fail)"))
        count.add("RED")
        return

    verdict = "ok" if result.ok else "RED"
    print(_fmt(gate_id, result.label, result.observed, result.expected, verdict))
    count.add(verdict)
    if result.note:
        print("           ^ %s" % result.note)
    if result.partial:
        print("           ^ partial: visited %d of %d; support capped at bounded"
              % (result.visited, result.domain))
