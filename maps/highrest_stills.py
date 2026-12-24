"""HB12 in Highrest: the ten house set pieces (tools/make_house_set.py, STILL) in the town's own rooms and in the yards of
its houses, estates and gold mansions. The estates' rooms and the Spire Manor get theirs from maps/estates.py and
maps/floor2_houses.py; the small gold houses are sold empty, on both floors, so theirs stand outside.

Run by tools/mapgen.py after Map.finish: every object is whole by then and no dice are thrown any more, so nothing else on
the map moves. Every piece goes against a wall (or beside a house) where it leaves each tile round it reachable, never by
a door, a stair or somebody's post; estates.settle_stills looks at them all once more afterwards."""
import estates as EST
import highrest_plan as P

Z, UP = 7, 6
# building, storey, room (x0, y0, x1, y1 inside its walls, from the building's corner; None: the whole room), pieces
ROOMS = [
    ("inn", Z, (1, 1, 12, 5), ("house_kettle_stand", "house_hound_bed")),             # by the hearth
    ("inn", Z, (8, 5, 12, 11), ("house_pantry_shelf", "house_herb_rack")),            # behind the bar
    ("inn", UP, (1, 1, 5, 5), ("house_wash_stand",)),                                 # the three guest rooms
    ("inn", UP, (7, 1, 12, 5), ("house_wash_stand",)),
    ("inn", UP, (1, 7, 5, 11), ("house_wash_stand",)),
    ("depot", UP, None, ("house_wash_stand",)),                                       # the loft keeper's corner
    ("moot", Z, None, ("house_map_table", "house_shard_chime")),
    ("watch", Z, None, ("house_hound_bed",)),
    ("watch", UP, None, ("house_wash_stand",)),
    ("tally", Z, None, ("house_map_table", "house_hound_bed")),
    ("stable", Z, None, ("house_hound_bed",)),
    ("rune", Z, None, ("house_herb_rack", "house_shard_chime")),
]
YARD = ("house_clothes_line", "house_bee_skep", "house_herb_rack", "house_dovecote")
PAVED = {429, 430, 436, 416, 870}


def _clear(m, z):
    """Tiles next to a named point (an NPC's post, a quest's spot) stay free."""
    return {(p[0] + a, p[1] + b) for p in m.points.values() if p[2] == z for a in (-1, 0, 1) for b in (-1, 0, 1)}


def _by_wall(m, x, y, z):
    from mapgen import WALL_IDS
    return any(i in WALL_IDS for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)) for i, _a in m.items.get((x + a, y + b, z), []))


def _room(m, rect, z, names, clear):
    left = []
    for name in names:
        for x, y in EST._edge(rect):
            p = (x, y, z)
            if p in m.ground and not m.items.get(p) and (x, y) not in clear and _by_wall(m, x, y, z) \
                    and EST._walk_ok(m, None, p) and EST.leaves_way_open(m, None, x, y, z, box=12):
                m.put(x, y, z, EST._set()[name])
                break
        else:
            left.append(name)
    return left


def _yard(m, hid, name, clear):
    """Beside the house, on open grass or earth: at its back or sides first, never on a road, a paving or a front step."""
    x0, y0, w, h, _ = m.houses[hid]["rect"]
    ex, ey, _ = m.houses[hid]["entry"]
    best = None
    sheds = [b["rect"] for b in m.buildings if b["z"] == Z]
    for y in range(y0 - 4, y0 + h + 4):
        for x in range(x0 - 4, x0 + w + 4):
            p = (x, y, Z)
            out = max(x0 - x, x - (x0 + w - 1), y0 - y, y - (y0 + h - 1))
            beside = x0 <= x < x0 + w or y0 <= y < y0 + h           # along a wall, not off a corner
            indoors = any(bx <= x < bx + bw and by <= y < by + bh for bx, by, bw, bh in sheds)
            if out < 1 or not beside or indoors or m.items.get(p) or p in m.house or p in m.road_tiles or m.ground.get(p) in PAVED or (x, y) in clear:
                continue
            if any((x + a, y + b, Z) in m.road_tiles or m.ground.get((x + a, y + b, Z)) in PAVED
                   for a in (-1, 0, 1) for b in (-1, 0, 1)) or max(abs(x - ex), abs(y - ey)) < 3:
                continue
            if not EST._walk_ok(m, None, p) or not EST.leaves_way_open(m, None, x, y, Z, box=8):
                continue
            key = (out, -max(abs(x - ex), abs(y - ey)), y, x)      # close to the wall, far from the front door
            if best is None or key < best[0]:
                best = (key, x, y)
    if best:
        m.put(best[1], best[2], Z, EST._set()[name])
        return best[1], best[2]
    return None


def place(m, corner=(2000, 1000)):
    ox, oy = corner[0] + P.TOWN[0], corner[1] + P.TOWN[1]
    B = {b["key"]: b["rect"] for b in P.BUILDINGS}
    left, m.highrest_stills = [], []
    before = len(m.items)
    for key, z, room, names in ROOMS:
        x0, y0, w, h = B[key]
        a, b, c, d = room or (1, 1, w - 2, h - 2)
        rect = (ox + x0 + a, oy + y0 + b, ox + x0 + c, oy + y0 + d)
        left += [f"{key} {n[6:]}" for n in _room(m, rect, z, names, _clear(m, z))]
    clear = _clear(m, Z)
    k = yards = 0
    for hid in sorted(m.houses):
        own = hid < 220                                      # Highrest's own six and the estates: each one; the lanes' small
        if not 200 <= hid <= 259 or hid == 229 or (hid >= 230 and hid % 2):      # houses every other one (229: the manor)
            continue
        got = _yard(m, hid, YARD[k % len(YARD)], clear)
        k += 1
        if got:
            yards += 1
            m.highrest_stills.append((*got, Z, hid))
        elif own or hid < 230:
            left.append(f"yard of {m.houses[hid]['name']}")
    print(f"Highrest's house set pieces: {len(m.items) - before - yards} in the town's rooms, {yards} in yards"
          + (f"; no room for: {', '.join(left)}" if left else ""))
