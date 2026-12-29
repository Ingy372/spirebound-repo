"""Caves that are not all the same ring (roadmap MW5, map review F8).

Every party cave under a hunting ground used to be one ring of eight equal chambers joined by a tunnel of one width.
layout() gives each cave a shape of its own from its ground's name: eight chambers of different sizes (one great
chamber), scattered rather than in a ring, joined by a tree of tunnels two or three tiles wide, with one or two narrow
squeezes that close a loop, side pockets off the tunnels, and a ninth chamber for the cave's own feature: a pool, a
collapsed shaft, a nest, a miner's camp, a crystal grotto, a smugglers' store. Function first: the eight group spots
are chamber centres reachable from the stairs (the walk test checks), nothing solid goes on a tunnel, and dark caves
(maps/lighting.py DARK) get no fire.
"""
import math
import random

import dungeon as DG
from wilds import REEDS
import scenery as S

FEATURES = {
    "reed_marsh": "pool", "boar_meadow": "wallow", "wasp_fields": "hive", "wolf_copse": "den", "burrow_hills": "nest",
    "shard_fields": "grotto", "thornsnap_hollow": "shaft", "bandit_road": "store", "old_quarry": "camp",
    "smugglers_ridge": "counting", "fallen_bastion": "crypt", "starter_west": "midden", "starter_east": "spring",
    "starter_south": "roots",            # second look (2026-12-07): no two caves share a feature any more
}
FEATURE_WORDS = {
    "pool": "A still pool in the dark; something has worn a path round its edge.",
    "wallow": "A wallow of churned mud, rank with boar.",
    "hive": "The walls here are papered with old comb. It still hums.",
    "den": "A den floored with bones, gnawed clean.",
    "nest": "A nest of torn roots and bedding, dug deep into the earth.",
    "grotto": "A grotto where the crystals grow through the rock like teeth.",
    "shaft": "An old shaft has fallen in here; the rubble is still settling.",
    "store": "Somebody's store: crates stacked against the wall, a lantern long gone out.",
    "camp": "The miners' last camp: a cart, their tools, their cold fire.",
    "crypt": "A crypt of the old fort, its niches broken open.",
    "midden": "The warren's midden: everything the rats ever dragged down here, and what they left of it.",
    "spring": "A spring wells up through the floor, cold and clear. Reeds grow round it in the dark.",
    "roots": "The roots of the glade's great trees break through the roof here, thick as a man.",
    "counting": "The smugglers' counting room: a table, a ledger with the pages torn out, a strongbox prised open.",
}


def _ellipse(cx, cy, rx, ry):
    return {(x, y) for x in range(cx - rx, cx + rx + 1) for y in range(cy - ry, cy + ry + 1)
            if ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2 <= 1.0}


def _rect(cx, cy, rx, ry):
    return {(x, y) for x in range(cx - rx, cx + rx + 1) for y in range(cy - ry, cy + ry + 1)}


def _tunnel(a, b, rng, width, wiggle):
    out = set()
    x, y = a
    guard = 0
    while (x, y) != b and guard < 400:
        guard += 1
        h = width // 2
        out |= {(x + i, y + j) for i in range(-h, width - h) for j in range(-h, width - h)}
        dx, dy = b[0] - x, b[1] - y
        if wiggle and rng.random() < 0.3:
            if abs(dx) > abs(dy):
                y += rng.choice((-1, 0, 1)) if abs(dy) < 3 else (1 if dy > 0 else -1)
            else:
                x += rng.choice((-1, 0, 1)) if abs(dx) < 3 else (1 if dx > 0 else -1)
            continue
        if abs(dx) >= abs(dy):
            x += 1 if dx > 0 else -1
        else:
            y += 1 if dy > 0 else -1
    out.add(b)
    return out


