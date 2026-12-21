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
from wilds import REEDS

PLACES = {   # ground: [(where in the ground, as a fraction across and down its rectangle), size, what]
    "smugglers_ridge": [((0.25, 0.3), 4, "cache"), ((0.72, 0.62), 3, "lookout"), ((0.5, 0.82), 3, "cache")],
    "bandit_road": [((0.7, 0.25), 4, "toll"), ((0.3, 0.7), 4, "waggon"), ((0.5, 0.45), 3, "camp"), ((0.25, 0.3), 3, "toll")],
    "bramble_run": [((0.35, 0.35), 4, "berries"), ((0.68, 0.72), 4, "berries"), ((0.2, 0.75), 3, "berries")],
    "thornsnap_hollow": [((0.3, 0.6), 4, "hollow"), ((0.75, 0.35), 3, "hollow")],
    "wolf_copse": [((0.65, 0.3), 4, "den"), ((0.3, 0.68), 3, "camp")],
    # second look (2026-12-07, the lead: "each ground gets two or three places found nowhere else"): the other ten
    "starter_west": [((0.25, 0.3), 3, "midden"), ((0.75, 0.55), 3, "ratnest"), ((0.5, 0.25), 3, "midden")],
    "starter_east": [((0.2, 0.3), 3, "anglers"), ((0.8, 0.45), 3, "toadstones"), ((0.5, 0.3), 3, "anglers")],
    "starter_south": [((0.3, 0.4), 3, "fairyring"), ((0.7, 0.62), 3, "seedbed"), ((0.5, 0.25), 3, "fairyring")],
    "wasp_fields": [((0.3, 0.3), 3, "hives"), ((0.62, 0.7), 3, "picnic"), ((0.45, 0.5), 3, "hives")],
    "boar_meadow": [((0.35, 0.3), 3, "wallow"), ((0.65, 0.65), 3, "trough"), ((0.4, 0.8), 3, "wallow")],
    "burrow_hills": [((0.3, 0.35), 4, "spoil"), ((0.7, 0.65), 3, "diggers"), ((0.55, 0.3), 3, "spoil")],
    "reed_marsh": [((0.25, 0.6), 3, "blind"), ((0.75, 0.6), 3, "wreck"), ((0.5, 0.65), 3, "blind")],
    "shard_fields": [((0.3, 0.4), 3, "survey"), ((0.7, 0.55), 3, "cairn"), ((0.5, 0.7), 3, "cairn")],
    "old_quarry": [((0.35, 0.4), 4, "masons"), ((0.65, 0.6), 3, "spoil"), ((0.5, 0.5), 3, "masons")],
    "fallen_bastion": [((0.3, 0.55), 3, "graves"), ((0.7, 0.4), 3, "armoury"), ((0.5, 0.6), 3, "graves")],
}
MUD = 17238
GRASSY = set(S.GRASS_IDS)                              # open ground the edge pass leaves alone
CUT_BLOCK = 1822                                       # a cut stone block (the quarry office's rubble)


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
    elif kind == "midden":                                 # the Ratwarren: the town's rubbish, and what lives off it
        for t in inner[::2]:
            put(t, rng.choice(DG.BONES + DG.DEBRIS + [2905]))
        put(centre, rng.choice(SF.CRATES))
    elif kind == "ratnest":
        for t in inner:
            put(t, rng.choice(SF.STRAW))
        put(centre, SF.NEST[1])
        for t in rim[::3]:
            put(t, rng.choice(DG.BONES))
    elif kind == "anglers":                                # Toad Pond: someone's favourite spot on the bank
        put(centre, SF.BENCH)
        for t, i in zip(inner[1::3], (SF.BARREL, 3114, rng.choice(SF.CRATES))):
            put(t, i)
    elif kind == "toadstones":
        for t in inner[::2]:
            put(t, rng.choice(S.STONES))
        for t in rim[::3]:
            put(t, rng.choice(REEDS))
    elif kind == "fairyring":                              # Sproutling Glade: a ring of flowers round a standing stone
        put(centre, SF.STONE_BLOCK)
        for t in rim:
            put(t, rng.choice(S.FLOWERS))
    elif kind == "seedbed":
        for t in inner:
            if rng.random() < 0.7:
                m.ground[(t[0], t[1], z)] = 103
                put(t, 3605)
    elif kind == "hives":                                  # Waspgrass: a beekeeper's corner the wasps took back
        for t in inner[::2][:5]:
            put(t, rng.choice(SF.CRATES))
        for t in rim[::2]:
            put(t, rng.choice(S.FLOWERS))
    elif kind == "picnic":
        put(centre, SF.TABLE)
        for t, i in zip(inner[1::3], (SF.CHAIR_N, 2905, rng.choice(SF.STRAW))):
            put(t, i)
    elif kind == "wallow":                                 # Boar Meadow: a mud wallow, churned up
        for t in inner:
            m.ground[(t[0], t[1], z)] = MUD
        for t in rim[::3]:
            put(t, rng.choice([2264, 2290]))
    elif kind == "trough":
        put(centre, SF.BARREL)
        for t in inner[1::3]:
            put(t, rng.choice(SF.STRAW + [3605]))
    elif kind in ("spoil", "diggers"):                     # Burrow Hills and the Quarry: heaps dug out, tools left behind
        for t in inner[::2]:
            put(t, rng.choice(DG.RUBBLE + S.STONES))
        if kind == "diggers":
            put(centre, 5543)
            put(rim[0] if rim else centre, rng.choice(SF.CRATES))
    elif kind == "blind":                                  # Reedmarsh: a hunter's blind in the reeds
        for t in rim[::2]:
            put(t, rng.choice(REEDS))
        put(centre, SF.BENCH)
    elif kind == "wreck":
        put(centre, 5543)
        for t in inner[1::3]:
            put(t, rng.choice([2264, 2290] + SF.CRATES))
    elif kind == "survey":                                 # Shard Fields: a surveyor's camp, abandoned
        put(centre, SF.TABLE)
        for t, i in zip(inner[1::3], (SF.CHAIR_N, rng.choice(SF.CRATES), 1996)):
            put(t, i)
    elif kind == "cairn":
        put(centre, SF.STONE_BLOCK)
        for t in inner[::2]:
            put(t, rng.choice(S.STONES))
    elif kind == "masons":                                 # the Old Quarry: cut blocks waiting for a cart that never came
        for t in inner[::2]:
            put(t, CUT_BLOCK)
        put(centre, 5543)
    elif kind == "graves":                                 # the Fallen Bastion: the defenders' graves
        for t in inner[::3]:
            m.ground[(t[0], t[1], z)] = 103
            put(t, SF.STONE_BLOCK)
        for t in rim[::3]:
            put(t, rng.choice(S.FLOWERS))
    elif kind == "armoury":
        put(centre, SF.WEAPON_RACK)
        for t in inner[1::3]:
            put(t, rng.choice(DG.RUBBLE + [SF.ARMOUR_RACK]))


