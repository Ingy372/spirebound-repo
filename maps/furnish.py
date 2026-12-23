"""Public rooms with a purpose and the furniture for it (roadmap MW3, map review F5), and carpets that look woven
instead of painted.

furnish(m, box): every room of every public building (a building with no house tiles) inside box, on every level, is
measured; a room of 20 tiles or more with almost nothing in it is furnished for what its building is (read from the
building's name when the layout recorded it, else from the NPCs and signs in it): the inn's guest rooms get beds,
chests and a table; the Hunters' Hall its trophies, racks and a map table; a guild its long council table; a temple its
benches and braziers; anything else a reading room. Solid furniture goes along the walls and in table groups with aisles
between them; nothing goes next to a door, stairs, a ladder, a teleport, a sign or an NPC's spot, and after each piece
the room is walked again: a piece that would cut any part of the room off is taken out again.

carpets(m, box): every solid block of the plain red carpet becomes a carpet with fringes on its south and east edges
(how the game draws a carpet's near edges), with a woven pattern inside where the block is wide enough.
Its own random numbers; runs after the town is built.
"""
import random

import dungeon as DG
import spire_foot as SF

RED, RED_E, RED_S, RED_SE, WOVEN = 2576, 2577, 2579, 2580, 23453
WALL_ART = [2654, 2657, 2642, 2596, 2601]
PAINTINGS_H = [2642, 2596, 2601]
CANDLES, PLATE, FOOD = 2912, 2905, [3582, 3600, 3607]
POTS = [316, 321]
TROPHY_HEADS = [7394, 7397, 7396, 7399]                   # mounted heads for a west wall (Tibia's own trophies)


def carpets(m, box):
    x1, y1, x2, y2 = box
    done = 0
    blocks = {}
    for (x, y, z), lst in m.items.items():
        if x1 <= x < x2 and y1 <= y < y2 and lst and lst[0][0] == RED:
            blocks.setdefault(z, set()).add((x, y))
    for z, tiles in blocks.items():
        for x, y in tiles:
            e, s = (x + 1, y) in tiles, (x, y + 1) in tiles
            # MW3 (2026-12-21): any tile with carpet all round is woven (it was five wide before, and the temple's
            # three-wide carpets stayed solid red blocks); a carpet laid twice where two runners cross is laid once
            inner = all((x + a, y + b) in tiles for a in (-1, 0, 1) for b in (-1, 0, 1))
            piece = RED_SE if not e and not s else RED_E if not e else RED_S if not s else WOVEN if inner else RED
            lst = m.items[(x, y, z)]
            lst[0] = (piece, lst[0][1])
            lst[1:] = [it for it in lst[1:] if it[0] != RED]
            done += 1
    return done


# ------------------------------------------------------------------------------------------------ rooms
def _wallset():
    return SF._wall_pieces()


def _door_ids():
    from mapgen import FAMILIES
    return {f[k] for f in FAMILIES.values() for k in ("door_h", "door_v")}


def _rooms(m, rect, z):
    """Connected floor areas inside a building's wall rectangle on level z, split by walls and doorways."""
    x0, y0, w, h = rect
    walls, doors = _wallset(), _door_ids()
    cand = set()
    for y in range(y0 + 1, y0 + h - 1):
        for x in range(x0 + 1, x0 + w - 1):
            ids = [i for i, _a in m.items.get((x, y, z), [])]
            if (x, y, z) in m.ground and not any(i in walls or i in doors for i in ids):
                cand.add((x, y))
    out, seen = [], set()
    for t in sorted(cand):
        if t in seen:
            continue
        comp, todo = {t}, [t]
        seen.add(t)
        while todo:
            x, y = todo.pop()
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, y + b)
                if q in cand and q not in seen:
                    seen.add(q); comp.add(q); todo.append(q)
        out.append(comp)
    return out


def _block_ids():
    import wilds
    return wilds.blockers()


def _walkable(m, x, y, z, block):
    import wilds
    return wilds.walkable(m, (x, y, z), block)


def _reach(m, room, z, starts, block):
    seen = {s for s in starts if s in room and _walkable(m, s[0], s[1], z, block)}
    todo = list(seen)
    while todo:
        x, y = todo.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + a, y + b)
            if q in room and q not in seen and _walkable(m, q[0], q[1], z, block):
                seen.add(q); todo.append(q)
    return seen


