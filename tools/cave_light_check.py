"""The cave light check (MW8, 2026-12-23: the Floor 1 cave walk found caves with no light at all that were never meant to
be dark, and a tester died in one). Every place below ground, and every cave inside a hill, must have a light within
lighting.CAVE_REACH tiles of its floor, all but lighting.CAVE_SLACK of it. Left out: the grounds in lighting.DARK (their
signs say "bring a light") and lighting.DARK_PLACES.

    python tools/cave_light_check.py            Floors 1 and 2 as tools/mapgen.py builds them, every cave listed
    python tools/cave_light_check.py --plant    self-test: the Roost's cave with its lights taken out, caught
The map build (tools/mapgen.py) runs it and fails on a finding on the floors in ENFORCED.
"""
import os
import sys

sys.path[:0] = [os.path.dirname(__file__), os.path.join(os.path.dirname(__file__), "..", "maps")]

ENFORCED = (1, 2)                        # Floor 1 too since its caves are lit by lighting.light_caves (2026-12-23)


def places(m, floor):
    """[dict(floor, at, z, size, dark)] for every cave meant to be lit; dark = its tiles far from any light."""
    import lighting
    return [dict(floor=floor, at=min(cells), z=z, size=len(cells), dark=len(lighting.unlit(m, cells, z)))
            for cells, z in lighting.caves(m, floor)]


def check(m, floors=ENFORCED):
    import lighting
    return [f for fl in floors for f in places(m, fl) if f["dark"] > lighting.CAVE_SLACK * f["size"]]


def describe(f):
    return (f"Floor {f['floor']}: the cave at {f['at'][0]},{f['at'][1]},{f['z']} ({f['size']} tiles) has "
            f"{100 * f['dark'] // f['size']}% of its floor far from any light")


def summary(m):
    out = []
    for fl in ENFORCED:
        ps = places(m, fl)
        worst = max((100 * p["dark"] // p["size"] for p in ps), default=0)
        out.append(f"Floor {fl}: {len(ps)} lit caves, the darkest has {worst}% of its floor far from a light")
    return "; ".join(out)


def main(argv):
    import finished_check as FC
    import lighting
    m = FC.build_world()
    if "--plant" in argv:
        x, y, z = m.points["f2_apex_cave_exit"]
        for p in list(m.items):
            if p[2] == z and abs(p[0] - x) < 40 and abs(p[1] - y) < 40:
                m.items[p] = [(i, a) for i, a in m.items[p] if i not in lighting.LIGHT]
        found = [f for f in check(m) if f["z"] == z]
        if not found:
            sys.exit("FAIL: the Roost's cave without its lights was not caught")
        print("plant test: caught:", describe(found[0]))
        return
    for fl in (1, 2):
        for f in places(m, fl):
            print("  " + describe(f))
    found = check(m)
    print("cave light check: " + summary(m))
    if found:
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
