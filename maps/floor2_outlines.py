"""Floor 2's outlines (the lead's HL2 look, 2026-12-21): two faults against the map rules on every Floor 2 ground and
on the open land between them.

  * Grass squares: the grass laid in patches over dry earth, dirt and gravel came out as boxes and stepped blocks (the
    ground mix lays small round blobs, and merged blobs leave long straight sides).
  * Stepped rock: the rock masses (ground walls, outcrops, the cliffs between the Highlands' steps) have staircase
    outlines of long straight runs, and a straight run repeats the same rock-face piece down its whole length.

This pass runs last of all (maps/layout_floor.py, HOOKS[2]["outlines"]), before Map.finish lays the grass edges and
rock faces, and breaks every straight run longer than RUN tiles:

  * a grass outline is pushed out or pulled in by a tile or two at wandering intervals (ground only: walking is the
    same either way);
  * a rock outline is only ever notched INTO the rock, one or two tiles deep, and only where at least two tiles of
    rock stay behind the notch. Rock is never added, so no lane, spawn, gate, stair or tester route can be blocked.
    Where the rock is the face of a raised hill or step (walkable ground one level up), the notch goes through both
    levels: the raised tile goes and the face under it becomes the ground below, with two raised tiles kept behind.

Besides the long runs, every outline tile is roughened by noise (a tile in or out, now and then two), so a diagonal is
no longer a regular staircase of 2 to 4 tile steps and the face pieces along it are mixed.

Never touched: the town, roads and the tiles beside them, houses and their surroundings, water, named points and spawn
centres (with a margin), ramps, hill tops and anything under raised ground, and any tile with a placed thing on it
(rock tiles: any item at all). Its own random numbers, so the floors built after it keep theirs.
"""
import collections
import random

Z = 7
RUN = 5                                   # longest straight run an outline may keep
WALL = 6                                  # tiles either side of a hunting ground's border no rock notch touches
GRASS = {4526, 4515, 4517, 4518, 4519, 4520, 4521, 4522, 106}
MOUNTAIN = 1128
RIM = 4584                                # the gravel a rock mass's rim stands on (floor2_grounds MASS "rock")
# natural grounds grass may meet and swap with (dirt, dry earth, earth, gravel, rock soil, sand, mud)
NATURAL = {103, 970, 971, 972, 280, 4584, 4394, 4395, 104, 17238}
D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _protected(ctx):
    m = ctx["m"]
    X0, Y0 = ctx["X0"], ctx["Y0"]
    out = set()
    tx, ty, tw, th = ctx["town_rect"]
    out |= {(x, y) for x in range(tx - 2, tx + tw + 2) for y in range(ty - 2, ty + th + 2)}
    for (x, y, z) in m.road_tiles:
        out.add((x, y))
    for (x, y, z) in m.house:
        out |= {(x + a, y + b) for a in range(-2, 3) for b in range(-2, 3)}
    for k, (x, y, z) in m.points.items():
        if X0 <= x < X0 + 300 and Y0 <= y < Y0 + 300:
            out |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for _name, (x, y, z), *_r in m.monsters:
        if X0 <= x < X0 + 300 and Y0 <= y < Y0 + 300:
            out |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for (x, y, z) in m.ramp_tiles:
        out |= {(x + a, y + b) for a in range(-2, 3) for b in range(-2, 3)}
    for (x, y) in ctx.get("house_keep", ()):
        out.add((x, y))
    return out


def _clear_of_things(m, p):
    import scenery as S
    return all(i in S.SCENERY for i, _a in m.items.get(p, []))


def _no_wall(m, p):
    """A ground swap under loose dressing is harmless; under a wall or a fixture it is not."""
    from mapgen import WALL_IDS
    return not any(i in WALL_IDS for i, _a in m.items.get(p, []))