def _purpose(m, rect, levels, names):
    x0, y0, w, h = rect
    text = " ".join(n for n, a, b, c, d in names if a == x0 and b == y0).lower()
    for n, (x, y, z) in m.npcs:
        if x0 <= x < x0 + w and y0 <= y < y0 + h and z in levels:
            text += " " + n.lower()
    for (x, y, z), lst in m.items.items():
        if x0 - 2 <= x < x0 + w + 2 and y0 - 2 <= y < y0 + h + 2 and z in levels:
            for i, a in lst:
                if i == 2012 and a:
                    text += " " + a.decode("latin-1", "ignore").lower()
    for key, purpose in (("inn", "inn"), ("lark", "inn"), ("hunter", "hunters"), ("guild", "guild"), ("temple", "temple"),
                         ("priest", "temple"), ("registrar", "registrar"), ("bank", "office"), ("post", "office"),
                         ("smith", "workshop"), ("forge", "workshop"), ("tailor", "workshop"), ("shop", "shop"),
                         ("trade", "gallery"), ("gallery", "gallery"),
                         # second look (2026-12-07): the buildings that came out as plain halls
                         ("store", "shop"), ("merchant", "shop"), ("rune", "shop"), ("fletcher", "workshop"),
                         ("alchemist", "shop"), ("guard", "barracks"), ("stable", "stable"), ("harbour", "office"),
                         ("ascend", "temple")):
        if key in text:
            return purpose
    return "hall"


PLANS = {   # what goes where: (along the north wall, along the west wall, along the south and east walls, table group)
    "inn": ([SF.BED], [SF.CHEST], [SF.CHEST, SF.BARREL], "table"),
    "hunters": ([SF.WEAPON_RACK, SF.TROPHY_STAND], [SF.ARMOUR_RACK], [SF.TROPHY_STAND, SF.WEAPON_RACK, SF.BARREL, SF.ARMOUR_RACK],
                "map"),       # MW3: the south and east walls hold hunting gear, not stores
    "guild": ([SF.BOOKCASE_N], [SF.BOOKCASE_W], [SF.CHEST], "council"),
    "temple": ([SF.BASIN, SF.GOLD_STATUE], [SF.BASIN], [SF.BENCH], "benches"),
    "registrar": ([SF.BOOKCASE_N], [SF.BOOKCASE_W], [SF.CHEST], "desks"),
    "office": ([SF.BOOKCASE_N], [SF.BOOKCASE_W], [SF.CHEST], "desks"),
    "workshop": ([SF.WEAPON_RACK], [SF.ARMOUR_RACK], SF.CRATES + [SF.BARREL], "table"),
    "shop": ([SF.BOOKCASE_N], [SF.BOOKCASE_W], SF.CRATES + [SF.BARREL], "table"),
    "gallery": ([SF.BANNER], [SF.BASIN], [SF.BENCH], "trade"),
    "hall": ([SF.BOOKCASE_N], [SF.BOOKCASE_W], [SF.CHEST, SF.BARREL], "table"),
    "barracks": ([SF.BED], [SF.WEAPON_RACK, SF.ARMOUR_RACK], [SF.CHEST], "table"),
    "stable": ([SF.BARREL] + SF.CRATES, [SF.BARREL], SF.CRATES + [SF.BARREL], "table"),
    # 2026-12-22: the landing of an inn's guest floor once its rooms are let (maps/inn_rooms.py): a bench to wait on,
    # potted plants, the guests' barrels and chests; its middle stays open as the way to every room door
    # and its taproom below: the drink and the stores along the walls, tables in the middle; the beds are upstairs
    "taproom": ([SF.BARREL] + SF.CRATES[1:], [SF.BARREL], [SF.CHEST, SF.BARREL] + SF.CRATES[1:], "table"),
    "landing": ([SF.BENCH, POTS[0]], [POTS[1]], [SF.BARREL, SF.CHEST, POTS[0]], "none"),
}


