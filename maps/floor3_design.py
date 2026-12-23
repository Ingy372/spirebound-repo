"""Floor 3, Rootwell Fogwood: the new country on paper (roadmap FX1; docs/superpowers/specs/2026-12-23-floor3-design.md).

DESIGN ONLY: nothing in the map build reads this file. maps/floor3_plan.py still feeds today's rough map; its eight
grounds stand almost exactly where Floor 2's do, so the first build task (FL2) moves these rectangles, gates and
spurs into it together with the land that fits them. Ids, titles, types and levels are the plan's own; the monsters in
each ground belong to docs/superpowers/specs/2026-12-23-floor3-monsters.md.

Tiles from Floor 3's corner, 0..299 (maps/floors.py origin(3)). A shape is in its own rectangle's tiles:
  ("c", x, y, r) circle   ("e", x, y, rx, ry) oval   ("r", x, y, w, h) room round a middle
  ("p", [(x, y)...], width) path   ("a", x, y, r, width, from, to) arc, degrees   an "x" first = solid again.
Draw and check it: python tools/floor3_draw.py
"""
import math

SIZE = 300
TOWN = (108, 122, 84, 76)
ARRIVAL = (20, 252, 18, 14)
PASS = (204, 84, 40, 30)
SPIRE = (200, 12, 88, 62)

