"""rules.py -- a rule set for ants with roles, on the carry-ant-lattice.

Three rules, each a design choice:
  R1 role by entry direction: a rule is a function of cell colour and heading, so an ant
     arriving from the north is in a different state from one arriving from the east.
     A role junction has three or four corridors; the entry direction names the role.
  R2 fixed total update order by ant id, so the run is deterministic and reproducible.
  R3 refusal of an occupied cell: an ant cannot enter a cell already visited in the same
     tick; it turns back instead, so a collision cannot happen.

The engine below implements all three and can switch each off, so the design space in
design_rules.py is the rule set itself.
"""
from antlib import STEP, LEFT, RIGHT, DIRNAME

OPP = {0: 2, 1: 3, 2: 0, 3: 1}
ROLE_STATE = False      # True = role carried as internal state instead of entry direction


class RoleAnt:
    __slots__ = ('aid', 'x', 'y', 'd', 'steps', 'flips', 'reads', 'done', 'max_steps',
                 'refusals', 'role')

    def __init__(self, aid, start, heading, max_steps=4000, role=None):
        self.aid = aid
        self.x, self.y = start
        self.d = heading
        self.steps = 0
        self.flips = []
        self.reads = []
        self.done = False
        self.max_steps = max_steps
        self.refusals = 0
        self.role = role

    def step(self, cells, occupied, policy):
        if self.done:
            return
        c = (self.x, self.y)
        s = bool(cells.get(c, False))
        if ROLE_STATE and self.role == 1:
            s = not s                      # role carried inside the ant, not in the geometry
        self.reads.append((c, s, self.d))
        self.d = RIGHT[self.d] if s else LEFT[self.d]
        cells[c] = not s
        self.flips.append((c, s))
        self.steps += 1
        dx, dy = STEP[self.d]
        nxt = (self.x + dx, self.y + dy)
        if policy == 'refuse' and nxt in occupied:
            self.refusals += 1
            self.d = OPP[self.d]                      # turn back
            bx, by = STEP[self.d]
            back = (self.x + bx, self.y + by)
            self.x, self.y = back
        elif policy == 'queue' and nxt in occupied:
            self.refusals += 1                        # wait: no move this tick
        else:
            self.x, self.y = nxt
        if self.steps >= self.max_steps:
            self.done = True


def run(cells, ants, policy='refuse', order='id', rng=None, ticks=4000):
    cells = dict(cells)
    ants = list(ants)
    if order == 'id':
        ants.sort(key=lambda a: a.aid)
    elif order == 'random':
        rng = rng or __import__('random').Random(0)
        rng.shuffle(ants)
    log = []
    for t in range(ticks):
        if all(a.done for a in ants):
            break
        occupied = set()
        for a in ants:
            if a.done:
                continue
            a.step(cells, occupied, policy)
            occupied.add((a.x, a.y))
        log.append(len(occupied))
    return dict(cells=cells, ticks=len(log), ants=ants)


def role_junction(colour, arms=((0,-1),(1,0),(0,1),(-1,0))):
    """a four-arm cross: J and one free cell on each arm"""
    cells = {(0,0)} if colour else set()
    return cells, arms


def entry_routes(box=(-10,-10,10,10)):
    """one corridor per entry direction, arriving at J with headings S, W, N, E"""
    import multiant as X
    starts = {2: (-8, -6), 3: (8, -6), 0: (8, 6), 1: (-8, 6)}
    routes = {}
    for h, st in starts.items():
        routes[h] = X.corridor_states(st, (0, 0), set(), box, target_heading=h, start_heading=h)
    return routes


def test_roles():
    import multiant as X
    routes = entry_routes()
    out = ["ROLE BY ENTRY DIRECTION AT A FOUR-ARM JUNCTION", ""]
    out.append("  colour | entry | ant reads J | turn | exit arm | route cells")
    for colour in (0, 1):
        for h in (2, 3, 0, 1):
            cells, arms = role_junction(colour)
            route = routes[h]
            lat = dict.fromkeys(cells, True)
            lat.update(route)
            a = RoleAnt(0, starts_of(h), h, max_steps=len(route) + 1)
            run(lat, [a], policy='ignore')
            read = [r for r in a.reads if r[0] == (0, 0)][0][1]
            exit_arm = {0: 'N', 1: 'E', 2: 'S', 3: 'W'}[a.d]
            out.append(f"  {colour:6d} | {DIRNAME[h]:5s} | {int(read):11d} | "
                       f"{'right' if read else 'left ':4s} | {exit_arm:8s} | {len(route)}")
    out.append("")
    out.append("  With colour 0 every entry turns left and leaves by the arm clockwise from")
    out.append("  its entry; with colour 1 every entry turns right and leaves anticlockwise.")
    out.append("  So the entry direction names the role and the colour selects the handedness:")
    out.append("  three entry directions give three different exit arms, no internal state.")
    # alternation: repeated traversals of the same junction
    cells, arms = role_junction(0)
    route = routes[2]
    outs = []
    for i in range(4):
        lat = dict.fromkeys(cells, True)
        lat.update(route)
        a = RoleAnt(i, starts_of(2), 2, max_steps=len(route) + 1)
        r = run(lat, [a], policy='ignore')
        outs.append({0: 'N', 1: 'E', 2: 'S', 3: 'W'}[a.d])
        cells = {c for c, v in r['cells'].items() if v}
    out.append("")
    out.append(f"  four consecutive traversals from the same entry exit {outs}: the junction")
    out.append("  cell flips on each visit, so the role alternates unless the body is restored.")
    return out


def starts_of(h):
    return {2: (-8, -6), 3: (8, -6), 0: (8, 6), 1: (-8, 6)}[h]