def layout(cid, x0, y0, w, h, entry, built):
    """Returns (cells, eight group spots, feature spot, feature kind)."""
    rng = random.Random(sum(map(ord, cid)) * 7727)
    shape = _rect if built else _ellipse
    ex, ey = entry
    for _try in range(400):
        centres = []
        tries = 0
        while len(centres) < 9 and tries < 2000:
            tries += 1
            p = (rng.randint(x0 + 5, x0 + w - 6), rng.randint(y0 + 4, y0 + h - 5))
            if abs(p[0] - ex) + abs(p[1] - ey) < 8 or any(abs(p[0] - q[0]) + abs(p[1] - q[1]) < 8 for q in centres):
                continue
            centres.append(p)
        if len(centres) == 9:
            break
    else:
        raise ValueError(f"{cid}: no room for nine chambers in its cave")
    # sizes: one great chamber, the rest from small to large; the feature chamber is the one furthest from the stairs
    centres.sort(key=lambda p: -((p[0] - ex) ** 2 + (p[1] - ey) ** 2))
    feature, groups = centres[0], centres[1:]
    cells = shape(ex, ey + 1, 4, 3) if not built else _rect(ex, ey + 1, 3, 2)
    great = rng.randrange(8)
    for k, (px, py) in enumerate(groups):
        rx, ry = (5, 4) if k == great else (rng.randint(2, 4), rng.randint(2, 3))
        cells |= shape(px, py, rx, ry)
    cells |= shape(feature[0], feature[1], 4, 3)
    # tunnels: a tree joining everything to the stairs (Prim's), two or three wide; then one or two squeezes (one wide)
    nodes = [(ex, ey + 1)] + groups + [feature]
    joined, edges = {0}, []
    while len(joined) < len(nodes):
        best = min(((i, j) for i in joined for j in range(len(nodes)) if j not in joined),
                   key=lambda e: (nodes[e[0]][0] - nodes[e[1]][0]) ** 2 + (nodes[e[0]][1] - nodes[e[1]][1]) ** 2)
        edges.append(best)
        joined.add(best[1])
    for i, j in edges:
        cells |= _tunnel(nodes[i], nodes[j], rng, rng.choice((2, 3, 3)), not built)
    extra = sorted(((i, j) for i in range(1, len(nodes)) for j in range(i + 1, len(nodes)) if (i, j) not in edges and (j, i) not in edges),
                   key=lambda e: (nodes[e[0]][0] - nodes[e[1]][0]) ** 2 + (nodes[e[0]][1] - nodes[e[1]][1]) ** 2)
    for i, j in extra[:rng.choice((1, 2))]:
        cells |= _tunnel(nodes[i], nodes[j], rng, 1, not built)
    # side pockets: little dead ends off the tunnels
    tun = sorted(cells)
    for _ in range(3):
        sx, sy = rng.choice(tun)
        a = rng.random() * 2 * math.pi
        px, py = int(round(sx + 4 * math.cos(a))), int(round(sy + 3 * math.sin(a)))
        cells |= _tunnel((sx, sy), (px, py), rng, 1, False) | shape(px, py, 1, 1)
    cells = {(x, y) for x, y in cells if x0 < x < x0 + w - 1 and y0 < y < y0 + h - 1}
    return cells, groups, feature, FEATURES.get(cid, "shaft")