# id: rectangle, gate (the doorway tile on the map), its shape, its landmark, its far or overwhelming spot
_braid = [("p", [(x, round(24 + 14 * math.sin(x / 8.5 + f))) for x in range(8, 57, 2)], 3) for f in (0, 2.1, 4.2)]
GROUNDS = {
    "f3_lea": dict(title="Mantis Lea", kind="training", levels=(60, 66), rect=(102, 222, 56, 50), gate=(128, 222),
        shape=[("e", 28, 26, 23, 18), ("p", [(26, 0), (26, 12)], 5), ("x", "p", [(3, 18), (22, 17)], 2),
               ("x", "p", [(28, 18), (47, 22)], 2), ("x", "p", [(10, 33), (30, 30)], 2), ("x", "p", [(36, 30), (52, 33)], 2),
               ("c", 46, 42, 5), ("p", [(40, 36), (46, 42)], 3)],
        landmark=(25, 18), far=(46, 42)),
    "f3_roost": dict(title="Batroost Thicket", kind="class", levels=(62, 70), rect=(170, 222, 56, 52), gate=(198, 222),
        shape=[("p", [(28, 0), (28, 20)], 4), ("c", 28, 25, 7), ("x", "c", 28, 25, 2)] +
              [s for a, b in ((45, 17), (46, 35), (31, 45), (12, 40), (10, 20))
               for s in (("c", a, b, 5), ("p", [(28, 25), (a, b)], 3))] + [("x", "c", 28, 25, 2)],
        landmark=(28, 25), far=(31, 45)),
    "f3_run": dict(title="Fogwood Run", kind="mixed", levels=(64, 72), rect=(12, 188, 82, 42), gate=(93, 209),
        shape=[("p", [(81, 21), (72, 21), (66, 8), (42, 7), (36, 19), (50, 29), (42, 36), (16, 34), (8, 21), (16, 8), (25, 15)], 5),
               ("c", 72, 21, 5), ("c", 54, 6, 4), ("c", 36, 19, 5), ("c", 51, 29, 4), ("c", 28, 36, 4), ("c", 8, 21, 5), ("c", 25, 15, 4)],
        landmark=(36, 19), far=(25, 15)),
    "f3_tangle": dict(title="Lurkfog Tangle", kind="class", levels=(66, 75), rect=(222, 128, 64, 48), gate=(222, 152),
        shape=[("p", [(0, 24), (8, 24)], 3), ("c", 7, 24, 4), ("p", [(8, 12), (8, 36)], 3)] + _braid +
              [("p", [(56, 12), (56, 36)], 3), ("c", 57, 24, 5), ("c", 32, 24, 4)],
        landmark=(32, 24), far=(57, 24)),
    "f3_mire": dict(title="Mosswallow Mire", kind="class", levels=(68, 78), rect=(12, 112, 74, 58), gate=(85, 146),
        water=True,
        shape=[("p", [(73, 34), (64, 34)], 3)] + [("c", *q) for q in ((64, 34, 5), (54, 21, 6), (50, 46, 6), (39, 11, 5),
               (36, 31, 8), (33, 51, 4), (20, 18, 6), (17, 42, 6), (7, 29, 4))] +
              [("p", list(q), 2) for q in (((64, 34), (54, 21)), ((64, 34), (50, 46)), ((54, 21), (39, 11)), ((50, 46), (33, 51)),
               ((39, 11), (20, 18)), ((33, 51), (17, 42)), ((20, 18), (7, 29)), ((17, 42), (7, 29)), ((20, 18), (36, 31)),
               ((17, 42), (36, 31)))],
        landmark=(20, 18), far=(36, 31)),
    "f3_dell": dict(title="Glowcap Dell", kind="mixed", levels=(72, 82), rect=(236, 212, 52, 62), gate=(236, 238),
        shape=[("p", [(0, 26), (8, 28)], 4), ("a", 28, 32, 22, 5, 100, 330), ("a", 28, 32, 14, 4, 300, 560), ("a", 28, 32, 8, 3, 0, 360),
               ("p", [(47, 21), (40, 25)], 4), ("p", [(24, 53), (25, 45)], 4), ("p", [(16, 26), (21, 28)], 3), ("p", [(39, 40), (34, 36)], 3),
               ("c", 26, 57, 4)],
        landmark=(28, 32), far=(45, 18), pond=(28, 32, 5)),
    "f3_glade": dict(title="Wisplight Glade", kind="class", levels=(74, 84), rect=(112, 66, 60, 46), gate=(142, 111),
        shape=[("p", [(30, 45), (30, 23)], 4), ("p", [(8, 8), (52, 38)], 9), ("p", [(52, 8), (8, 38)], 9), ("c", 30, 23, 9)],
        landmark=(30, 23), far=(8, 8), pond=(30, 23, 3)),
    "f3_hollows": dict(title="The Husk Hollows", kind="group", levels=(80, 90), rect=(96, 12, 92, 46), gate=(112, 57),
        shape=[("p", [(16, 45), (16, 36)], 3)] + [("r", *q) for q in ((16, 36, 9, 7), (14, 14, 10, 10), (33, 9, 11, 9), (51, 19, 10, 11),
               (43, 37, 12, 9), (66, 35, 10, 10), (81, 22, 10, 12), (71, 8, 10, 8))] +
              [("p", list(q), 3) for q in (((16, 36), (14, 14)), ((14, 14), (33, 9)), ((33, 9), (51, 19)), ((51, 19), (43, 37)),
               ((43, 37), (16, 36)), ((43, 37), (66, 35)), ((66, 35), (81, 22)), ((81, 22), (71, 8)))],
        landmark=(33, 9), far=(71, 8)),
    "f3_grove": dict(title="the Hydraling's Grove", kind="large", levels=(85, 90), rect=(10, 12, 74, 78), gate=(83, 71),
        water=True,
        shape=[("p", [(73, 59), (64, 58)], 4), ("a", 36, 38, 28, 5, 20, 250), ("c", 34, 36, 11), ("p", [(36, 66), (35, 46)], 3),
               ("p", [(10, 34), (24, 36)], 3), ("c", 62, 52, 5), ("c", 36, 66, 5), ("c", 9, 38, 5), ("c", 27, 12, 5)],
        landmark=(34, 36), far=(34, 36)),
}

