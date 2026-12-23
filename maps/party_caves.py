"""Floor 1's eight party caves, each with a plan of its own (lead's task, 2026-12-23).

They were all one plan: eight chambers in a ring round a solid core (the finished-place checker scored them up to 53%
alike). Each now has a shape that suits what lives there and how a party of its type fights it:

  The Molework (moles)            a warren: one narrow burrow winding down from the north-west corner to the
                                  south-east, chambers dug off both sides of it, every one a dead end; the tank holds
                                  the burrow mouth.
  The Alpha's Den (wolves)        a hunting run: the pack lies along a north gorge and a south spur; at the far end a
                                  quiet antechamber and a one-tile choke open on the den where both Grey Alphas lie.
  The Rootcellar (thornsnaps)     a root tangle: narrow tunnels braided round and round, many small loops, so a party
                                  can be caught from two sides.
  The Shard Grotto (shardlings)   a crystal hall: one great cavern with two packs in it, and grottos at the ends of
                                  narrow fissures all round it.
  The Smugglers' Cellar (bandits) a built cellar: a corridor with store rooms off it, each entered through a one-tile
                                  door; the tank holds the door while the casters stand in the corridor.
  The Lower Works (ruin guards)   old mine galleries: three long straight galleries joined by crosscuts, long sight
                                  lines for the archers and for ranged pulls.
  The Ridge Tunnels (bandits)     a flooded hall: a cold lake in the middle, walkways round it, chambers on the rim.
  The Bastion Cellars (ruins)     a collapsed cellar: the north gallery has fallen in at its east end (a dead end now),
                                  so the inner vault and the east wing are reached through a one-tile crawl from the
                                  stairs, or the long way round by the west and south cellars.

Function first and the numbers unchanged: the same groups in the same order (FLOOR1_HUNTING_PLAN Part 10, read from
the old plan so they cannot drift), the same crowd spots, the stairs and the level's box where the surface expects
them. Spot spacing keeps the party pull limit (tools/hunt_check.py): no tile is within notice range of three spots.
The eight score at most 32% alike, and at most 34% against Floor 2's four (finished_check._likeness).
Coordinates are the ground's own (after maps/floor1_plan.py widened the grounds). caves.dig_party digs them.
"""

