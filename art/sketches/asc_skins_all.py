"""Ascension skins on all twelve Floor 1 weapons (Jay, 2026-12-26: "loving it"): the Hearthguard Sword's four skins,
same colours and same order, on the other eleven. Every weapon's outline is kept pixel for pixel (our own icons in
art/output/item_<name>/icon.png); nothing is stamped: each pattern is laid along the weapon's own run and across its
own width, measured pixel by pixel, so a chevron climbs a bow limb round its curve and a crack follows a staff.

  1  Crownfire    crimson and bright gold: chevrons climbing to the tip
  2  Verdigris    old bronze and sea-green: water-grain bands
  3  Cinderseam   charcoal iron and molten orange: a glowing crack
  4  Stormvein    deep indigo and blue-white: a forked bolt, and a lit butt

The sword's own four are asc_skins.py's, untouched. Fixed here from the sword's weak points: Verdigris' bands are
broader so they hold at backpack size, and the haft keeps today's light and dark in every skin so its shape stays.

  python art/sketches/asc_skins_all.py     # writes .local/review/asc_skins/{all.png, <weapon>_<skin>.png}

Nothing is installed.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

import asc_skins as S

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / ".local" / "review" / "asc_skins"
# weapon, what a player calls it, and where its working end starts along its run (0 butt .. 1 tip); None = all of it
WEAPONS = [("hearthguard_sword", "Hearthguard Sword", None), ("briarguard_sabre", "Briarguard Sabre", 0.30),
           ("hearthguard_axe", "Hearthguard Axe", "grey"), ("hearthguard_mace", "Hearthguard Mace", 0.60),
           ("trailwarden_spear", "Trailwarden Spear", 0.72), ("copsewood_bow", "Copsewood Bow", None),
           ("trailwarden_bow", "Trailwarden Bow", None), ("trailwarden_crossbow", "Trailwarden Crossbow", None),
           ("reedroot_rod", "Reedroot Rod", 0.60), ("thornward_rod", "Thornward Rod", 0.62),
           ("wand_of_ember_script", "Wand of Ember Script", 0.62), ("wand_of_hearth_sparks", "Wand of Hearth Sparks", 0.60)]
ORDER = ["Crownfire", "Verdigris", "Cinderseam", "Stormvein"]
COLS = {n: c for n, _, _, c in S.SKINS}


def tri(u):
    return 2 * abs(2 * (u % 1.0) - 1) - 1


def measure(src, head):
    """for every inside pixel: part (head / haft), light 0..1 in its part, how far along the weapon it is (px and
    0..1), how far across from the middle of the piece it sits in, and that piece's half width"""
    px = {(x, y): src.getpixel((x, y)) for y in range(32) for x in range(32) if src.getpixel((x, y))[3]}
    line = {q for q, p in px.items() if S.lum(p) < 50}
    ins = [q for q in px if q not in line]
    n = len(ins)
    mx, my = sum(q[0] for q in ins) / n, sum(q[1] for q in ins) / n
    sxx = sum((q[0] - mx) ** 2 for q in ins); syy = sum((q[1] - my) ** 2 for q in ins)
    sxy = sum((q[0] - mx) * (q[1] - my) for q in ins)
    th = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ax = (math.cos(th), math.sin(th))
    if ax[0] - ax[1] < 0:                                   # the tip is to the upper right in every icon
        ax = (-ax[0], -ax[1])
    al = {q: (q[0] - mx) * ax[0] + (q[1] - my) * ax[1] for q in ins}
    cr = {q: -(q[0] - mx) * ax[1] + (q[1] - my) * ax[0] for q in ins}
    lo, hi = min(al.values()), max(al.values())
    info = {}
    for q in ins:
        near = [r for r in ins if abs(al[r] - al[q]) < 0.8 and abs(r[0] - q[0]) + abs(r[1] - q[1]) < 7 and abs(cr[r] - cr[q]) < 4.5]
        mid = sum(cr[r] for r in near) / len(near)
        w = max(abs(cr[r] - mid) for r in near) + 0.5
        p = px[q]
        an = (al[q] - lo) / max(1.0, hi - lo)
        if head is None:
            part = "head"
        elif head == "grey":
            part = "head" if max(p[:3]) - min(p[:3]) < 40 and S.lum(p) > 80 else "haft"
        else:
            part = "head" if an >= head else "haft"
        info[q] = dict(part=part, a=al[q] - lo, an=an, c=cr[q] - mid, w=w, l=S.lum(p))
    for part in ("head", "haft"):
        v = sorted(i["l"] for i in info.values() if i["part"] == part)
        if not v:
            continue
        l0, l1 = v[len(v) // 20], v[-1 - len(v) // 20]
        for i in info.values():
            if i["part"] == part:
                i["t"] = min(1.0, max(0.0, (i["l"] - l0) / max(1.0, l1 - l0)))
    return line, info


def tone(t, lo=0, hi=4):
    return round(lo + t * (hi - lo))


def crownfire(i):
    a, c, t = i["a"], abs(i["c"]), i["t"]
    if i["part"] == "head":
        return ("B", tone(t, 2, 4)) if (a - c) % 4.2 < 1.7 else ("A", tone(t, 1, 4))
    return ("A", tone(t, 1, 3)) if int(a / 1.6) % 3 == 0 else ("B", tone(t, 0, 4))      # gold haft, crimson bands


def verdigris(i):
    a, c, t = i["a"], i["c"], i["t"]
    if i["part"] == "head":
        return ("B" if math.sin(a * 0.78 + 1.3 * math.sin(c * 0.9 + a * 0.2)) > 0.1 else "A"), tone(t, 1, 4)
    return ("B" if t < 0.32 else "A"), tone(t, 0, 4)                                    # bronze, green in the hollows


def cinderseam(i):
    a, c, t, w = i["a"], i["c"], i["t"], i["w"]
    if i["part"] == "head":
        z = 0.45 * min(w, 3.0) * tri(a / 5.0)
        d = abs(c - z)
        if (a % 5.0) > 3.4:                                                            # a twig off the crack
            d = min(d, abs(abs(c) - ((a % 5.0) - 3.4) * 1.5 - abs(z)) + 0.15)
        if d < 0.55:
            return "B", 4
        if d < 1.0:
            return "B", 1
        return "A", tone(t, 0, 4)
    return ("B", 2) if int(a / 1.5) % 3 == 0 and abs(c) < 0.9 else ("A", tone(t, 0, 4))  # black iron, coal seams


def stormvein(i):
    a, c, t, w = i["a"], i["c"], i["t"], i["w"]
    if i["an"] < 0.09:
        return "B", tone(t, 2, 4)                                                      # the butt lit like a storm lamp
    if i["part"] == "head":
        z = 0.6 * min(w, 3.2) * tri(a / 4.6)
        d = abs(c - z)
        u = a % 4.6
        if 1.0 < u < 2.6:                                                              # forks leaving each bend
            d = min(d, abs(c + z * 0.4 - (u - 1.0) * 1.2 * (1 if z < 0 else -1)) + 0.25)
        if d < 0.6:
            return "B", 4
        if d < 1.25:
            return "B", 2
        return "A", tone(t, 0, 3)
    return ("B", 3) if int(a / 1.5) % 3 == 0 and abs(c) < 0.9 else ("A", tone(t, 0, 4))


FN = dict(Crownfire=crownfire, Verdigris=verdigris, Cinderseam=cinderseam, Stormvein=stormvein)


def skins(name, head):
    src = Image.open(ROOT / "art" / "output" / f"item_{name}" / "icon.png").convert("RGBA")
    if name == "hearthguard_sword":
        fns = {n: (fn, cols) for n, _, fn, cols in S.SKINS}
        return [src] + [S.skin(src, *fns[n]) for n in ORDER]
    line, info = measure(src, head)
    out = [src]
    for n in ORDER:
        cols = COLS[n]
        im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        for q in line:
            im.putpixel(q, cols["line"] + (255,))
        for q, i in info.items():
            which, tn = FN[n](i)
            im.putpixel(q, cols[which][max(0, min(4, tn))] + (255,))
        assert [p[3] > 0 for p in im.getdata()] == [p[3] > 0 for p in src.getdata()], "outline changed"
        out.append(im)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    assert [n for n, _, _, _ in S.SKINS] == ORDER
    rh, cw, Z = 112, 230, 3
    sheet = Image.new("RGBA", (190 + cw * 5, 60 + rh * len(WEAPONS)), S.GREY)
    d = ImageDraw.Draw(sheet)
    d.text((12, 8), "The twelve Floor 1 weapons: today, then ascension 1 to 4. In each cell: backpack size on a slot, then enlarged.", fill=(255, 255, 255))
    for c, t in enumerate(["Today"] + ["%d %s" % (k + 1, n) for k, n in enumerate(ORDER)]):
        d.text((190 + c * cw + 10, 34), t, fill=(255, 255, 255))
    for r, (name, title, head) in enumerate(WEAPONS):
        y = 56 + r * rh
        d.text((12, y + 44), title, fill=(255, 255, 255))
        for c, im in enumerate(skins(name, head)):
            x = 190 + c * cw
            if c:
                im.save(OUT / f"{name}_{ORDER[c - 1].lower()}.png")
            d.rectangle((x + 8, y + 30, x + 8 + 35, y + 30 + 35), fill=S.SLOT, outline=(30, 30, 30))
            sheet.alpha_composite(im, (x + 10, y + 32))
            d.rectangle((x + 54, y + 30, x + 54 + 35, y + 30 + 35), fill=(200, 200, 200), outline=(30, 30, 30))
            sheet.alpha_composite(im, (x + 56, y + 32))
            sheet.alpha_composite(im.resize((32 * Z, 32 * Z), Image.NEAREST), (x + 104, y + 4))
    sheet.save(OUT / "all.png")
    print("wrote", OUT / "all.png", sheet.size)


if __name__ == "__main__":
    main()