# the five great roots: raised ridges of root and earth, from the town's trunk to the edge of the floor
ROOTS = {
    "the Mire Root": [(136, 162), (122, 168), (108, 172), (92, 178), (50, 179), (6, 177)],
    "the North Root": [(142, 148), (134, 134), (126, 122), (106, 118), (96, 104), (90, 88), (89, 50), (91, 5)],
    "the Spire Root": [(162, 149), (174, 134), (184, 122), (192, 104), (194, 88), (194, 62), (204, 46)],
    "the Mere Root": [(165, 164), (178, 172), (191, 176), (212, 181), (240, 180), (294, 181)],
    "the South Root": [(154, 171), (156, 184), (158, 198), (164, 226), (164, 262), (166, 295)],
}
WATER = {
    "the Wellwater": [(160, 170), (172, 184), (186, 200), (198, 206)],
    "Mere Beck": [(228, 210), (231, 224), (230, 252), (233, 274), (231, 299)],
    "the Blackrill": [(48, 89), (52, 100), (50, 113)],
    "Mire Out": [(14, 146), (0, 150)],
}
LAKE = (212, 206, 17, 8)                       # Lantern Mere
JETTY = [(197, 210, 9, 2), (204, 207, 2, 8)]      # planks: the walk out from the west shore, then the head across its end
MERE_SAFE = (193, 194, 43, 23)                # protected ground: the lake, its shore, the jetty and Merelight
ROADS = {
    "Lantern Road": [(29, 259), (40, 246), (56, 236), (78, 234), (96, 231), (98, 218), (114, 209), (130, 197)],
    "Fern Lane": [(114, 209), (126, 213), (128, 222)],
    "Run Lane": [(98, 218), (93, 209)],
    "Mere Road": [(178, 197), (184, 210), (198, 218), (214, 218), (232, 219), (234, 236), (236, 238)],
    "Roost Path": [(198, 218), (198, 222)],
    "Spire Road": [(191, 152), (198, 142), (199, 122), (210, 119), (224, 118), (224, 113)],
    "Tangle Path": [(191, 152), (206, 151), (222, 152)],
    "Merebank Lane": [(206, 151), (212, 172), (212, 186), (226, 191), (240, 193)],
    "Manor Drive": [(224, 118), (250, 121), (268, 118)],
    "North Track": [(151, 122), (146, 117), (142, 111)],
    "Hollows Track": [(146, 117), (110, 113), (104, 100), (103, 72), (108, 62), (112, 57)],
    "Grove Causeway": [(103, 74), (92, 73), (83, 71)],
    "Mire Walk": [(108, 150), (96, 148), (85, 146)],
    "the Grey Path": [(96, 148), (93, 124), (90, 108), (80, 102), (58, 97)],
    "Shrine Path": [(78, 234), (92, 238), (94, 266), (98, 274), (150, 274), (156, 284)],
    "Watch Path": [(268, 118), (290, 124), (291, 144), (290, 160)],
    "Cutters' Track": [(103, 72), (108, 62), (130, 62), (158, 62)],
}
PLACES = {      # homes and gardens outside the town: rectangle
    "Lampfoot": (44, 240, 46, 32), "Merelight": (219, 195, 15, 13), "Merebank": (239, 186, 51, 22), "Shrinewalk": (98, 277, 54, 17), "Heartwood Manor": (248, 84, 40, 32),
}
FOG_POCKETS = {   # thick fog, where a Fog Lurker waits unseen (Q177): middles, in the ground's own tiles, all 3 across
    "f3_run": [(66, 8), (36, 19), (42, 36), (8, 21), (16, 8)],
    "f3_tangle": [(19, 13), (19, 33), (32, 24), (45, 13), (44, 36), (55, 24)],
}
SECRET_ROOMS = {   # what each secret's scene needs (life file, 2.4): rectangle, and the level where it is not the ground
    "Canopy Mother boughs": (182, 280, 16, 12, 6), "Stash Nest platform": (219, 229, 7, 5, 6),
    "Root Apothecary room": (186, 102, 5, 5), "Still Door room": (29, 98, 4, 4), "Waking Root, kept clear": (257, 282, 11, 11),
    "Weapon Master hut and yard": (7, 281, 12, 12), "Root Tunnel west mouth": (160, 246, 1, 1), "Root Tunnel east mouth": (168, 246, 1, 1),
}
QUEST_SPOTS = {   # places the quests in 2026-12-23-floor3-life.md need, on the floor's own tiles
    "the eleven notches": (24, 257), "the Drowned Camp": (223, 284), "Eelwife Marta": (228, 258), "Charcoaler Gunn": (106, 88),
    "cry-hollow, Mantis Lea": (134, 217), "cry-hollow, Mosswallow Mire": (92, 156), "cry-hollow, Wisplight Glade": (134, 116),
    "five dead lamp-posts": (105, 68), "Herbwife Sorcha": (92, 140),
    "otter pool, Mosswallow Mire": (89, 134), "unlit post, west": (110, 84), "unlit post, east": (174, 88), "unlit post, south": (152, 116),
}
GREY = (18, 91, 66, 19)                        # the Grey: the thickest fog on the floor, no monsters' ground
LANDMARKS = {   # name: spot (each at the end of a road or path, or found by leaving one)
    "Lanternfall (arrival)": (29, 259), "the First Lantern": (40, 246), "the Quiet Shrine": (156, 284),
    "Mere jetty": (198, 211), "Root Arch": (212, 180), "the Shut Tollhouse": (199, 128), "Cutters' Camp": (103, 86),
    "Eel Weir": (231, 262), "the Leaning Watch": (290, 160),
}
SECRETS = {     # the twelve riddles of tools/gen_floor_content.py, each a real place
    1: ("Hollow Baobab", (66, 284)), 2: ("Canopy Mother", (190, 293)), 3: ("Firefly Path", (76, 101)),
    4: ("Root Apothecary", (188, 104)), 5: ("Still Door", (30, 100)), 6: ("Lost Cutter", (156, 62)),
    7: ("Waking Root", (262, 287)), 8: ("Mushroom Ring", (262, 269)), 9: ("Root Tunnel", (164, 246)),
    10: ("False Mapper", (88, 240)), 11: ("Weapon Master", (12, 288)), 12: ("Stash Nest", (218, 235)),
}