def dress_feature(m, kind, spot, z, cells, dark, avoid):
    """The cave's own thing, in its far chamber."""
    rng = random.Random(sum(map(ord, kind)) * 31 + spot[0])     # (hash() of a word changes every run)
    fx, fy = spot
    room = [(x, y) for x, y in cells if abs(x - fx) <= 4 and abs(y - fy) <= 3]

    def put(x, y, iid):
        p = (x, y, z)
        if (x, y) in cells and (x, y) not in avoid and p in m.ground and not m.items.get(p):
            m.put(x, y, z, iid)

    if kind in ("pool", "wallow"):
        for x, y in _ellipse(fx, fy, 2, 1):
            if (x, y) in cells and (x, y) not in avoid:
                m.ground[(x, y, z)] = m.pick("water") if kind == "pool" else m.pick("mud")
                m.items.pop((x, y, z), None)
        if kind == "wallow":
            for x, y in room[::5]:
                put(x, y, rng.choice(DG.BONES))
    elif kind == "hive":                                   # old comb on the walls: webs and wax, no bones
        for x, y in room:
            if rng.random() < 0.3:
                put(x, y, rng.choice(DG.COBWEBS))
        put(fx, fy, 5497)
    elif kind == "nest":                                   # torn roots and bedding, dug deep
        for x, y in room:
            if rng.random() < 0.4:
                put(x, y, rng.choice([5484, 5485, 5486, 5487, 5488, 5489, 5490]))
        put(fx, fy, 5497); put(fx + 2, fy, 5498)
        for x, y in room[1::6]:
            put(x, y, rng.choice(S.TREES_DEAD))
    elif kind == "den":                                    # bones everywhere, gnawed clean
        for x, y in room:
            if rng.random() < 0.4:
                put(x, y, rng.choice(DG.BONES))
        put(fx, fy, 5498)
    elif kind == "midden":
        for x, y in room:
            if rng.random() < 0.45:
                put(x, y, rng.choice(DG.DEBRIS + DG.BONES + [2905, 117]))
    elif kind == "spring":
        # a pool of 2 by 2 (Jay read the sign beside a spring that was not there, 2026-12-28): Map.edge_grounds dries up a
        # lone water tile, and the spring had been one since it was dug
        free = lambda q: q in cells and q not in avoid
        px, py = next(((fx + i, fy + j) for i, j in ((0, 0), (-1, 0), (0, -1), (-1, -1), (1, 0), (0, 1), (1, 1), (-2, 0), (0, -2))
                       if all(free((fx + i + a_, fy + j + b_)) for a_ in (0, 1) for b_ in (0, 1))), (fx, fy))
        wet = m.pick("water")
        for a_ in (0, 1):
            for b_ in (0, 1):
                if free((px + a_, py + b_)):
                    m.ground[(px + a_, py + b_, z)] = wet
                    m.items.pop((px + a_, py + b_, z), None)
        fx, fy = px, py
        for a_, b_ in ((-1, 0), (2, 0), (0, -1), (1, 2), (-1, -1), (2, 2)):
            put(fx + a_, fy + b_, rng.choice(REEDS))
        for x, y in room[::5]:
            put(x, y, rng.choice(S.STONES))
    elif kind == "roots":
        for x, y in room:
            if rng.random() < 0.18 and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(x, y, rng.choice(S.TREES_DEAD))
            elif rng.random() < 0.25:
                put(x, y, 3737)
    elif kind == "counting":
        put(fx, fy, 2315); put(fx, fy + 1, 2364); put(fx + 2, fy, 2472)
        put(fx - 1, fy, 2912)
        for x, y in room[::6]:
            put(x, y, rng.choice([2519, 117, 118]))
    elif kind == "grotto":
        for x, y in room:
            if rng.random() < 0.25 and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(x, y, rng.choice(DG.CRYSTALS + [7810, 7811]))
    elif kind == "shaft":
        for x, y in room:
            if rng.random() < 0.3 and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(x, y, rng.choice(DG.RUBBLE + [1822]))
            elif rng.random() < 0.3:
                put(x, y, rng.choice(DG.DEBRIS))
    elif kind == "camp":                                   # MW5 (2026-12-21): the miners' own things first, then a
        put(fx, fy, 1996)                                  # few crates (they used to take the camp's spots, so it read
        put(fx - 2, fy - 1, 5543)                          # as one more store): a cold ring of stones, their woodpile,
        put(fx + 2, fy - 1, 5488); put(fx + 2, fy + 1, 5488)   # two straw beds, a pick, a shovel and a coil of rope
        put(fx - 1, fy + 2, 3456); put(fx + 1, fy + 2, 3457); put(fx - 3, fy + 1, 3003)
        for x, y in room:
            if abs(x - fx) + abs(y - fy) >= 4 and rng.random() < 0.08 \
                    and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(x, y, rng.choice([2519, 2523]))
    elif kind == "store":
        for x, y in room:
            if rng.random() < 0.2 and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(x, y, rng.choice([2519, 117, 118, 2523]))
    elif kind == "crypt":
        for x, y in room:
            if rng.random() < 0.2 and all((x + a, y + b) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)):
                put(x, y, rng.choice([3520, 2264, 2290]))
            elif rng.random() < 0.25:
                put(x, y, rng.choice(DG.BONES))
    # (its tile is only held while the map is built: the sign is lifted out at the end, maps/plain_signs.py)
    for x, y in sorted(room, key=lambda p: abs(p[0] - fx) + abs(p[1] - fy)):
        if (x, y) not in avoid and not m.items.get((x, y, z)) and (x, y, z) in m.ground and \
                m.ground[(x, y, z)] not in (4597, 4609, 4610) and abs(x - fx) + abs(y - fy) >= 3:
            m.sign(x, y, z, FEATURE_WORDS[kind])
            break


