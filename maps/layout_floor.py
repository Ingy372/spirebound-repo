"""Generic placeholder layout for floors 2-10 (roadmap phases 4-5). Content comes from maps/floors.py.
Each floor: a town (temple, depot, shops, houses, quest givers), roads, 6 hunting camps, a lake, an apex spawn with a
cave below (Contested/Deadzone), the Pass (field boss), a 3-level maze labyrinth (z 6, 5) and the boss room (z 4).
Named points are prefixed f<N>_ so scripts can find them. The real maps are MAP_REQUESTS.md M3.
A floor's real parts plug in through the hook points (HOOKS below): Floor 2's land, town, tower part and grounds each get
a module of their own, and the placeholder part is built only until that module exists."""

from floors import FLOORS, SIZE, origin

ID_PILLAR = 1296  # grey stone post (a free-standing column)
BIOME_KEYS = {"grass": "grass", "dried": "dried", "dirt": "dirt", "jungle": "jungle", "dirtfloor": "cavefloor",
              "sand": "sand", "cobble": "cobble", "gravel": "gravel", "stonefloor": "stonefloor", "rocksoil": "rocksoil",
              "earth": "earth", "swamp": "swamp", "mud": "mud", "wood": "wood", "snow": "snow", "blackmarble": "blackmarble"}


# each floor's taskmaster (Jay, 2026-11-13); keep in step with SpireTasks.MASTERS in lib/spirebound/tasks.lua
TASKMASTERS = {2: "Taskmaster Doral", 3: "Taskmaster Ilsa", 4: "Taskmaster Varn", 5: "Taskmaster Kesh", 6: "Taskmaster Brenna",
               7: "Taskmaster Otho", 8: "Taskmaster Sigra", 9: "Taskmaster Marlo", 10: "Taskmaster Quillan"}

# Hook points (roadmap HL1, docs/superpowers/specs/2026-12-07-floor2-plan.md section 7). A floor's real map is built in
# modules of its own, one per part, so the sessions building them never edit the same file. When a hook's module exists
# it replaces that part of the placeholder below; until it does, the old box is built and the map and every test keep
# working. Each module is imported from maps/ by name; every hook gets one argument, `ctx` (see _build):
#   "land"     maps/floor<n>_country.py  the open land. base(ctx): paints the ground in place of the flat lawn, its
#              accent blotches and the tree border. build(ctx): after the town, roads, grounds and tower part stand:
#              relief, water, landmarks, paths. finish(ctx): last of all (after the secrets and zones), dresses what is
#              still bare. While a land module exists the placeholder lake and the grounds' copse scatter are left out.
#   "town"     maps/highrest.py (Floor 2) the town, in place of the cobbled box. build(ctx) -> dict(rect=(tx, ty, tw, th),
#              temple=(x, y, z)) and sets the same points, NPCs and houses the box does (f<n>_temple, floor<n>_landing,
#              f<n>_down_src, beacon_<n>_1..4, the taskmaster). With LAYS_ROADS = True it lays its own main roads too.
#   "tower"    maps/floor<n>_spire.py    the apex, the Pass, the labyrinth and the boss room. build(ctx) sets the same
#              points (f<n>_apex*, f<n>_field_spawn, f<n>_pass_arena, f<n>_gate_pass_1/2, f<n>_lab*, f<n>_boss_*,
#              f<n>_gate_next, stair_floor<n+1>_src), the seal (m.seals) and the zones of the parts it builds.
#   "grounds"  maps/floor<n>_grounds.py  the hunting grounds and party caves, in place of wilds.py's shared skeleton.
#              build(ctx) -> the grounds' rectangles [(x, y, w, h)] in world coordinates.
#   "secrets"  maps/floor<n>_secrets.py  the floor's secrets as real places (HL6), in place of the 12 bare trigger tiles.
#              build(ctx): after the land is built; sets f<n>_secret_1..12 and the points its script reads.
#   "houses"   maps/floor<n>_houses.py   the estates, gold mansions and the floor's Spire Manor (HL11). build(ctx): after
#              the secrets; returns the town zones (x, y, w, h, z) its houses need on every storey. finish(ctx): after the
#              land's finish, clears what it scattered on the houses' door fronts, walks and gateways.
#   "arrival"  maps/floor<n>_arrival.py  where the stair from the floor below comes out (2026-12-08: Floor 2's ledge on the
#              Downs). build(ctx): last of all; sets floor<n>_landing.
#   "outlines" maps/floor<n>_outlines.py last of all: breaks straight grass and rock outlines (no grass squares, no
#              stepped rock), before Map.finish lays the edges.
HOOKS = {2: dict(land="floor2_country", town="highrest", tower="floor2_spire", grounds="floor2_grounds",
                 secrets="floor2_secrets", houses="floor2_houses", arrival="floor2_arrival", outlines="floor2_outlines")}