# ------------------------------------------------------------------ Rootwell (tiles from the town's corner)
TRUNK = [(30, 27), (36, 24), (47, 24), (55, 28), (58, 36), (56, 44), (49, 49), (36, 49), (29, 45), (26, 36)]
TOWN_ROOTS = [[(28, 40), (14, 46), (0, 50)], [(34, 26), (26, 12), (18, 0)], [(54, 27), (66, 12), (76, 0)],
              [(57, 42), (70, 50), (83, 54)], [(46, 49), (48, 62), (50, 75)]]
GATES = {"Lantern Gate": (22, 75), "Mere Gate": (70, 75), "Spire Gate": (83, 30), "Cutters' Gate": (43, 0), "Mire Gate": (0, 28)}
WELL = (37, 36)
STREETS = [([(42, 20), (55, 22), (62, 30), (62, 40), (58, 49), (50, 54), (40, 54), (29, 51), (22, 42), (22, 30), (29, 21), (42, 20)], 4),
           ([(22, 75), (23, 62), (31, 52)], 4), ([(70, 75), (68, 62), (57, 51)], 4), ([(83, 30), (62, 31)], 4),
           ([(43, 0), (43, 20)], 3), ([(0, 28), (12, 27), (22, 30)], 3)]
BUILDINGS = [   # name, rectangle, what it is for
    ("The Fosterage", (4, 57, 14, 13), "kennel"), ("Lampworks", (28, 64, 9, 9), "guild"),
    ("Quartermaster's store", (36, 56, 9, 7), "shop"), ("Trading house", (39, 65, 7, 8), "shop"),
    ("Runewright's shop", (53, 58, 9, 8), "shop"), ("Outfitter and tailor", (54, 67, 10, 7), "shop"),
    ("First Climbers' House", (70, 21, 11, 7), "guild"), ("The forge", (67, 35, 15, 11), "shop"),
    ("Taskmaster Ilsa's lodge", (71, 8, 11, 10), "guild"), ("The ropewalk", (30, 4, 10, 9), "shop"),
    ("Gate lodge", (48, 3, 10, 8), "guild"), ("The Low Lantern, inn", (3, 7, 14, 14), "inn"),
    ("House 1", (73, 58, 9, 7), "house"), ("House 2", (74, 67, 8, 7), "house"), ("House 3", (48, 12, 8, 6), "house"),
    ("House 4", (3, 33, 9, 9), "house"), ("House 5", (14, 33, 6, 9), "house"),
]
BOUGHWALK = [[(42, 36), (35, 9)], [(42, 36), (10, 14)], [(42, 36), (74, 40)], [(42, 36), (57, 62)]]   # level 6
