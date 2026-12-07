"""Places of their own inside the hunting grounds that shared one plan (roadmap MW4, map review F7; the finished-place
checker's TWIN pairs). Every ground is built on the same skeleton (maps/wilds.py: loops round solid cores, a cross),
so Wolf Copse, Thornsnap Hollow, the Bramble Run, the Bandit Road and Smugglers' Ridge read alike. Here each of them gets
two or three side places dug into its solid cores off its own trails, where it alone puts them, and furnished as what
that ground is: the smugglers' cache camp and lookout on the Ridge, the toll post and a broken waggon on the Bandit
Road, berry glades on the Bramble Run, thorn-choked hollows with old bones in Thornsnap Hollow, a wolf den and a
hunter's lost camp in Wolf Copse.

Function first: a side place opens off a trail by a short passage and never puts anything on a trail, stays four
tiles inside the ground's outer wall and twelve from its gate, keeps clear of monster groups, and holds no monsters; the
walk test and the danger limits (tools/hunt_check.py) are run on the result. Only digs into solid cores, never fills.
"""
import math
import random

import dungeon as DG
import scenery as S
import spire_foot as SF

PLACES = {   # ground: [(where in the ground, as a fraction across and down its rectangle), size, what]
    "smugglers_ridge": [((0.25, 0.3), 4, "cache"), ((0.72, 0.62), 3, "lookout"), ((0.5, 0.82), 3, "cache")],
    "bandit_road": [((0.7, 0.25), 4, "toll"), ((0.3, 0.7), 4, "waggon")],
    "bramble_run": [((0.35, 0.35), 4, "berries"), ((0.68, 0.72), 4, "berries"), ((0.2, 0.75), 3, "berries")],
    "thornsnap_hollow": [((0.3, 0.6), 4, "hollow"), ((0.75, 0.35), 3, "hollow")],
    "wolf_copse": [((0.65, 0.3), 4, "den"), ((0.3, 0.68), 3, "camp")],
}


