"""Highrest, Floor 2's town (roadmap HL3; the brief is section 5 of docs/superpowers/specs/2026-12-07-floor2-plan.md):
the tile plan, in one place. Built by maps/highrest.py, hooked in by maps/layout_floor.py (HOOKS[2]["town"]).

A herders' and climbers' town on the cliff terrace, smaller than Hearthgate but denser. Stone and timber walls under
turf and slate roofs (Hearthgate is white plaster, brick and sandstone under red tile and straw); its streets are grey
setts and gravel on rock soil and tough grass, not paving on lawns. Nothing is on a grid and no street is straight.

How it is laid out (town coordinates: x 0..89 west to east, y 0..69 north to south; world = Floor 2's corner + TOWN):
  * The landward side is the north (the Shelf, where the Pass road comes down): a stone wall along the north edge and
    down the west and east sides as far as the two side gates. Below the gates the town ends at the cliff: crags of rock
    along the west, south and east edges, never a wall.
  * Three gates, where the floor's three roads arrive: the North Gate (the Pass road), the West Gate (the Downs road,
    from the Grazing Downs and the herders' country) and the East Gate (the Flats road).
  * The Switchback: inside the West Gate the road climbs the last rise in three legs between rock shoulders and comes
    out at the inn, the Tethered Ram, at its top. (Floor 2's steps are cliff lines of raised rock and roads go through
    cuts in them, HL1; the climb is drawn the same way, so the legs are walked on one level.)
  * The Crown: the highest rock in town, north of the market. The temple stands in its lap, the rock rising behind it
    and on both sides, its slab forecourt (the Floor Beacon's four fire bowls) opening south onto the market. Climbers
    arriving from Floor 1 come out in the temple and step straight out into the town. (The temple stays on the street
    level: Floor 2's walk test and seal check walk from f2_temple on one level; a temple up on the rock would need them
    to follow ramps, a change for every floor.)
  * The Market (Shearing Square): an irregular square where the three streets meet, with the draw well, the climbers'
    cairn, wool and hide stalls, and the cracked flagstone (a secret's hint, HL6).
  * Around it: the Old Wool Hall (the depot, with the old wool loft upstairs), the Forge (bank, smithy and armoury under
    one roof, its yard behind), the shops of the Quartermaster, the Merchant, the Outfitter (with the tailor's loft)
    and the Runewright, the Moot House (the Elder), the Gate Watch (the Scout), the Tally House (Taskmaster Doral) and
    the stable yard by the East Gate (built and shut until mounts come, HL10).
  * Two house streets follow the cliff: Ledge Row, a terrace of houses on the rise under the Switchback, and Rimside,
    the lane along the southern crags, with the goods winch at the cliff edge where the town's goods come up from the
    Downs. Six houses (ids 200-205, kept), each a different shape (an L with a wing, two with an upstairs, a long
    house, a cottage with a lean-to, one turned to face its stair) and a different plan inside (maps/house_plans.py).
  * Lookouts at the street ends: the West Lookout at the end of Ledge Row and the Rim Lookout at the east end of
    Rimside, each with a telescope, a bench and a lamp.

Everything here is (Claude's call, Jay can veto). Rectangles are (x, y, w, h) and include their walls; doors are the
doorway tile; streets are lists of bends with the width at each.
"""

W, H = 90, 70
TOWN = (105, 210)                  # the town's corner, in tiles from Floor 2's corner (where the placeholder box stood)

# ------------------------------------------------------------------ the wall (landward side only) and the gates
WALL_N = [(x, 0) for x in range(W)]
WALL_W = [(0, y) for y in range(0, 34)]
WALL_E = [(W - 1, y) for y in range(0, 31)]
GATES = {"north": [(44, 0), (45, 0), (46, 0)], "west": [(0, 34), (0, 35), (0, 36)],
         "east": [(W - 1, 31), (W - 1, 32), (W - 1, 33)]}

# ------------------------------------------------------------------ the rock (raised; nobody walks on it)
# The Switchback's shoulders: leg A (y 34-36) runs east from the West Gate, turns up at x 16-18 into leg B (y 28-30),
# which runs west and turns up at x 1-3 into leg C (y 22-24), the street in front of the inn.
ROCK_RECTS = [
    (1, 31, 15, 3),                # between legs A and B
    (4, 25, 20, 3),                # between legs B and C
    (19, 25, 5, 16),               # the east shoulder: closes legs A and B
]
CLIFF_DEPTH = (2, 4)               # the crags along the cliff edges: this many tiles deep (by noise)
CLIFF_FROM = {"west": 37, "east": 34}   # the west and east edges are cliff south of their gates; the south edge all along