def hooks(n):
    """The hook modules that exist for floor n: {part: module}."""
    import importlib
    import importlib.util
    out = {}
    for part, name in HOOKS.get(n, {}).items():
        if importlib.util.find_spec(name) is not None:
            out[part] = importlib.import_module(name)
    return out


def build(m, n):
    found = hooks(n)
    if not found:
        return _build(m, n, {})
    # The floors built after this one keep exactly the random numbers they had (one shared m.rng): the old placeholder
    # build is run on a scratch map from the same starting state, and its end state is carried on after the real build.
    import mapgen
    ghost = mapgen.Map()
    ghost.rng.setstate(m.rng.getstate())
    _build(ghost, n, {})
    _build(m, n, found)
    m.rng.setstate(ghost.rng.getstate())


def _build(m, n, hk):
    spec = FLOORS[n]
    X0, Y0 = origin(n)
    Z = 7
    rng = m.rng
    base, accent, path = (BIOME_KEYS[k] for k in spec["biome"])
    P = f"f{n}_"
    town_id = n + 1
    ctx = dict(m=m, n=n, spec=spec, X0=X0, Y0=Y0, Z=Z, P=P, path=path, town_id=town_id, hooks=hk)
    land = hk.get("land")
    if land:
        land.base(ctx)
    else:
        _base(m, X0, Y0, Z, base, accent, rng)
    if hk.get("town"):
        _town = hk["town"].build(ctx)
        tx, ty, tw, th = ctx["town_rect"] = _town["rect"]
    else:
        tx, ty, tw, th = ctx["town_rect"] = _town_box(m, n, spec, X0, Y0, Z, P, town_id)
    cx, cy = tx + tw // 2, ty + th // 2

    # roads
    if not getattr(hk.get("town"), "LAYS_ROADS", False):
        m.road((X0 + 20, cy), (cx, cy), Z, key=path)
        m.road((cx, cy), (X0 + SIZE - 20, cy), Z, key=path)
        m.road((cx, Y0 + 90), (cx, ty), Z, key=path)

    # a lake for fishing (east); a land module makes the floor's own water
    if not land:
        lx, ly = X0 + SIZE - 70, Y0 + 120
        m.fill(lx, ly, 26, 14, Z, "water")
        m.points[P + "lake"] = (lx - 1, ly + 7, Z)

    grounds = []
    if hk.get("grounds"):
        grounds = hk["grounds"].build(ctx)
    elif has_plan(n):                                      # R13b/S6: the floor's real hunting grounds (maps/floor<n>_plan.py)
        grounds = _planned_grounds(m, n, X0, Y0, Z, path, scatter=not land)
    ctx["grounds"] = grounds
    # camps (placeholder; floors 3-10 until each gets its own plan)
    camps = [] if grounds else [(X0 + 20, Y0 + 150), (X0 + 70, Y0 + 210), (X0 + SIZE - 80, Y0 + 200), (X0 + SIZE - 70, Y0 + 40),
             (X0 + 160, Y0 + 130), (X0 + 40, Y0 + 90)]
    for i, (sx, sy) in enumerate(camps):
        m.scatter(sx, sy, 40, 35, Z, "bush" if base != "snow" else "boulder", 0.04)
        mons = spec["camp"]
        for j in range(3):
            mon = mons[(i + j) % len(mons)]
            px, py = sx + rng.randint(5, 34), sy + rng.randint(5, 29)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    m.clear_items(px + a, py + b, Z)
            m.monsters.append((mon, (px, py, Z), 3, 4, 60))
        if i in (1, 3):
            m.monsters.append((spec["elite"], (sx + 20, sy + 17, Z), 2, 1, 300))
        m.points[P + f"camp{i + 1}"] = (sx + 20, sy + 17, Z)

    # the apex, the Pass, the labyrinth and the boss room; their zones are set below, in the old order
    ctx["zones"] = []
    if hk.get("tower"):
        hk["tower"].build(ctx)
    else:
        _tower_box(m, ctx, cx)
    if land:                                               # relief, water, landmarks, once everything else stands
        land.build(ctx)

    # secrets: 12 trigger tiles spread over the camps and wilds (a secrets module builds real places instead)
    if hk.get("secrets"):
        hk["secrets"].build(ctx)
    if hk.get("houses"):                                   # HL11: estates, gold mansions and the manor
        ctx["house_zones"] = hk["houses"].build(ctx)
    spots = [] if hk.get("secrets") else [(X0 + 15 + (k * 23) % 260, Y0 + 100 + (k * 37) % 150) for k in range(40)]
    placed = 0
    for (sx, sy) in spots:
        if placed == 12:
            break
        p = (sx, sy, Z)
        in_ground = any(gx - 2 <= sx < gx + gw + 2 and gy - 2 <= sy < gy + gh + 2 for gx, gy, gw, gh in grounds)
        if in_ground or p in m.road_tiles or (land and not land.secret_spot_ok(ctx, p)):
            continue
        if p in m.ground and m.ground[p] not in (4597, 4609) and not m.house.get(p) and not (tx <= sx < tx + tw and ty <= sy < ty + th):
            m.clear_items(*p)
            placed += 1
            m.points[P + f"secret_{placed}"] = p

    # zones
    m.zone("open", X0, Y0, SIZE, SIZE)
    m.zone("guarded", tx - 40, ty - 40, tw + 80, th + 60, Z)
    for zn in ctx["zones"]:
        m.zone(*zn)
    m.zone("town", tx, ty, tw, th, Z)
    for zz in getattr(hk.get("town"), "UPPER", ()):        # a town module's upper storeys, knoll and roofs are town too
        m.zone("town", tx, ty, tw, th, zz)
    for zn in ctx.get("house_zones", ()):                  # every storey of every house outside the town is town too
        m.zone("town", *zn)
    if land:
        land.finish(ctx)
    if hk.get("houses"):
        hk["houses"].finish(ctx)
    if hk.get("arrival"):                                  # the stair from below comes out here (sets floor<n>_landing)
        hk["arrival"].build(ctx)
    if hk.get("outlines"):                                 # last: no grass squares, no stepped rock (HL2 look, 2026-12-21)
        hk["outlines"].build(ctx)