# ------------------------------------------------------------------------------------------------ the cave builder
# The same steps as the old maps/wilds.py cave() (stairs, landing, signs, groups, dressing), with layout() in place of
# the ring of eight chambers. maps/wilds.py's cave() hands over to this one.
from wilds import BUILT_CAVES, D8, Z, group  # noqa: E402


def cave(m, L, z=8, w=36, h=26):
    """A cave under a ground: an entry chamber under the stairs (no monsters), eight chambers of its own layout (one
    group of four in each) and its feature chamber. Natural caves use the dirt-wall pieces; the cellar and the works
    are built with stone walls."""
    import dungeon as DG
    from floor1_plan import CAVE_RESPAWN, den_level
    c = L["c"]
    rng = random.Random(sum(map(ord, c["id"])) * 15485863)
    sx, sy = L["centre"]
    x0, y0 = sx - w // 2, sy - h // 2
    xs = [p[0] for p in L["rect"]]; ys = [p[1] for p in L["rect"]]
    x0 = max(min(xs) + 1, min(x0, max(xs) - w)); y0 = max(min(ys) + 1, min(y0, max(ys) - h))
    # nothing else may be dug within 6 tiles at this depth (the Underkeep's wings live under the city)
    for (x, y, zz) in m.ground:
        if zz == z and x0 - 6 <= x < x0 + w + 6 and y0 - 6 <= y < y0 + h + 6:
            raise ValueError(f"{c['den']}: the cave under {c['id']} would touch something already dug at {(x, y, z)}")
    built = c["id"] in BUILT_CAVES
    cx, cy = sx, sy
    entry = _ellipse(cx, cy + 1, 4, 3) if not built else {(x, y) for x in range(cx - 3, cx + 4) for y in range(cy - 2, cy + 4)}
    cells, centres, feat, kind = layout(c["id"], x0, y0, w, h, (cx, cy), built)
    cells |= {(x, y) for x, y in entry if x0 < x < x0 + w - 1 and y0 < y < y0 + h - 1}
    st = m.rng.getstate()                                    # MW5: what a cave draws never changes the rest of the map
    m.rng.seed(sum(map(ord, c["id"])) * 31337)
    if built:
        for x, y in cells:
            m.ground[(x, y, z)] = m.pick("stonefloor")
        wall = {(x + a, y + b) for x, y in cells for a, b in D8} - cells
        for x, y in wall:
            m.ground[(x, y, z)] = m.pick("stonefloor")
        m.autowall(sorted(wall), z, "stone")
    else:
        DG.cave(m, cells, z)
    # the way down: stairs at z 8 make the hole on the surface, where the cross trails meet
    m.stairs(sx, sy, z, floor="cavefloor", name=f"den_{c['id']}")
    m.ground[(sx, sy + 1, z)] = m.pick("stonefloor" if built else "cavefloor")
    m.ground[(sx, sy, Z)] = 385                               # outdoors the way down is a stone-rimmed hole (same "down" rule)
    m.points[f"den_{c['id']}"] = (sx, sy, Z)
    m.points[f"den_{c['id']}_nw"] = (x0, y0, z)
    m.points[f"den_{c['id']}_se"] = (x0 + w - 1, y0 + h - 1, z)
    lo = den_level(c)
    sign_at = (sx + 1, sy + 1)
    m.clear_items(*sign_at, Z)
    m.sign(*sign_at, Z, f"{c['den']}. For a party. Levels {lo} and up. Bots are refused below.")
    if c["id"] == "burrow_hills":                             # the Molework's mouth looks like a giant burrow
        for a in range(-2, 3):
            for b in range(-2, 3):
                q = (sx + a, sy + b)
                if q in L["open"] and q != (sx, sy):
                    m.ground[(q[0], q[1], Z)] = m.pick("dirt")
        for q in ((sx - 1, sy + 1), (sx + 1, sy - 1)):
            if q in L["open"]:
                m.put(q[0], q[1], Z, 3116)
    # eight groups of four, one per chamber
    for k, spot in enumerate(centres):
        group(m, (spot[0], spot[1], z), list(c["den_groups"][k]) * c.get("den_repeat", 1), CAVE_RESPAWN)
    out = DG.keep_clear(m, z) | {(sx, sy), (sx, sy + 1), (sx, sy + 2)} | {(x, y) for x, y in entry}
    if built:
        DG.hang_maze(m, x0, y0, w, h, z, share=0.12, h_item=DG.TORCH_H, v_item=DG.TORCH_V)
        props = [2519, 2523, 116, 117] if c["id"] == "bandit_road" else DG.RUBBLE + DG.PILLARS
        DG.scatter(m, x0, y0, w, h, z, props, 14, solid=True, avoid=out)
        DG.scatter(m, x0, y0, w, h, z, DG.COBWEBS + DG.BONES + DG.DEBRIS, 30, avoid=out)
    else:
        DG.scatter(m, x0, y0, w, h, z, DG.STALAGMITES, 18, solid=True, avoid=out)
        if c["id"] == "shard_fields":
            DG.scatter(m, x0, y0, w, h, z, DG.CRYSTALS, 14, solid=True, avoid=out)
        DG.scatter(m, x0, y0, w, h, z, DG.BONES + DG.DEBRIS, 28, avoid=out)
    import lighting
    dress_feature(m, kind, feat, z, cells, c["id"] in lighting.DARK, out | {(x, y) for x, y in entry})
    m.rng.setstate(st)
    if not hasattr(m, "caves"):
        m.caves = []
    m.caves.append(dict(id=c["id"], landing=(sx, sy + 1, z), groups=[(p[0], p[1], z) for p in centres], box=(x0, y0, w, h),
                        feature=kind))