# ------------------------------------------------------------------ the Crown: the rock round the temple
KNOLL_C, KNOLL_R = (63, 9), (12.5, 10.0)
KNOLL_X, KNOLL_Y = (50, 74), (2, 19)   # the rock's columns and rows (Gate Street and Tally Lane run either side)
TEMPLE = (55, 6, 17, 12)           # in the Crown's lap, one tile of ground round it; door south at (63, 17)
FORECOURT = (54, 18, 20, 5)        # slabs from the temple door to the market; the Beacon's bowls stand here
BEACONS = [(58, 20), (60, 20), (66, 20), (68, 20)]
TEMPLE_SPOT = (63, 12)             # f2_temple: where climbers arrive and come back to life
ALTAR = (63, 8)
PORTAL_DOWN = (57, 15)             # f2_down_src: the way back down to Floor 1

# ------------------------------------------------------------------ the market
SQUARE_C, SQUARE_R = (50, 30), (13.5, 8.0)
WELL = (55, 26)
CAIRN = (46, 29)                   # the climbers' cairn
CRACKED = (49, 33)                 # the cracked flagstone (f2_cracked_flagstone; HL6 builds the secret under it)

# ------------------------------------------------------------------ streets: (name, ground, [(x, y) bends], [widths])
SETTS, LANE, SLABS = 436, 103, 430   # grey setts for the streets, trodden earth for the lanes, slabs
STREETS = [
    ("Gate Street", SETTS, [(45, 1), (45, 7), (44, 13), (45, 18), (46, 23)], [3, 3, 3, 3, 3]),
    ("the Switchback", SETTS, [(1, 35), (17, 35), (17, 29), (2, 29), (2, 23)], [3, 3, 3, 3, 3]),
    ("West Street", SETTS, [(2, 23), (12, 23), (24, 23), (31, 22), (38, 25)], [3, 3, 3, 3, 3]),
    ("East Street", SETTS, [(88, 32), (80, 32), (72, 30), (63, 29)], [3, 3, 3, 3]),
    ("Fold Lane", LANE, [(43, 8), (34, 8), (24, 8), (16, 7), (10, 8)], [2, 2, 2, 2, 2]),
    ("Tally Lane", LANE, [(76, 29), (76, 22), (77, 14), (76, 6)], [2, 2, 2, 2]),
    ("Ledge Row", SETTS, [(38, 37), (32, 41), (24, 46), (14, 46), (5, 46)], [3, 3, 2, 3, 2]),
    ("Winch Lane", SETTS, [(51, 38), (51, 46), (50, 54), (50, 60)], [3, 3, 3, 3]),
    ("Rimside", LANE, [(4, 60), (14, 61), (28, 61), (40, 60), (50, 60), (60, 59), (70, 58), (80, 56), (85, 52)],
     [2, 2, 3, 2, 3, 2, 2, 3, 2]),
    ("Forge Lane", LANE, [(65, 32), (65, 40), (64, 48), (66, 54), (67, 58)], [2, 2, 2, 2, 2]),
    ("Wool Lane", LANE, [(49, 48), (43, 48), (36, 48), (30, 49)], [2, 2, 2, 2]),
    ("Crown Steps", SLABS, [(63, 23), (60, 25), (57, 27)], [3, 3, 3]),
]
SQUARE_GROUND = SETTS              # the market: setts, with a ring of slabs round the cairn