def build(m, z=7):
    """(Second look, 2026-12-07: draws only its own random numbers, so a change here never reshuffles the town's
    dressing that the later builders draw from the map's numbers.)"""
    main_rng, m.rng = m.rng, random.Random(7339)
    try:
        return _build(m, z)
    finally:
        m.rng = main_rng


def _build(m, z=7):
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
        fixed = [(a_[0], a_[1]) for pair in L.get("landings", []) for a_ in pair] +             [(q[0], q[1]) for k_, q in m.points.items() if len(q) == 3 and q[2] in (z - 1, z, z + 1)
             and x0 <= q[0] <= x1 and y0 <= q[1] <= y1
             and k_.startswith(("stairs", "ramp", "den_", "teleport"))]
        near = [(q[0], q[1], 0 if k_.startswith("feat_tide") else 1 if k_.startswith(("crowd_", "loop_")) else 2)
                for k_, q in m.points.items() if len(q) == 3 and q[2] == z and x0 <= q[0] <= x1 and y0 <= q[1] <= y1
                and k_.startswith(("chest_", "feat_", "crowd_", "loop_"))]
        # a side place is a breather: a player in it must not face more than the ground's calm limit (tools/hunt_check.py)
        from balance import budget, weight
        homes = []
        for kids, (hx, hy, hz), *_r in m.monsters:
            if hz == z and not isinstance(kids, str) and x0 - 12 <= hx <= x1 + 12 and y0 - 12 <= hy <= y1 + 12:
                for mon, dx, dy, *_t in kids:
                    try:
                        homes.append((hx + dx, hy + dy, weight(mon)))
                    except KeyError:
                        homes.append((hx + dx, hy + dy, 1.0))
        calm = budget(L["c"]["type"], "calm") - 1
        opened, want, made = 0, len(PLACES[L["id"]]), []
        kinds = [k for _f, _r, k in PLACES[L["id"]]]
        # the planned spots first; where one misses a solid core, the rest of the ground is searched (second look)
        grid = [((gx / 10, gy / 10), 3, kinds[(gx + gy) % len(kinds)]) for gy in range(2, 9) for gx in range(2, 9)]
        rng_g = random.Random(sum(map(ord, L["id"])))
        rng_g.shuffle(grid)
        for (fx, fy), r, kind in PLACES[L["id"]] + grid:
            if opened >= want:
                break
            cx, cy = int(x0 + fx * (x1 - x0)), int(y0 + fy * (y1 - y0))
            if any(abs(cx - a) < 12 and abs(cy - b) < 10 for a, b in made):
                continue
            used = [k for k, _x, _y in L.get("places", [])]
            if (fx, fy) not in [f for f, _r, _k in PLACES[L["id"]]] or kind in used:
                kind = min(dict.fromkeys(kinds), key=lambda k: (used.count(k), kinds.index(k)))   # the least used kind
            blob = {(x, y) for x in range(cx - r - 1, cx + r + 2) for y in range(cy - r - 1, cy + r + 2)
                    if ((x - cx) / (r + 0.5)) ** 2 + ((y - cy) / (r * 0.8 + 0.5)) ** 2 <= 1.0 + 0.25 * math.sin(x * 1.7 + y)}
            if any(not (x0 + 4 <= x <= x1 - 4 and y0 + 4 <= y <= y1 - 4) for x, y in blob):
                continue
            if any(abs(x - gx) + abs(y - gy) < 12 for x, y in blob for gx, gy in gate):
                continue
            if any(abs(x - sx) <= 3 and abs(y - sy) <= 3 for x, y in blob for sx, sy in groups):
                continue
            # never on or beside a ramp, stair or any named spot the game uses (a spoil heap once sat on Burrow Hills'
            # ramp up to the Crown, 2026-12-07)
            if any(abs(x - q[0]) <= 4 and abs(y - q[1]) <= 4 for x, y in blob for q in fixed) or                     any(abs(x - q[0]) <= q[2] and abs(y - q[1]) <= q[2] for x, y in blob for q in near):
                continue
            if max(sum(w for hx, hy, w in homes if abs(hx - x) <= 10 and abs(hy - y) <= 10) for x, y in blob) > calm:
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
            # a straight passage two tiles wide from the trail to the middle of the place (second look: the old one
            # could stop short, and the dressing could block where it met the place)
            # one wide first; three wide where the map's last pass would draw blocking shore or rock edges along it
            done_here = False
            for edged in (False, True):
                steps_ = max(abs(cx - tx), abs(cy - ty), 1)
                path = set()
                for k in range(steps_ + 1):
                    px, py = round(tx + (cx - tx) * k / steps_), round(ty + (cy - ty) * k / steps_)
                    side = (1, 0) if abs(cy - ty) >= abs(cx - tx) else (0, 1)
                    path |= {(px - side[0], py - side[1]), (px, py), (px + side[0], py + side[1])} if edged else {(px, py)}
                if len(path) > 45:
                    break
                cells = blob | path
                ground = m.ground.get((tx, ty, z))
                saved = {(x, y): (m.ground.get((x, y, z)), list(m.items.get((x, y, z), []))) for x, y in cells}
                for x, y in cells:
                    m.items.pop((x, y, z), None)
                    g = m.ground.get((x, y, z))
                    if g is None or g in (1128, 4597, 4609, 4610) or g in range(4597, 4645) or g in (4680, 4740, 4741):
                        m.ground[(x, y, z)] = ground if ground else m.pick("grass")
                keepway = {(x + a, y + b) for x, y in path for a in (-1, 0, 1) for b in (-1, 0, 1)}
                _dress(m, kind, sorted(t for t in blob if t not in keepway) or sorted(blob), z, rng)
                for x, y in path:                              # nothing solid on the way in
                    if m.items.get((x, y, z)) and not wilds.walkable(m, (x, y, z), block):
                        m.items.pop((x, y, z), None)
                # the map's last pass draws shore and rock edges on every tile next to water or rock, and those block:
                # so only tiles with open ground all round count as a way in
                was_open = set(L["open"])
                core = {t for t in cells if all((t[0] + a, t[1] + b) in cells or (t[0] + a, t[1] + b) in was_open
                                                or m.ground.get((t[0] + a, t[1] + b, z)) in GRASSY
                                                for a in (-1, 0, 1) for b in (-1, 0, 1))}
                way = wilds.flood(m, [(tx, ty, z)], block, inside=core | {(tx, ty)})
                if any((x, y, z) in way for x, y in blob):
                    done_here = True
                    break
                for (x, y), (g, its) in saved.items():         # cannot be reached this way: put the core back
                    if g is not None:
                        m.ground[(x, y, z)] = g
                    m.items[(x, y, z)] = its
                    if not its:
                        m.items.pop((x, y, z), None)
            if not done_here:
                continue
            L["open"] |= cells
            opened += 1
            made.append((cx, cy))
            L.setdefault("places", []).append((kind, cx, cy))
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
        rng = random.Random(7338 + sum(map(ord, L["id"])))   # each ground its own numbers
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