class Outline:
    def set(self, p, g):
        """Change a tile's ground (None takes the tile away), remembering what it was the first time."""
        m = self.m
        if p not in self.was:
            self.was[p] = m.ground.get(p)
        if g is None:
            m.ground.pop(p, None)
        else:
            m.ground[p] = g

    def __init__(self, ctx, z=Z):
        self.m, self.ctx, self.Z = ctx["m"], ctx, z
        self.prot = _protected(ctx)
        # a hunting ground's outer wall stays whole: no rock notch within WALL tiles of its rectangle's border, either
        # side (the walk test fails a ground whose inside can be reached without its gate; a wall's rock faces block
        # only while rock stands next to them, so a notch a few tiles in can open the rim in front of it)
        self.walls = set()
        for gx, gy, gw, gh in ctx.get("grounds") or []:
            for x in range(gx - WALL, gx + gw + WALL):
                for y in range(gy - WALL, gy + gh + WALL):
                    if min(x - gx, gx + gw - 1 - x, y - gy, gy + gh - 1 - y) < WALL:
                        self.walls.add((x, y))
        self.changed = {"grass": 0, "rock": 0, "hill": 0, "rim": 0}
        self.carved = set()
        self.was = self.m.__dict__.setdefault("outline_was", {})   # every tile's ground before this pass changed it

    # -- what a tile is
    def rock(self, t):
        return self.m.ground.get((*t, self.Z)) == MOUNTAIN

    def raised(self, t):
        return (*t, self.Z - 1) in self.m.ground

    def floor(self, t):
        g = self.m.ground.get((*t, self.Z))
        return g is not None and g != MOUNTAIN and not self.raised(t)

    # -- the changes
    def carve(self, cells, behind, floor_g):
        """Notch rock `cells` (outermost first) to the ground below, keeping `behind` (two tiles further in) as rock or
        raised ground. Raised cells lose their upper tile too. False (nothing changed) when any tile may not change."""
        m = self.m
        if floor_g is None or floor_g == MOUNTAIN:
            return False
        up = any(self.raised(c) for c in cells)
        for c in cells:
            if c in self.prot or c in self.walls or not self.rock(c) or m.items.get((*c, self.Z)) or (*c, self.Z) in m.road_tiles:
                return False
            if self.raised(c):
                q = (*c, self.Z - 1)
                if q not in m.hilltops or (*c, self.Z - 2) in m.ground or q in m.road_tiles or q in m.ramp_tiles \
                        or not _clear_of_things(m, q):
                    return False
            elif up:
                return False                     # a notch is all one kind: rock alone, or hill face and top together
        for b in behind:
            if not self.rock(b) or (up and (*b, self.Z - 1) not in m.hilltops):
                return False
        for c in cells:
            if self.raised(c):
                q = (*c, self.Z - 1)
                self.set(q, None)
                m.items.pop(q, None)
                m.hilltops.discard(q)
                self.changed["hill"] += 1
            self.set((*c, self.Z), floor_g)
            self.carved.add(c)
            self.changed["rock"] += 1
        return True

    def grass_in(self, cells, earth):
        m = self.m
        if earth not in NATURAL:
            return False
        if not all(m.ground.get((*c, self.Z)) in GRASS and c not in self.prot and not self.raised(c)
                   and _no_wall(m, (*c, self.Z)) for c in cells):
            return False
        for c in cells:
            self.set((*c, self.Z), earth)
            self.changed["grass"] += 1
        return True

    def grass_out(self, cells, grass):
        m = self.m
        if not all(m.ground.get((*c, self.Z)) in NATURAL and c not in self.prot and not self.raised(c)
                   and _no_wall(m, (*c, self.Z)) for c in cells):
            return False
        for c in cells:
            self.set((*c, self.Z), grass)
            self.changed["grass"] += 1
        return True

    def notch(self, group, edge, step, depth, rng):
        """One notch at an outline tile `edge` whose open side is `step` away (step = (dx, dy) pointing out)."""
        out = (edge[0] + step[0], edge[1] + step[1])
        inward = [(edge[0] - step[0] * d, edge[1] - step[1] * d) for d in range(depth)]
        behind = [(edge[0] - step[0] * d, edge[1] - step[1] * d) for d in (depth, depth + 1)]
        g_out = self.m.ground.get((*out, self.Z))
        if group == "rock":
            if self.Z != Z:
                return False                     # (raised ground: grass outlines only)
            for d in range(1, 4):                # past the gravel rim the rock faces stand on, to the real floor
                g = self.m.ground.get((edge[0] + step[0] * d, edge[1] + step[1] * d, self.Z))
                if g is not None and g not in (RIM, MOUNTAIN):
                    g_out = g
                    break
            return self.carve(inward, behind, g_out)
        if rng.random() < 0.5:
            return self.grass_in(inward, g_out)
        return self.grass_out([(edge[0] + step[0] * (1 + d), edge[1] + step[1] * (1 + d)) for d in range(depth)],
                              self.m.ground.get((*edge, self.Z)))

    # -- the passes
    def outline_tiles(self, box):
        x0, y0, x1, y1 = box
        m = self.m
        out = []
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g = m.ground.get((x, y, self.Z))
                if g in GRASS and not self.raised((x, y)):
                    for d in D4:
                        if m.ground.get((x + d[0], y + d[1], self.Z)) in NATURAL and not self.raised((x + d[0], y + d[1])):
                            out.append(("grass", (x, y), d))
                            break
                elif g == MOUNTAIN and self.Z == Z:
                    for d in D4:
                        if self.floor((x + d[0], y + d[1])):
                            out.append(("rock", (x, y), d))
                            break
        return out

    def corners(self, box, seed):
        """A staircase's outer corners cut back: a tile of the group open on two sides at right angles goes (rock) or
        swaps (grass), so a diagonal becomes a run of single steps the face and edge pieces draw as a slope."""
        rng = random.Random(seed)
        m = self.m
        x0, y0, x1, y1 = box
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g = m.ground.get((x, y, self.Z))
                rock = g == MOUNTAIN and self.Z == Z
                if not rock and (g not in GRASS or self.raised((x, y))):
                    continue
                open_ = [d for d in D4 if (self.floor((x + d[0], y + d[1])) if rock
                                          else m.ground.get((x + d[0], y + d[1], self.Z)) in NATURAL
                                          and not self.raised((x + d[0], y + d[1])))]
                if len(open_) != 2 or open_[0][0] == -open_[1][0] and open_[0][1] == -open_[1][1]:
                    continue
                if rng.random() > 0.75:
                    continue
                a, b = open_
                if rock:
                    behind = [(x - a[0] - b[0], y - a[1] - b[1]), (x - 2 * a[0] - b[0], y - 2 * a[1] - b[1]),
                              (x - a[0], y - a[1]), (x - b[0], y - b[1])]
                    self.carve([(x, y)], behind, m.ground.get((x + a[0], y + a[1], self.Z)))
                else:
                    self.grass_in([(x, y)], m.ground.get((x + a[0], y + a[1], self.Z)))

    def roughen(self, box, seed):
        import scenery as S
        rng = random.Random(seed)
        for group, edge, step in self.outline_tiles(box):
            v = S.noise(edge[0] * 1.7, edge[1] * 1.7, seed)
            if v > (0.45 if group == "grass" else 0.55):
                self.notch(group, edge, step, 2 if v > 0.8 else 1, rng)

    def break_runs(self, box, seed):
        rng = random.Random(seed)
        inside = lambda t: box[0] <= t[0] <= box[2] and box[1] <= t[1] <= box[3]
        for _pass in range(4):
            runs = _runs(self.m, box, inside, self.Z, grass_only=self.Z != Z)
            if not runs:
                return
            for group, length, horiz, side, a, start in runs:
                k = start + rng.randint(1, 3)
                while k <= start + length - 2:
                    edge = (k, a) if horiz else (a, k)
                    step = (0, side) if horiz else (side, 0)
                    depth = 2 if rng.random() < 0.4 else 1
                    for w in range(2 if rng.random() < 0.35 else 1):
                        e = (edge[0] + (w if horiz else 0), edge[1] + (0 if horiz else w))
                        self.notch(group, e, step, depth, rng)
                    k += rng.randint(3, 5)


    def tidy_rims(self):
        """The gravel a rock mass's faces stand on, left bare where a notch moved the rock away from it: it becomes
        the floor round it (else it shows as a flat grey square)."""
        m = self.m
        near = {(x + a, y + b) for (x, y) in self.carved for a in range(-3, 4) for b in range(-3, 4)}
        for _ in range(2):
            for (x, y) in sorted(near):
                p = (x, y, self.Z)
                if m.ground.get(p) != RIM or (x, y) in self.prot or p in m.road_tiles or not _no_wall(m, p) \
                        or self.raised((x, y)):
                    continue
                if any(m.ground.get((x + a, y + b, self.Z)) == MOUNTAIN for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    continue
                around = collections.Counter(m.ground.get((x + a, y + b, self.Z)) for a in (-1, 0, 1) for b in (-1, 0, 1))
                for g, _n in around.most_common():
                    if g is not None and g not in (RIM, MOUNTAIN):
                        self.set(p, g)
                        self.changed["rim"] += 1
                        break


def _runs(m, box, inside, z=Z, grass_only=False):
    """Every straight run of a group's outline, longer than RUN: (group, length, horiz, side, line, start). The rock
    group is rock at the floor's level, raised or not; the other side is walkable ground at that level."""
    x0, y0, x1, y1 = box
    out = []
    for group in (("grass",) if grass_only else ("grass", "rock")):
        isg = (lambda g: g in GRASS) if group == "grass" else (lambda g: g == MOUNTAIN)
        other = (lambda g: g in NATURAL) if group == "grass" else (lambda g: g is not None and g != MOUNTAIN)
        for horiz in (True, False):
            for side in (1, -1):
                for a in (range(y0, y1 + 1) if horiz else range(x0, x1 + 1)):
                    run, start = 0, None
                    seq = list(range(x0, x1 + 1) if horiz else range(y0, y1 + 1)) + [None]
                    for b in seq:
                        ok = False
                        if b is not None:
                            t = (b, a) if horiz else (a, b)
                            n = (b, a + side) if horiz else (a + side, b)
                            if inside(t) and inside(n) and (*n, z - 1) not in m.ground:
                                gt, gn = m.ground.get((*t, z)), m.ground.get((*n, z))
                                ok = isg(gt) and other(gn) and (group == "rock" or (*t, z - 1) not in m.ground)
                        if ok:
                            if not run:
                                start = b
                            run += 1
                        else:
                            if run > RUN:
                                out.append((group, run, horiz, side, a, start))
                            run = 0
    return out


def build(ctx):
    X0, Y0 = ctx["X0"], ctx["Y0"]
    box = (X0, Y0, X0 + 299, Y0 + 299)
    o = Outline(ctx)
    o.corners(box, 2120)
    o.roughen(box, 2121)
    o.break_runs(box, 2122)
    o.tidy_rims()
    up = Outline(ctx, Z - 1)                     # the raised steps' own surface: its grass and rock soil
    up.was, up.prot = o.was, o.prot
    up.corners(box, 2123)
    up.roughen(box, 2124)
    up.break_runs(box, 2125)
    o.changed["grass"] += up.changed["grass"]
    left = _runs(o.m, box, lambda t: box[0] <= t[0] <= box[2] and box[1] <= t[1] <= box[3])
    c = o.changed
    print(f"Floor 2 outlines: {c['grass']} grass tiles moved, {c['rock']} rock tiles notched ({c['hill']} of them hill "
          f"edges, both levels), {c['rim']} bare rim tiles given the floor round them; {sum(1 for r in left if r[0] == 'grass')} grass and {sum(1 for r in left if r[0] == 'rock')} "
          f"rock runs over {RUN} tiles left (protected places)")
    import floor2_finish                         # the bare rooms, caves and yards furnished; the ramps kept whole (2026-12-23)
    floor2_finish.build(ctx)
    return c