def _dress(m, kind, cells, z, rng):
    centre = sorted(cells)[len(cells) // 2]
    inner = [t for t in cells if all((t[0] + a, t[1] + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1))]
    rim = [t for t in cells if t not in inner]

    def put(t, iid):
        if not m.items.get((t[0], t[1], z)):
            SF._put(m, t[0], t[1], z, iid)
    if kind == "cache":
        m.ground[(centre[0], centre[1], z)] = 103
        put(centre, 1996)
        for t in inner[::3][:6]:
            put(t, rng.choice(SF.CRATES + [SF.BARREL]))
        m.sign(*(rim[0] if rim else centre), z, "A smugglers' cache, half emptied in a hurry. Whoever comes back for the rest "
               "will not want company.") if rim and not m.items.get((rim[0][0], rim[0][1], z)) else None
    elif kind == "lookout":
        put(centre, SF.BANNER)
        for t in inner[::4][:3]:
            put(t, SF.BENCH)
    elif kind == "toll":
        for t in inner[::3][:4]:
            put(t, rng.choice([5543, SF.BARREL] + SF.CRATES))
        put(centre, 1996)
    elif kind == "waggon":
        put(centre, 5543)
        for t in inner[::4][:4]:
            put(t, rng.choice(SF.CRATES + [3114, 3115]))
    elif kind == "berries":
        for t in rim[::2]:
            put(t, rng.choice([3681, 3699, 3700]))
        for t in inner[::2]:
            put(t, rng.choice(S.FLOWERS))
    elif kind == "hollow":
        for t in rim[::2]:
            put(t, rng.choice(S.THORNS))
        for t in inner[::3]:
            put(t, rng.choice(DG.BONES + S.TREES_DEAD[:1]))
    elif kind == "den":
        for t in inner[::2]:
            put(t, rng.choice(SF.STRAW))
        put(centre, SF.NEST[0])
        for t in inner[1::4]:
            put(t, rng.choice(DG.BONES))
    elif kind == "camp":
        put(centre, 1996)
        for t, i in zip(inner[::3], (SF.BENCH, SF.BARREL, 3114)):
            put(t, i)


def build(m, z=7):
    import wilds
    block = wilds.blockers()
    rng = random.Random(7337)
    done = {}
    for L in getattr(m, "wilds", []):
        if L["id"] not in PLACES or L["c"].get("floor", 1) != 1:
            continue
        xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        gate = list(L["gate"])
        groups = [(p[0], p[1]) for _n, p, *_r in m.monsters if p[2] == z and x0 <= p[0] <= x1 and y0 <= p[1] <= y1]
        opened = 0
        for (fx, fy), r, kind in PLACES[L["id"]]:
            cx, cy = int(x0 + fx * (x1 - x0)), int(y0 + fy * (y1 - y0))
            blob = {(x, y) for x in range(cx - r - 1, cx + r + 2) for y in range(cy - r - 1, cy + r + 2)
                    if ((x - cx) / (r + 0.5)) ** 2 + ((y - cy) / (r * 0.8 + 0.5)) ** 2 <= 1.0 + 0.25 * math.sin(x * 1.7 + y)}
            if any(not (x0 + 4 <= x <= x1 - 4 and y0 + 4 <= y <= y1 - 4) for x, y in blob):
                continue
            if any(abs(x - gx) + abs(y - gy) < 12 for x, y in blob for gx, gy in gate):
                continue
            if any(abs(x - sx) <= 3 and abs(y - sy) <= 3 for x, y in blob for sx, sy in groups):
                continue
            solid = [t for t in blob if not wilds.walkable(m, (t[0], t[1], z), block)]
            if len(solid) < len(blob) * 0.7:
                continue                                   # not a core here: leave it
            # one way in: the open trail tile nearest the blob's centre, joined by a short passage
            ring = {(x + a, y + b) for x, y in blob for a in range(-4, 5) for b in range(-4, 5)} - blob
            trail = [t for t in ring if (t[0], t[1], z) in m.ground and wilds.walkable(m, (t[0], t[1], z), block)
                     and t in L["open"]]
            if not trail:
                continue
            tx, ty = min(trail, key=lambda t: (t[0] - cx) ** 2 + (t[1] - cy) ** 2)
            path, (px, py) = set(), (tx, ty)
            while (px, py) not in blob:
                px += (cx > px) - (cx < px) if abs(cx - px) >= abs(cy - py) else 0
                py += (cy > py) - (cy < py) if abs(cy - py) > abs(cx - px) - 1 and (px, py) not in blob else 0
                path.add((px, py))
                if len(path) > 12:
                    break
            cells = blob | path
            ground = m.ground.get((tx, ty, z))
            for x, y in cells:
                m.items.pop((x, y, z), None)
                g = m.ground.get((x, y, z))
                if g is None or g in (1128, 4597, 4609, 4610) or g in range(4597, 4645) or g in (4680, 4740, 4741):
                    m.ground[(x, y, z)] = ground if ground else m.pick("grass")
            L["open"] |= cells
            _dress(m, kind, sorted(blob), z, rng)
            opened += 1
        done[L["id"]] = opened
    return done


def trails(m, z=7, share=0.045):
    """The trails were plain ribbons of one ground: a light scatter of walkable things along every ground's open tiles
    (pebbles and old bones on dirt and gravel, wild flowers on grass, a fern at the edges), never at the gate, a sign,
    a named point or a monster group's spot."""
    import wilds
    rng = random.Random(7338)
    block = wilds.blockers()
    n = 0
    for L in getattr(m, "wilds", []):
        if L["c"].get("floor", 1) != 1:
            continue
        keep = set()
        for gx, gy in L["gate"]:
            keep |= {(gx + a, gy + b) for a in range(-4, 5) for b in range(-4, 5)}
        keep |= set(DG.keep_clear(m, z, spawn_r=1))
        pool = wilds.WALKOVER.get(wilds.TRAIL_GROUND.get(L["c"].get("trail"), "dirt"), S.STONES)
        for x, y in sorted(L["open"]):
            p = (x, y, z)
            if (x, y) in keep or m.items.get(p) or p not in m.ground:
                continue
            edge = any(not wilds.walkable(m, (x + a, y + b, z), block) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if rng.random() < (share * 2 if edge else share):
                m.put(x, y, z, rng.choice((S.FLOWERS + [3737]) if edge and rng.random() < 0.5 else pool))
                n += 1
    return n