# ------------------------------------------------------------------ public buildings
# key: name (what the sign and maps/furnish.py read), rect, style, roof, door side, door tile (None = the middle of
# that side), upper storeys, who works there (an NPC the server has) or the spot kept for one HL5 adds
BUILDINGS = [
    dict(key="inn", name="The Tethered Ram, inn", rect=(2, 9, 14, 13), style="timber", roof="moss", door="s",
         at=(9, 21), storeys=2, stairs=(13, 12), spot=("f2_npc_innkeeper", (12, 16))),
    dict(key="depot", name="The Old Wool Hall", rect=(17, 9, 19, 13), style="stone", roof="shingle", door="s",
         at=(26, 21), storeys=2, stairs=(33, 19), spot=("f2_npc_woolfactor", (32, 15))),   # FB5: at the clerk's desk
    dict(key="moot", name="The Moot House", rect=(18, 1, 14, 6), style="stone", roof="moss", door="s", at=(24, 6),
         npc=("Elder of Highrest", (24, 3))),
    dict(key="watch", name="The Gate Watch, guard", rect=(36, 1, 7, 6), style="stone", roof="shingle", door="e",
         at=(42, 4), storeys=2, stairs=(38, 4)),
    dict(key="tally", name="The Tally House", rect=(78, 1, 11, 10), style="stone", roof="shingle", door="w", at=(78, 6),
         npc=("Taskmaster Doral", (83, 5))),
    dict(key="stable", name="Highrest Stable", rect=(79, 12, 10, 9), style="timber", roof="moss", door="s",
         at=(83, 20), shut=True, spot=("f2_npc_stablemaster", (81, 24))),
    dict(key="forge", name="The Forge: bank, smith and armourer", rect=(67, 35, 21, 11), style="stone", roof="shingle",
         door="n", at=(70, 35), gaps=[(77, 35), (84, 35)], inner=[73, 80],
         npc=("Banker of Highrest", (70, 38)), spots=[("f2_npc_smith", (77, 39)), ("f2_npc_armourer", (84, 39))]),
    dict(key="qm", name="Quartermaster's store", rect=(36, 39, 11, 8), style="stone", roof="moss", door="n",
         at=(41, 39), npc=("Quartermaster of Highrest", (41, 43))),
    dict(key="merchant", name="Merchant's trading house", rect=(54, 39, 10, 9), style="timber", roof="shingle",
         door="n", at=(58, 39), npc=("Merchant of Highrest", (58, 43))),
    dict(key="outfitter", name="Outfitter and tailor's shop", rect=(54, 49, 9, 8), style="timber", roof="moss",
         door="w", at=(54, 52), storeys=2, stairs=(60, 54), npc=("Outfitter of Highrest", (57, 51))),
    dict(key="rune", name="The Runewright's shop", rect=(41, 49, 7, 8), style="stone", roof="shingle", door="e",
         at=(47, 52), spot=("f2_npc_runewright", (44, 51))),
    dict(key="ropewalk", name="The Ropewalk, rope-makers' shed", rect=(56, 61, 24, 5), style="timber", roof="moss",
         door="n", at=(66, 61), gaps=[(74, 61)], spot=("f2_npc_ropemaker", (58, 62))),   # FB5: the sales corner
]
SCOUT = (47, 3)                    # the Scout of Highrest stands at the North Gate (the quests say so)

# ------------------------------------------------------------------ houses (ids kept from the placeholder: 200-205)
# A = the house; wing = a room joined on (an L); leanto = a shed with its own opening (gap); yard = its outside thing
HOUSES = [
    # Ledge Row's north side: their backs close the Switchback's first leg (a garden wall closes the gap between them)
    dict(hid=200, name="Ledge Row 1", A=(1, 37, 9, 8), door="s", style="stone", roof="moss", yard="drying"),
    dict(hid=201, name="Ledge Row 2", A=(11, 37, 8, 8), door="s", style="timber", roof="moss", storeys=2,
         yard="woodpile"),
    # between Ledge Row and Rimside, facing one street or the other
    dict(hid=202, name="Rimside 1", A=(2, 52, 9, 6), door="s", style="stone", roof="shingle", wing=(2, 48, 5, 5),
         yard="hens"),
    dict(hid=203, name="Ledge Row 3", A=(13, 48, 11, 7), door="n", style="timber", roof="moss", yard="vegbed"),
    dict(hid=204, name="Rimside 2", A=(26, 52, 8, 7), door="s", style="stone", roof="shingle", storeys=2,
         yard="ropes"),
    dict(hid=205, name="Rimside 3", A=(35, 50, 6, 6), door="n", style="timber", roof="moss", leanto=(35, 55, 6, 4),
         gap=(37, 58), yard="trough"),
]
GARDEN_WALL = [(10, y) for y in range(37, 45)]   # closes the gap between Ledge Row 1 and 2 (the Switchback stays the only way
# up): the whole one-tile alley between the two houses, so no grass square is left boxed in by the walls (Jay, 2026-12-22)

# ------------------------------------------------------------------ the goods winch and the lookouts
WINCH = (47, 61, 7, 5)             # a timber platform at the cliff edge at the end of Winch Lane
LOOKOUTS = {"West Lookout": (3, 45), "Rim Lookout": (86, 50)}
