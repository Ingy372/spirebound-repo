"""Floor 2's arrival: the ledge on the Downs where the stair from Floor 1 comes out (the plan, section 4: "The stair from
Floor 1 arrives here, on a ledge with a view north to the town"). Until 2026-12-08 the landing was two tiles south of
Highrest's temple, so nobody walked up into town on arriving (Floor 2 first walk, fault 9). Now a climber comes out on
a ledge of rock beside the West road, with the town's walls up the road to the east, and walks the road, the West
Gate and the Switchback up to the inn and the temple: the first-arrival moment. The temple stays Highrest's home point
(death, the Verdant Waycrystal: f2_temple).

The ledge: a platform of rock soil, low stones along its back, the stair head (where the climber stands on arriving),
a marker stone with the sign, a herders' lantern, a bench, and a short path down to the West road. The ledge is a safe zone (the "town" tier); the road is not.

Hooked in by maps/layout_floor.py (HOOKS[2]["arrival"]) last of all, after the land and the houses are finished, so
nothing scattered later lands on it. Sets floor2_landing (tools/mapgen.py points the stair from Floor 1 at it).
"""
Z = 7
ROCKSOIL = [4394, 4395]
STONES = [1772, 1843, 1851, 1853]       # low boulders along the back of the ledge
MARKER = 1822                           # a stone pile: the marker stone the sign stands by
SIGN = 2012
LANTERN = 2109                          # the herders' lantern on a pole (maps/lighting.py F2_POLE)
BENCH = 2370

# the ledge in tiles from Floor 2's corner: west of Highrest, north of the West road, south of the orchard
LEDGE = (57, 237, 8, 5)                 # x, y, w, h
LANDING = (61, 239)                     # the stair head: where the climber stands on arriving
PATH = [(61, 241), (61, 244)]           # down to the West road


def build(ctx):
    m, X0, Y0 = ctx["m"], ctx["X0"], ctx["Y0"]
    lx, ly, lw, lh = LEDGE
    cells = [(X0 + x, Y0 + y) for x in range(lx, lx + lw) for y in range(ly, ly + lh)]
    for k, (x, y) in enumerate(cells):
        if (x, y, Z) in m.ground:
            m.clear_items(x, y, Z)
            m.ground[(x, y, Z)] = ROCKSOIL[(x * 7 + y * 3) % 2]
    # the back of the ledge: low stones on its north row, leaving the middle open as the view
    for x in range(lx, lx + lw):
        if x in (lx + 3, lx + 4):
            continue
        m.put(X0 + x, Y0 + ly, Z, STONES[x % len(STONES)])
    ax, ay = X0 + LANDING[0], Y0 + LANDING[1]
    m.put(ax - 2, ay, Z, MARKER)
    m.sign(ax - 2, ay + 1, Z, "The Highrest Highlands, Floor 2. The stair from below comes out on this ledge. Highrest is east "
                              "along the road: through the West Gate and up the Switchback, under its lamps, to the inn and "
                              "the temple, where a fallen climber wakes.")
    m.put(ax + 2, ay, Z, LANTERN)
    m.put(ax + 2, ay + 1, Z, BENCH)
    m.road((X0 + PATH[0][0], Y0 + PATH[0][1]), (X0 + PATH[1][0], Y0 + PATH[1][1]), Z, key=ctx["path"], wind=False)
    # the ledge itself is a safe place, as the old landing by the temple was (lead's call after the second walk,
    # 2026-12-08: an arriving climber must not be killable on landing); the road beyond stays as the land has it.
    # Zones listed later win, and this hook runs after the land's and the town's.
    m.zone("town", X0 + lx, Y0 + ly, lw, lh, Z)
    # Jay, 2026-12-14 (Q153): "every floor should have at least 1 totally safe area from both monster and players":
    # the ledge is a full protection zone (1 = TILE_PZ in tools/mapgen.py), as a temple is
    m.flag(X0 + lx, Y0 + ly, lw, lh, Z, 0x0001)
    m.points["floor2_landing"] = (ax, ay, Z)
    m.points["f2_arrival_ledge"] = (ax, ay, Z)