# ------------------------------------------------------------------------------------------------ designed grounds
# Floor 1's caves are drawn from hand-written plans (maps/floor1_plan.py DESIGNS) whose party caves are all a ring of
# equal clearings. vary() runs at the end of maps/designed.py's _carve for every level below the surface and only ever
# ADDS open ground, so every clearing, path and group spot of the plan stays where it is: some chambers grow (one
# becomes a great chamber, others stretch into ovals), a narrow squeeze closes a loop between two chambers that were
# not joined, side pockets open off the passages, and a feature chamber is dug where there is room. dress_designed(m)
# then dresses each feature once the levels are dug.
PENDING = []


POOLS = {}                                            # (ground id, z) -> water tiles of a flooded hall (designed.build)


def _ragged(cx, cy, rx, ry, rng):
    """An ellipse with a ragged rim, for natural chambers and halls."""
    out = set()
    for x in range(cx - rx - 1, cx + rx + 2):
        for y in range(cy - ry - 1, cy + ry + 2):
            e = ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2
            if e <= 0.75 or (e <= 1.25 and rng.random() < 0.5):
                out.add((x, y))
    return out


def _ltunnel(a, b, rng, width, wiggle):
    """A built corridor: along x, then along y (no staircase diagonals)."""
    h = width // 2
    (x0, y0), (x1, y1) = a, b
    line = [(x, y0) for x in range(min(x0, x1), max(x0, x1) + 1)] + [(x1, y) for y in range(min(y0, y1), max(y0, y1) + 1)]
    return {(x + i, y + j) for x, y in line for i in range(-h, width - h) for j in range(-h, width - h)}