def has_plan(n):
    import importlib.util
    return importlib.util.find_spec(f"floor{n}_plan") is not None


def _planned_grounds(m, n, X0, Y0, Z, path, scatter=True):
    """A floor's walled hunting grounds (maps/floor<n>_plan.py), their party caves, the road spurs to their gates and
    the open land between. Returns the grounds' rectangles (world coordinates) so nothing else is placed on them."""
    import importlib
    import wilds
    plan = importlib.import_module(f"floor{n}_plan")
    CAMPS, SPURS = plan.CAMPS, plan.SPURS
    rects = []
    for c in CAMPS:
        L = wilds.build(m, c)
        if c.get("den"):
            wilds.cave(m, L)
        rects.append((X0 + c["x"], Y0 + c["y"], c["w"], c["h"]))
        pts = [(X0 + x, Y0 + y) for x, y in SPURS[c["id"]]]
        for a, b in zip(pts, pts[1:]):
            m.road(a, b, Z, key=path, wind=False)

    def busy(x, y):
        if (x, y, Z) in m.road_tiles:
            return True
        return any(gx - 2 <= x < gx + gw + 2 and gy - 2 <= y < gy + gh + 2 for gx, gy, gw, gh in rects)
    if not scatter:                                        # a land module dresses the open land itself
        return rects
    # the highland between the grounds: copses and stones, never on a road or against a ground's wall
    m.scatter(X0 + 4, Y0 + 4, 292, 200, Z, "tree", 0.025, avoid=lambda x, y: busy(x, y) or any(
        (x + a, y + b, Z) in m.road_tiles for a in (-1, 0, 1) for b in (-1, 0, 1)))
    m.scatter(X0 + 4, Y0 + 4, 292, 200, Z, "bush", 0.015, avoid=lambda x, y: busy(x, y) or any(
        (x + a, y + b, Z) in m.road_tiles for a in (-1, 0, 1) for b in (-1, 0, 1)))
    return rects