# spots: (name, x, y, r) in the old plan's group order; rests: (name, x, y, r); crowd: (x, y) in the old crowd order;
# paths: (a, b, width) dug at exactly that width.
PLANS = {
    "BURROW": dict(
        style=dict(chambers="round", wiggle=True, pockets=9, great=False),
        spots=[("a", 19, 12, 3), ("b", 36, 15, 4), ("cc", 22, 38, 4), ("d", 52, 20, 3),
               ("e", 40, 46, 4), ("f", 68, 25, 4), ("g", 58, 47, 3), ("h", 73, 46, 3)],
        rests=[("pe", 47, 32, 3), ("j1", 22, 20, 1), ("j2", 32, 26, 1), ("j3", 40, 30, 1), ("j5", 56, 36, 1),
               ("j6", 65, 40, 1), ("j7", 72, 42, 1)],
        paths=[("a", "j1", 2), ("j1", "j2", 2), ("j2", "j3", 2), ("j3", "pe", 2), ("pe", "j5", 2), ("j5", "j6", 2),
               ("j6", "j7", 2), ("j7", "h", 2), ("j2", "b", 2), ("j2", "cc", 2), ("pe", "d", 2), ("j3", "e", 2),
               ("j6", "f", 2), ("j5", "g", 2)]),
    "WOLVES": dict(
        style=dict(chambers="round", wiggle=True, pockets=4, great=False,
                   halls=[(13, 31, 9, 5)]),                                  # the den: both alphas in one hall
        spots=[("a", 55, 4, 4), ("g1", 8, 29, 4), ("b", 38, -1, 4), ("c", 24, 2, 4),
               ("d", 56, 36, 4), ("g2", 19, 33, 4), ("e", 38, 40, 4), ("f", 6, 6, 3)],
        rests=[("pe", 46, 20, 4), ("ante", 12, 18, 3)],
        crowd=[(48, 1), (31, 0), (13, 4), (46, 41)],
        paths=[("pe", "a", 3), ("a", "b", 3), ("b", "c", 2), ("c", "f", 2), ("f", "ante", 2), ("ante", "g1", 1),
               ("g1", "g2", 4), ("pe", "d", 3), ("d", "e", 3)]),
    "THORNS": dict(
        style=dict(chambers="round", wiggle=True, pockets=3, great=False),
        spots=[("r1", 8, -4, 3), ("r2", 30, -6, 3), ("r3", 54, -5, 3), ("r4", 74, 4, 3),
               ("r5", 10, 22, 4), ("r6", 34, 30, 3), ("r7", 44, 10, 4), ("r8", 73, 32, 3)],
        rests=[("pe", 64, 26, 4), ("k1", 20, 8, 2), ("k2", 41, -4, 1), ("k3", 61, 10, 2), ("k4", 24, 20, 1),
               ("k5", 52, 23, 2), ("k6", 21, 33, 1)],
        crowd=[(17, -5), (47, -7), (27, 31), (4, 10), (50, 31), (15, 16)],
        paths=[("r1", "k1", 2), ("r2", "k1", 2), ("r2", "k2", 2), ("r3", "k2", 2), ("k2", "r7", 2), ("r7", "k3", 2),
               ("r3", "k3", 1), ("k3", "r4", 2), ("k3", "k5", 2), ("r7", "k5", 1), ("k5", "pe", 3), ("pe", "r8", 2),
               ("r4", "r8", 1), ("k5", "r6", 2), ("r6", "k4", 2), ("k4", "r5", 2), ("k4", "k1", 2), ("r5", "k6", 2),
               ("k6", "r6", 1), ("k1", "r7", 1)]),
    "SHARDS": dict(
        style=dict(chambers="round", wiggle=True, pockets=5, great=False,
                   halls=[(28, 34, 13, 7)]),                                 # the crystal hall
        spots=[("g1", 5, 12, 3), ("g2", 26, 11, 3), ("g3", 46, 13, 3), ("g4", 47, 31, 3),
               ("g5", 46, 54, 3), ("g7", 4, 31, 3), ("h1", 20, 33, 4), ("h2", 35, 36, 4)],
        rests=[("pe", 11, 45, 3), ("hc", 28, 34, 3)],
        crowd=[(15, 12), (37, 12), (39, 51)],
        paths=[("hc", "h1", 4), ("hc", "h2", 4), ("h1", "g7", 1), ("g7", "g1", 2), ("hc", "g2", 1), ("h2", "g3", 2),
               ("h2", "g4", 1), ("h2", "g5", 2), ("h1", "pe", 3)]),
    "BANDITS": dict(
        style=dict(chambers="rooms", wiggle=False, pockets=0, great=False),
        spots=[("r1", 12, 10, 4), ("n", 31, 7, 3), ("e1", 49, 19, 4), ("e2", 49, 37, 4),
               ("e3", 53, 6, 3), ("r3", 13, 45, 3), ("r2", 12, 27, 4)],         # e3: the strong room behind e1
        rests=[("pe", 30, 39, 3), ("c1", 30, 27, 1), ("c3", 30, 19, 1), ("c2", 30, 12, 1),
               ("dr1", 22, 10, 0), ("dr2", 22, 27, 0), ("dr3", 22, 45, 0), ("de1", 40, 19, 0), ("de2", 40, 37, 0)],
        crowd=[(24, 12), (37, 12), (36, 41)],
        paths=[("pe", "c1", 3), ("c1", "c3", 3), ("c3", "c2", 3), ("c2", "n", 1),
               ("c2", "dr1", 2), ("dr1", "r1", 1), ("c3", "de1", 2), ("de1", "e1", 1), ("e1", "e3", 1),
               ("c1", "dr2", 2), ("dr2", "r2", 1), ("pe", "de2", 2), ("de2", "e2", 1),
               ("pe", "dr3", 2), ("dr3", "r3", 1)]),
    "QUARRY": dict(
        style=dict(chambers="rooms", wiggle=False, pockets=0, great=False),
        spots=[("a", 8, 8, 3), ("b", 30, 7, 3), ("c", 52, 8, 3), ("d", 32, 22, 3),
               ("e", 54, 22, 3), ("f", 32, 44, 3), ("g", 52, 43, 3)],
        rests=[("pe", 12, 37, 3), ("w2", 9, 22, 2), ("h", 16, 45, 2)],
        crowd=[(19, 7), (43, 8), (43, 44)],
        paths=[("a", "b", 3), ("b", "c", 3), ("a", "w2", 2), ("w2", "d", 3), ("d", "e", 3), ("c", "e", 2),
               ("w2", "pe", 2), ("pe", "h", 2), ("h", "f", 3), ("f", "g", 3), ("d", "f", 2), ("e", "g", 2)]),
    "SMUGGLERS": dict(
        style=dict(chambers="round", wiggle=True, pockets=4, great=False,
                   halls=[(35, 22, 18, 9)], pools=[(35, 21, 8, 3)]),       # the flooded hall
        spots=[("a", 10, 9, 4), ("b", 35, 7, 3), ("c", 61, 9, 4), ("d", 61, 39, 4),
               ("e", 10, 39, 4), ("f", 20, 22, 3), ("g", 50, 22, 3)],
        rests=[("pe", 35, 35, 3), ("ht", 35, 13, 2)],
        crowd=[(22, 7), (48, 9), (24, 40)],
        paths=[("f", "a", 2), ("a", "b", 2), ("b", "ht", 2), ("f", "e", 2), ("g", "c", 2), ("g", "d", 2),
               ("d", "pe", 2), ("pe", "ht", 3)]),
    "BASTION": dict(
        style=dict(chambers="round", wiggle=True, pockets=4, great=False),
        spots=[("n1", 30, -6, 4), ("n2", 52, -4, 4), ("e1", 64, 14, 4), ("s1", 56, 34, 4),
               ("s2", 30, 26, 4), ("w1", 6, 14, 3), ("w0", 6, -5, 3), ("c", 40, 16, 4)],
        rests=[("pe", 15, 2, 4), ("st", 12, 5, 1)],
        crowd=[(41, -7), (60, 30), (14, 33)],
        paths=[("st", "pe", 2), ("pe", "w0", 2), ("pe", "n1", 3), ("n1", "n2", 3), ("c", "e1", 3), ("e1", "s1", 3), ("s1", "s2", 2),
               ("pe", "w1", 3), ("w1", "s2", 2), ("pe", "c", 1)]),
}


def apply(designs):
    """Replace each party level's clearings and paths with its plan (the groups and crowd spots taken over in order)."""
    for key, plan in PLANS.items():
        d = designs[key]
        z = next(z for z, lv in d["levels"].items() if lv.get("party"))
        lv = d["levels"][z]
        groups = [c for c in lv["clearings"] if isinstance(c[6], list)]
        crowds = [c for c in lv["clearings"] if c[6] == "crowd"]
        assert len(groups) == len(plan["spots"]), (key, len(groups), len(plan["spots"]))
        assert len(crowds) == len(plan.get("crowd", [])), (key, len(crowds))
        cl = [(n, x, y, r, "party", None, "rest") for n, x, y, r in plan["rests"]]
        cl += [(n, x, y, r, "party", None, g[6]) for (n, x, y, r), g in zip(plan["spots"], groups)]
        cl += [(c[0], x, y, 1, "party", c[5], "crowd") for (x, y), c in zip(plan.get("crowd", []), crowds)]
        names = {c[0] for c in cl}
        for a, b, _w in plan["paths"]:
            assert a in names and b in names, (key, a, b)
        d["levels"][z] = dict(lv, clearings=cl, paths=list(plan["paths"]), style=plan["style"])