def dig_party(c, d, z, lv, named, cells, inner, origin):
    """A party cave dug from its own plan (maps/party_caves.py): chambers round or square, passages at exactly the
    plan's widths, its halls and pools, a few side pockets and the feature chamber."""
    st = lv["style"]
    rng = random.Random(sum(map(ord, c["id"])) * 131 + z)
    ox, oy = origin
    rooms = st["chambers"] == "rooms"
    built = lv.get("built")
    shape = (lambda cx, cy, rx, ry, rng_: _ellipse(cx, cy, rx, ry)) if built else _ragged   # stone walls want clean curves
    dig = _ltunnel if rooms else (lambda a_, b_, rng_, w_, wig: _tunnel(a_, b_, rng_, w_, wig))
    radius = {n: r for (n, x, y, r, band, route, content) in lv["clearings"]}
    kind = {n: content for (n, x, y, r, band, route, content) in lv["clearings"]}
    dug = set()
    for n, (px, py) in named.items():
        r = radius[n]
        if kind[n] == "crowd":
            continue
        if rooms:
            dug |= _rect(px, py, r + 1 if r >= 2 else r, r)
        elif r <= 1:
            dug |= _ellipse(px, py, r, r)
        else:
            dug |= shape(px, py, max(2, r + rng.randint(-1, 1)), max(2, r + rng.randint(-1, 1)), rng)
    for a_, b_, w in lv["paths"]:
        dug |= dig(named[a_], named[b_], rng, w, st["wiggle"])
    solid = [p for n, p in named.items() if kind[n] != "crowd"]
    for n, p in named.items():
        if kind[n] == "crowd":
            near = min((q for q in solid if q != p), key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
            dug |= dig(p, near, rng, 2, st["wiggle"]) | (_rect(p[0], p[1], 1, 1) if rooms else _ellipse(p[0], p[1], 1, 1))
    for hx, hy, rx, ry in st.get("halls", []):
        dug |= _rect(ox + hx, oy + hy, rx, ry) if rooms else shape(ox + hx, oy + hy, rx, ry, rng)
    pool = set()
    for px, py, rx, ry in st.get("pools", []):
        pool |= shape(ox + px, oy + py, rx, ry, rng)
    stairs = {(ox + l[1] + a_, oy + l[2] + b_) for l in d["links"] if z in (l[3], l[3] - 1)
              for a_ in range(-3, 4) for b_ in range(-3, 4)}
    pool -= stairs
    pool -= {(p[0] + a_, p[1] + b_) for p in named.values() for a_ in range(-2, 3) for b_ in range(-2, 3)}
    if pool:
        POOLS[(c["id"], z)] = pool & inner
    base = sorted(dug & inner)
    for _ in range(st.get("pockets", 0)):              # side pockets off the passages: short dead ends
        sx, sy = rng.choice(base)
        a = rng.random() * 2 * math.pi
        px, py = int(round(sx + 5 * math.cos(a))), int(round(sy + 4 * math.sin(a)))
        dug |= _tunnel((sx, sy), (px, py), rng, 1, True) | shape(px, py, 1, 1, rng)
    cand = [t for t in inner if all((t[0] + a, t[1] + b) in inner for a in range(-4, 5) for b in range(-3, 4))]
    if cand:                                          # the feature chamber, as in vary()
        far = max(cand[::7], key=lambda t: min(abs(t[0] - p[0]) + abs(t[1] - p[1]) for p in solid))
        near = min(solid, key=lambda p: abs(p[0] - far[0]) + abs(p[1] - far[1]))
        dug |= (_rect(far[0], far[1], 3, 2) if rooms else shape(far[0], far[1], 3, 2, rng)) | \
            dig(near, far, rng, 2, st["wiggle"])
        PENDING.append(dict(id=c["id"], z=z, spot=far, kind=FEATURES.get(c["id"], "shaft")))
    out = (dug & inner) | (cells & stairs)
    wet = POOLS.get((c["id"], z), set())
    if wet:                                              # a lone rock left standing at a pool's edge becomes water
        N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
        holes = {(t[0] + a, t[1] + b) for t in wet & out for a, b in N4} - out
        holes = {t for t in holes & inner if sum((t[0] + a, t[1] + b) in out for a, b in N4) >= 3}
        out |= holes
        wet |= holes
    seen, todo = set(), [p for p in solid if p in out]   # keep what joins up side to side (no tile met only corner-wise),
    while todo:                                          # walking round the water, never through it (a strip of floor
        t = todo.pop()                                   # cut off beyond a pool has no way out: underground_check)
        if t in seen or t not in out or t in wet:
            continue
        seen.add(t)
        todo += [(t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)]
    if wet:                                              # the water itself, where it lies against the kept floor
        lake, todo = set(), [t for t in wet & out if any((t[0] + a, t[1] + b) in seen for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        while todo:
            t = todo.pop()
            if t in lake or t not in out or t not in wet:
                continue
            lake.add(t)
            todo += [(t[0] + 1, t[1]), (t[0] - 1, t[1]), (t[0], t[1] + 1), (t[0], t[1] - 1)]
        seen |= lake
    return seen


def vary(c, d, z, lv, named, cells, inner, origin):
    if lv.get("style"):                               # a cave with a plan of its own (maps/party_caves.py: party and solo)
        return dig_party(c, d, z, lv, named, cells, inner, origin)
    if not lv.get("party"):                           # only the party caves were the ring; the hunting levels keep
        # their plans (their monster pull is tuned: tools/hunt_check.py), but their deepest quiet clearing gets the
        # ground's feature, dressed in place (second look, 2026-12-07), once per ground
        if c["id"] in FEATURES and not any(f["id"] == c["id"] for f in PENDING) and                 not any(lv2.get("party") for lv2 in d["levels"].values()):
            order = ["calm", "middle", "deep", "nest"]
            rests = [(order.index(band) if band in order else 0, r, n) for n, x, y, r, band, route, content in lv["clearings"]
                     if content == "rest" and r >= 3 and n in named]
            if rests:
                _o, _r, n = max(rests)
                PENDING.append(dict(id=c["id"], z=z, spot=named[n], kind=FEATURES[c["id"]]))
        return cells
    rng = random.Random(sum(map(ord, c["id"])) * 101 + z * 7)
    # the plan's passages were as wide as its chambers (a fat ring): keep the chambers, dig the passages again narrower
    radius = {name: r for (name, x, y, r, band, route, content) in lv["clearings"]}
    chambers = {t for t in cells if any((t[0] - p[0]) ** 2 + (t[1] - p[1]) ** 2 <= (radius.get(n, 3) + 1) ** 2
                                        for n, p in named.items())}
    passages = set()
    for a_, b_, w in lv["paths"]:
        passages |= _tunnel(named[a_], named[b_], rng, rng.choice((2, 2, 3)) if w >= 3 else rng.choice((1, 2, 2)), True)
    for (name, x, y, r, band, route, content) in lv["clearings"]:
        if content == "crowd":
            p = named[name]
            near = min((q for n_, q in named.items() if n_ != name and q != p),
                       key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
            passages |= _tunnel(p, near, rng, 2, True)
    ox, oy = origin                                   # the stairs and their landings keep the plan's own ground
    stairs = {(ox + l[1] + a_, oy + l[2] + b_) for l in d["links"] if z in (l[3], l[3] - 1)
              for a_ in range(-3, 4) for b_ in range(-3, 4)}
    stairs |= {(ox + x + a_, oy + y + b_) for x, y, sz in d.get("nest_signs", []) if sz == z
               for a_ in range(-1, 2) for b_ in range(-1, 2)}
    cells = chambers | (passages & inner) | (cells & stairs)
    add = set()
    pts = [p for n, p in sorted(named.items())]
    if len(pts) < 3:
        return cells
    sizes = {}
    great = rng.randrange(len(pts))
    for k, (px, py) in enumerate(pts):
        roll = rng.random()
        if k == great:
            add |= _ellipse(px, py, 6, 4) if rng.random() < 0.5 else _ellipse(px, py, 4, 6)
        elif roll < 0.35:
            add |= _ellipse(px, py, rng.randint(4, 5), rng.randint(2, 3))
        elif roll < 0.6:
            add |= _ellipse(px, py, rng.randint(2, 3), rng.randint(4, 5))
        sizes[(px, py)] = roll
    # a squeeze: one tile wide, between the closest two clearings that are far apart along the plan's paths
    pairs = sorted(((a, b) for i, a in enumerate(pts) for b in pts[i + 1:]),
                   key=lambda e: (e[0][0] - e[1][0]) ** 2 + (e[0][1] - e[1][1]) ** 2)
    made = 0
    for a, b in pairs:
        if made >= 2:
            break
        d = abs(a[0] - b[0]) + abs(a[1] - b[1])
        if lv.get("party") and 8 <= d <= 22 and rng.random() < 0.5:     # only where groups stand fixed (hunt_check)
            add |= _tunnel(a, b, rng, 1, True)
            made += 1
    # side pockets off the open ground
    base = sorted(cells)
    for _ in range(4):
        sx, sy = rng.choice(base)
        a = rng.random() * 2 * math.pi
        px, py = int(round(sx + 5 * math.cos(a))), int(round(sy + 4 * math.sin(a)))
        add |= _tunnel((sx, sy), (px, py), rng, 1, False) | _ellipse(px, py, 1, 1)
    # the feature chamber: the inner spot furthest from every clearing that still touches open ground by a passage
    cand = [t for t in inner if all((t[0] + a, t[1] + b) in inner for a in range(-4, 5) for b in range(-3, 4))]
    if cand:
        far = max(cand[::7], key=lambda t: min(abs(t[0] - p[0]) + abs(t[1] - p[1]) for p in pts))
        near = min(pts, key=lambda p: abs(p[0] - far[0]) + abs(p[1] - far[1]))
        add |= _ellipse(far[0], far[1], 3, 2) | _tunnel(near, far, rng, 2, True)
        PENDING.append(dict(id=c["id"], z=z, spot=far, kind=FEATURES.get(c["id"], "shaft")))
    return cells | (add & inner)


def dress_designed(m):
    import lighting
    done = []
    for f in PENDING:
        z, (fx, fy) = f["z"], f["spot"]
        cells = {(x, y) for x in range(fx - 5, fx + 6) for y in range(fy - 4, fy + 5)
                 if (x, y, z) in m.ground and m.ground[(x, y, z)] not in (101,) and not any(
                     i in (5630, 5631, 5636, 5637) for i, _a in m.items.get((x, y, z), []))}
        dress_feature(m, f["kind"], (fx, fy), z, cells, f["id"] in lighting.DARK, DG.keep_clear(m, z))
        done.append((f["id"], z, f["kind"]))
    PENDING.clear()
    return done