def _furnish_room(m, room, z, purpose, rng, block, protect):
    """Place pieces one at a time; keep a piece only if every tile that was reachable still is."""
    xs = [p[0] for p in room]; ys = [p[1] for p in room]
    walls = _wallset()

    def is_wall(x, y):
        return any(i in walls for i, _a in m.items.get((x, y, z), []))
    starts = [p for p in room if p in protect] or [next(iter(room))]
    before = _reach(m, room, z, starts, block)
    placed = 0

    def try_put(x, y, iid):
        nonlocal before, placed
        if (x, y) not in room or (x, y) in protect or m.items.get((x, y, z)):
            return False
        m.put(x, y, z, iid, SF.FIXTURE if iid in SF.MOVABLE or iid in POTS else b"")   # potted plants are locked too
        after = _reach(m, room, z, starts, block)
        if len(after) < len(before) - (0 if _walkable(m, x, y, z, block) else 1):
            m.items.pop((x, y, z), None)
            return False
        before = after
        placed += 1
        return True

    north, west, rest, group = PLANS[purpose]
    k = 0
    for x in range(min(xs), max(xs) + 1):
        if (x, min(ys)) in room and is_wall(x, min(ys) - 1) and x % 2 == 0:
            try_put(x, min(ys), north[k % len(north)]); k += 1
    for y in range(min(ys) + 1, max(ys) + 1):
        if (min(xs), y) in room and is_wall(min(xs) - 1, y) and y % 3 == 0:
            try_put(min(xs), y, west[k % len(west)]); k += 1
    for x in range(min(xs), max(xs) + 1, 3):
        if (x, max(ys)) in room and is_wall(x, max(ys) + 1):
            try_put(x, max(ys), rest[k % len(rest)]); k += 1
    for y in range(min(ys) + 2, max(ys), 4):
        if (max(xs), y) in room and is_wall(max(xs) + 1, y):
            try_put(max(xs), y, rest[k % len(rest)]); k += 1
    # the middle: table groups on a grid with aisles between them
    W, H = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
    if group == "none":
        pass                                           # a room whose middle stays open (a fight is had there)
    elif W >= 7 and H >= 6:
        for gy in range(min(ys) + 3, max(ys) - 1, 5):
            for gx in range(min(xs) + 3, max(xs) - 1, 6):
                if group == "benches":
                    for dx in range(-1, 2):
                        try_put(gx + dx, gy, SF.BENCH)
                elif group == "council":
                    for dx in range(0, 3):
                        try_put(gx + dx, gy, SF.TABLE)
                        try_put(gx + dx, gy - 1, SF.CHAIR_S)
                        try_put(gx + dx, gy + 1, SF.CHAIR_N)
                elif group == "trade":
                    try_put(gx, gy, SF.BIG_TABLE); try_put(gx - 1, gy, SF.CHAIR_E); try_put(gx + 2, gy, SF.CHAIR_W)
                    try_put(gx + 1, gy + 1, rng.choice(SF.CRATES))
                elif group == "map":
                    try_put(gx, gy, SF.BIG_TABLE); try_put(gx, gy + 1, SF.CHAIR_N); try_put(gx - 1, gy, SF.CHAIR_E)
                    try_put(gx + 2, gy, SF.CHAIR_W)
                elif group == "desks":
                    try_put(gx, gy, SF.TABLE); try_put(gx, gy + 1, SF.CHAIR_N)
                    try_put(gx + 2, gy, SF.TABLE); try_put(gx + 2, gy + 1, SF.CHAIR_N)
                else:
                    if try_put(gx, gy, SF.TABLE):
                        try_put(gx - 1, gy, SF.CHAIR_E); try_put(gx + 1, gy, SF.CHAIR_W)
                        try_put(gx, gy - 1, SF.CHAIR_S); try_put(gx, gy + 1, SF.CHAIR_N)
    elif W >= 3 and H >= 3:
        cx, cy = (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2
        if try_put(cx, cy, SF.TABLE):
            try_put(cx, cy + 1, SF.CHAIR_N)
    # on the walls: lamps and pictures on the north and west walls
    SF._hang(m, min(xs), min(ys), max(xs), max(ys), z, 3, [(DG.LAMP_H, DG.LAMP_V), (rng.choice(WALL_ART), DG.LAMP_V)])
    if purpose == "hunters":
        # MW3 (2026-12-21): a hunters' room reads by its walls, which its NPCs never stand on: mounted heads on the west
        # wall, between its lamps (the heads are drawn for a west wall only; the north wall keeps its lamps)
        from mapgen import FAMILIES
        vs = {f["v"] for f in FAMILIES.values()} | {f["wv"] for f in FAMILIES.values() if f["wv"]}
        k = 0
        for y in range(min(ys) + 2, max(ys) + 1, 3):
            its = [i for i, _a in m.items.get((min(xs) - 1, y, z), [])]
            if (min(xs), y) in room and any(i in vs for i in its) and len(its) == 1:
                m.put(min(xs) - 1, y, z, TROPHY_HEADS[k % len(TROPHY_HEADS)]); k += 1
    return placed


def _protect(m, z, rect):
    """Tiles nothing may stand on: next to doors, doorways, stairs, ladders, teleports, signs, named points, NPCs."""
    x0, y0, w, h = rect
    out = set(DG.keep_clear(m, z))
    doors = _door_ids()
    special = doors | {1949, 2012, 5258, 1948, 413, 414, 369}
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            ids = [i for i, _a in m.items.get((x, y, z), [])] + [m.ground.get((x, y, z))]
            gap = (x in (x0, x0 + w - 1) or y in (y0, y0 + h - 1)) and (x, y, z) in m.ground and \
                not any(i in _wallset() for i in ids)
            if gap or any(i in special for i in ids):
                out |= {(x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
            # the tile you arrive on from a stair below (one north of the stair hole) and its neighbours
            if m.ground.get((x, y, z)) in (413, 414, 369):
                out |= {(x + a, y - 1 + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for n, (x, y, nz) in m.npcs:
        # MW3 (2026-12-21): the tile round an NPC, no longer two tiles: with three NPCs in the Hunters' Hall the wider
        # square covered 64 of its 72 tiles and the hall stayed bare (the walk check still keeps every NPC reachable)
        if nz == z:
            out |= {(x + a, y + b) for a in range(-1, 2) for b in range(-1, 2)}
    return out


def furnish(m, box, min_area=16, max_share=0.22):    # second look: rooms under a fifth full still read empty
    rng = random.Random(4471)
    block = _block_ids()
    x1, y1, x2, y2 = box
    names = getattr(m, "claimed", [])
    report = []
    from mapgen import Map
    rugs = set(Map.rug_family()) | {RED, RED_E, RED_S, RED_SE, WOVEN}
    for b in m.buildings:
        x0, y0, w, h = b["rect"]
        if not (x1 <= x0 < x2 and y1 <= y0 < y2):
            continue
        levels = list(range(b["top"], b["z"] + 1))
        let = any((x, y, z) in m.house for z in levels for x in range(x0 + 1, x0 + w - 1) for y in range(y0 + 1, y0 + h - 1))
        purpose = _purpose(m, (x0, y0, w, h), levels, names)
        if let and purpose != "inn":
            continue                                   # a home: its owner furnishes it
        for z in levels:
            protect = _protect(m, z, (x0, y0, w, h))
            for room in _rooms(m, (x0, y0, w, h), z):
                if len(room) < min_area:
                    continue
                # 2026-12-22: an inn with rooms to let (QA24) still has its public rooms dressed; the let rooms are
                # left to their tenants, and the guest floor's landing gets a landing's furniture, not beds
                if let and any((x, y, z) in m.house for x, y in room):
                    continue
                kind = purpose
                if let:
                    kind = "landing" if any((x, y, z) in m.house for x in range(x0, x0 + w)
                                            for y in range(y0, y0 + h)) else "taproom"
                # 2026-12-22: no carpet counts as furniture (the guildhall's whole blue rug made its bare hall read
                # as a fifth full, so it was never dressed)
                things = sum(1 for (x, y) in room if any(i not in rugs for i, _a in m.items.get((x, y, z), [])))
                if things / len(room) >= max_share:
                    continue
                n = _furnish_room(m, room, z, kind, rng, block, protect)
                report.append((kind, (x0, y0, z), len(room), n))
    return report