def _base(m, X0, Y0, Z, base, accent, rng):
    """The placeholder land: one ground, accent patches, a tree border."""
    m.fill(X0, Y0, SIZE, SIZE, Z, base)
    for _ in range(25):                                    # accent patches: ragged blobs, never hard-edged squares
        ax, ay = X0 + rng.randint(15, SIZE - 15), Y0 + rng.randint(15, SIZE - 15)
        rx, ry = rng.randint(4, 12), rng.randint(4, 12)
        for yy in range(ay - ry - 2, ay + ry + 3):
            for xx in range(ax - rx - 2, ax + rx + 3):
                d = ((xx - ax) / (rx + 0.5)) ** 2 + ((yy - ay) / (ry + 0.5)) ** 2
                if d <= 1.0 - 0.35 * rng.random():
                    m.ground[(xx, yy, Z)] = m.pick(accent)
    for y in range(Y0, Y0 + SIZE):
        for x in range(X0, X0 + SIZE):
            if x < X0 + 3 or y < Y0 + 3 or x >= X0 + SIZE - 3 or y >= Y0 + SIZE - 3:
                m.put(x, y, Z, m.pick("tree"))


def _town_box(m, n, spec, X0, Y0, Z, P, town_id):
    """The placeholder town (south centre): a cobbled box with a wall, temple, depot, shops and houses."""
    tw, th = 90, 70
    tx, ty = X0 + (SIZE - tw) // 2, Y0 + SIZE - th - 20
    m.fill(tx, ty, tw, th, Z, "cobble")
    gates = {(tx + tw // 2, ty), (tx + tw // 2 + 1, ty), (tx, ty + th // 2), (tx, ty + th // 2 + 1),
             (tx + tw - 1, ty + th // 2), (tx + tw - 1, ty + th // 2 + 1)}
    m.walls(tx, ty, tw, th, Z, gaps=gates)
    m.flag(tx + 1, ty + 1, tw - 2, th - 2, Z, 0x0001)
    tpx, tpy = tx + 35, ty + 24
    m.building(tpx, tpy, 20, 12, Z, floor="marble", door_side="s")
    temple = (tpx + 10, tpy + 6, Z)
    m.put(tpx + 10, tpy + 2, Z, 3515)
    for i, sid in enumerate(range(16198, 16203)):
        m.put(tpx + 2 + i * 3, tpy + 1, Z, sid)
    m.towns.append((town_id, spec["town"], temple))
    m.points[P + "temple"] = temple
    m.points[f"floor{n}_landing"] = (temple[0], temple[1] + 2, Z)
    m.points[P + "down_src"] = (tpx + 3, tpy + 9, Z)  # portal back down (linked in tools/mapgen.py)
    m.sign(tpx + 4, tpy + 9, Z, f"Portal down to Floor {n - 1}.")
    m.npcs.append((f"Priest of {spec['town']}", (tpx + 15, tpy + 4, Z)))
    m.sign(tpx + 9, tpy + 10, Z, f"{spec['town']} Temple. Floor {n}: {spec['name']}.")
    for i in range(4):                                     # the Floor Beacon (DESIGN 3.6): four fire bowls by the temple door
        m.put(tpx + 13 + i * 2, tpy + 14, Z, 30964)
        m.points[f"beacon_{n}_{i + 1}"] = (tpx + 13 + i * 2, tpy + 14, Z)
    m.sign(tpx + 15, tpy + 16, Z, f"The Floor {n} Beacon. Light a fire bowl with a Beacon Ember: +5% experience and loot on this floor for an hour.")
    dx, dy = tx + 6, ty + 6
    m.building(dx, dy, 16, 10, Z, floor="wood", door_side="s")
    for i in range(4):
        m.depot(dx + 3 + i * 3, dy + 1, Z, town_id)
    m.put(dx + 14, dy + 8, Z, 3501)
    m.npcs.append((f"Quartermaster of {spec['town']}", (dx + 3, dy + 6, Z)))
    m.npcs.append((TASKMASTERS[n], (dx + 11, dy + 6, Z)))  # task menu (server: lib/spirebound/tasks.lua MASTERS)
    for i, role in enumerate(["Banker", "Merchant", "Outfitter"]):
        sx = tx + 28 + i * 14
        m.building(sx, ty + 6, 12, 9, Z, floor="wood", door_side="s")
        m.sign(sx + 6, ty + 15, Z, f"{spec['town']} {role}")
        m.npcs.append((f"{role} of {spec['town']}", (sx + 6, ty + 10, Z)))
    m.npcs.append((f"Elder of {spec['town']}", (tx + 74, ty + 30, Z)))     # quest giver
    m.npcs.append((f"Scout of {spec['town']}", (tx + tw // 2 + 3, ty + 3, Z)))  # quest giver at the north gate
    hid0 = 100 * n
    for i in range(6):
        hx, hy = tx + 8 + (i % 3) * 24, ty + 44 + (i // 3) * 12
        m.house_building(hid0 + i, f"{spec['town']} House {i + 1}", hx, hy, 9, 8, Z, town=town_id, rent=2000 * n + 500 * i, door_side="n")

    return tx, ty, tw, th


def _tower_box(m, ctx, cx):
    """The placeholder tower part: the apex spawn (north-west) with a cave below, the Pass, a three-level maze and the
    boss room. Its zones go to ctx["zones"] (set after "guarded", in the order they always were)."""
    n, spec, X0, Y0, Z, P = ctx["n"], ctx["spec"], ctx["X0"], ctx["Y0"], ctx["Z"], ctx["P"]
    # apex spawn (north-west) + cave below
    ax, ay = X0 + 20, Y0 + 20
    m.fill(ax, ay, 40, 40, Z, "stonefloor")
    m.walls(ax, ay, 40, 40, Z, gaps={(ax + 20, ay + 39), (ax + 21, ay + 39)})
    m.walls(ax + 10, ay + 10, 20, 20, Z, gaps={(ax + 20, ay + 29)})
    m.monsters.append((spec["apex"], (ax + 8, ay + 32, Z), 3, 3, 90))
    m.monsters.append((spec["apex"], (ax + 20, ay + 20, Z), 4, 7, 90))
    m.fill(ax, ay, 40, 40, 8, "cavefloor")
    m.walls(ax, ay, 40, 40, 8)
    m.teleport((ax + 36, ay + 3, Z), (ax + 4, ay + 4, 8), P + "apex_rope")
    m.teleport((ax + 3, ay + 3, 8), (ax + 35, ay + 4, Z), P + "apex_cave_exit")
    m.monsters.append((spec["apex"], (ax + 20, ay + 20, 8), 5, 8, 90))
    import dungeon as DG                                   # light across the cave, not only on its walls (MW8)
    DG.hang(m, ax, ay, 40, 40, 8, every=6, h_item=DG.TORCH_H, v_item=DG.TORCH_V)
    for gx in range(ax + 10, ax + 40, 10):
        for gy in range(ay + 10, ay + 40, 10):
            if (gx, gy) != (ax + 20, ay + 20):             # the wyrms' own spot stays free
                m.put(gx, gy, 8, DG.COAL_BASIN)
    m.points[P + "apex"] = (ax + 20, ay + 36, Z)

    # the Pass + labyrinth + boss room (north centre)
    px, py = cx - 12, Y0 + 70
    m.fill(px, py, 24, 20, Z, "stonefloor")
    for yy in range(py, py + 20):                          # no trees or bushes left standing in the arena (as Floor 1)
        for xx in range(px, px + 24):
            m.clear_items(xx, yy, Z)
    m.walls(px, py, 24, 20, Z, gaps={(px + 12, py + 19), (px + 13, py + 19), (px + 12, py), (px + 13, py)})
    m.points[P + "field_spawn"] = (px + 12, py + 9, Z)
    m.points[P + "pass_arena"] = (px + 12, py + 10, Z)
    for i, gx in enumerate((px + 12, px + 13)):
        m.put(gx, py, Z, 1772)
        m.points[P + f"gate_pass_{i + 1}"] = (gx, py, Z)
    labx, laby = px - 12, Y0 + 8
    e1, x1 = m.maze(labx, laby, 16, 11, Z, seed=100 + n)
    H = 11 * 3 + 1
    entry_col = (px + 12 - labx) // 3 * 3 + 1
    # corridor from the Pass to the maze, walled on both sides as Floor 1's is (map review M1 / MR1: it was open ground,
    # so the maze could be entered past the arena without beating the field boss). The two-tile opening in the maze's
    # south wall, then a stone-floored lane wide enough to cover it and both boulders; left wall on the open ground,
    # right wall on the floor, the Pass's own north wall closing the south end.
    for xx in (labx + entry_col, labx + entry_col + 1):
        m.ground[(xx, laby + H - 1, Z)] = 416
        m.clear_items(xx, laby + H - 1, Z)
    c0 = min(labx + entry_col, px + 12) - 1                # the lane's west wall
    c1 = max(labx + entry_col + 1, px + 13) + 1            # the lane's east wall
    m.fill(c0 + 1, laby + H, c1 - c0 - 1, py - (laby + H), Z, "stonefloor")
    for yy in range(laby + H, py):                         # the lane, its walls and one tile of open ground either side
        for xx in range(c0 - 1, c1 + 2):
            m.clear_items(xx, yy, Z)
    m.autowall([(xx, yy) for yy in range(laby + H, py) for xx in (c0, c1)], Z, "stone")
    # the seal test (tools/mapgen.py): with the boulders in place, no walk from this floor's temple may reach the maze
    m.seals = getattr(m, "seals", []) + [dict(name=f"Floor {n} Pass", floor=n, home=P + "temple",
                                              boulders=[(px + 12, py, Z), (px + 13, py, Z)],
                                              inside=(labx + entry_col, laby + H - 2, Z),
                                              box=(labx, laby, labx + 16 * 3 + 1, py + 20))]
    e2, x2 = m.maze(labx, laby, 16, 11, 6, seed=200 + n)
    e3, x3 = m.maze(labx, laby, 16, 11, 5, seed=300 + n)
    m.teleport(x1, (e2[0] + 1, e2[1], 6), P + "lab1_up")
    m.teleport(x2, (e3[0] + 1, e3[1], 5), P + "lab2_up")
    m.teleport(e2, (x1[0] + 1, x1[1], Z), P + "lab2_down")
    m.teleport(e3, (x2[0] + 1, x2[1], 6), P + "lab3_down")
    for zz in (Z, 6, 5):
        m.monsters.append((spec["labyrinth"], (labx + 24, laby + 16, zz), 5, 5, 90))
    bx, by, bz = labx + 9, laby + 2, 4
    m.fill(bx, by, 30, 24, bz, "stonefloor")
    m.walls(bx, by, 30, 24, bz)
    m.teleport(x3, (bx + 15, by + 21, bz), P + "lab3_up")
    m.teleport((bx + 15, by + 22, bz), (x3[0] + 1, x3[1], 5), P + "boss_exit")
    m.points[P + "boss_spawn"] = (bx + 15, by + 10, bz)
    m.points[P + "boss_nw"] = (bx + 1, by + 1, bz)
    m.points[P + "boss_se"] = (bx + 28, by + 22, bz)
    m.sign(bx + 13, by + 21, bz, "Beyond this door the tower's protection ends.")
    m.put(bx + 15, by + 2, bz, 1772)
    m.points[P + "gate_next"] = (bx + 15, by + 2, bz)
    # the stair sits in a walled back chamber: the boulder tile is the only way in (no walking around it)
    for wx in range(bx + 1, bx + 29):
        if wx != bx + 15:
            m.put(wx, by + 2, bz, 1271)  # horizontal brick wall (tools/mapgen.py ID["wall_h"])
    m.points[f"stair_floor{n + 1}_src"] = (bx + 15, by + 1, bz)

    # Floor 8: the hidden Twin Fang trial (DESIGN.md 5.6): a stone circle inside the apex cave
    if n == 8:
        tf = (ax + 30, ay + 30, 8)
        m.clear_items(*tf)
        m.points["twin_fang_trial"] = tf
    ctx["zones"] += [("contested", ax - 5, ay - 5, 50, 50, Z), ("deadzone", ax + 10, ay + 10, 20, 20, Z),
                     ("deadzone", ax, ay, 40, 40, 8), ("bossroom", px, py, 24, 20, Z), ("bossroom", bx, by, 30, 24, bz)]
