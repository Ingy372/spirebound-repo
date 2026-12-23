#!/usr/bin/env python3
"""Standing east frames that wait for Jay's word, kept as studio projects with every part locked.

  python art/sketches/prep_projects.py            # the four HL9 frames -> art/studio/hl9_<name>/; then locks all nine
  python art/sketches/prep_projects.py --verify   # every locked pixel still as it was locked, frame == the picture sent

The east frame of each project is, pixel for pixel, the picture the lead put on Jay's page
(.local/review/hl9/finish/<name>_E.png, .local/review/pl4/finish/<name>_E.png). Each part is its own layer and is
locked whole; the views S, N and W are added empty, so the other three directions can be drawn beside the locked east
once Jay has answered. Nothing is drawn here. A project that holds locks is never rebuilt (pl4_finish.py refuses too).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "art" / "workbench"))
sys.path.insert(0, str(ROOT / "art" / "sketches"))
import studio  # noqa: E402

HL9 = ["crowned_aurochs", "fell_wether", "mesa_wyrmling", "sunscale"]
PL4 = ["vault_warden", "keep_warden", "drowned_warden", "deep_sentinel", "ember_sprite"]
SENT = {**{f"hl9_{k}": ROOT / ".local/review/hl9/finish" / f"{k}_E.png" for k in HL9},
        **{f"pl4_{k}": ROOT / ".local/review/pl4/finish" / f"{k}_E.png" for k in PL4}}
# the four Floor 1 figures redrawn as true east views, each approved by Jay on 2026-12-23 (the Keep Warden last, with
# his mace upright): frozen the same way with  python art/sketches/prep_projects.py --lock-east
EAST = ["vault_warden_east", "keep_warden_east", "drowned_warden_east", "ember_sprite_east"]
SENT.update({f"pl4_{k}": ROOT / ".local/review/pl4/finish" / f"{k}_E.png" for k in EAST})
VIEWS = ("E", "S", "N", "W")


def family(part):
    """hind_far -> far_legs, horn0 -> horn, spike3 -> spike; everything else is its own layer."""
    if part in ("hind_far", "fore_far"):
        return "far_legs"
    if part in ("hind_near", "fore_near"):
        return "near_legs"
    return re.sub(r"[_]?\d+$", "", part)


def make_hl9(key):
    import hl9_finish as F
    from pl4_finish import tidy
    name = f"hl9_{key}"
    d = studio.STUDIO / name
    if (d / "project.json").exists():
        print(f"{name}: exists, left as it is")
        return
    fn = {k: f for k, _t, f, _l, _o in F.PICKS}[key]
    p = fn()
    img = np.array(p.render("E"))
    img, _ = tidy(img, keep_spurs=key in F.KEEP_SPURS)
    owner = p.owner.copy()
    ys, xs = np.nonzero(img[..., 3])
    dx = (1 - xs.min() if xs.min() < 1 else 0) or (62 - xs.max() if xs.max() > 62 else 0)
    dy = (1 - ys.min() if ys.min() < 1 else 0) or (62 - ys.max() if ys.max() > 62 else 0)
    img, owner = np.roll(img, (dy, dx), (0, 1)), np.roll(owner, (dy, dx), (0, 1))
    sent = np.array(Image.open(SENT[name]).convert("RGBA"))
    if not (img == sent).all():
        raise SystemExit(f"{name}: the frame built now is not the picture that was sent ({int((img != sent).any(-1).sum())} px differ); not made")
    pr = studio.new_project(name, 64, ("E",), False)
    fams, used = [], np.zeros((64, 64), bool)
    for part, pid in sorted(p.names.items(), key=lambda kv: kv[1]):
        f = family(part)
        if f not in [x[0] for x in fams]:
            fams.append((f, np.zeros((64, 64), bool)))
        dict(fams)[f][...] |= (owner == pid) & (img[..., 3] > 0)
    for z, (f, m) in enumerate(fams):
        if not m.any():
            continue
        lay = np.zeros_like(img)
        lay[m] = img[m]
        used |= m
        pr.data["layers"].append({"name": f, "tag": f, "pivot": None, "z": z, "locked": False})
        pr.save_image("E", f, lay)
    rest = (img[..., 3] > 0) & ~used
    lay = np.zeros_like(img)
    lay[rest] = img[rest]
    pr.data["layers"].append({"name": "outline", "tag": "outline", "pivot": None, "z": len(fams), "locked": False})
    pr.save_image("E", "outline", lay)
    pr.save()
    print(f"{name}: made, {len(pr.data['layers'])} layers")


def lock_all(name):
    pr = studio.Project(name)
    sent = np.array(Image.open(SENT[name]).convert("RGBA"))
    if not (studio.compose(pr, "E", 0) == sent).all():
        raise SystemExit(f"{name}: the project's east frame is not the picture that was sent; nothing locked")
    for v in VIEWS:                                         # the other three directions wait, empty
        if v not in pr.data["views"]:
            pr.data["views"].append(v)
            pr.data["frames"][v] = [{"name": "stand", "ms": 0, "pose": {}}]
    pr.data.setdefault("locks", {})
    n = 0
    for lay in pr.data["layers"]:
        img = pr.image("E", lay["name"])
        m = img[..., 3] > 0
        q = pr._path("locks", "E", lay["name"])
        q.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray((m * 255).astype(np.uint8)).save(q)
        pr.data["locks"][f"E/{lay['name']}"] = studio.lock_proof(pr, "E", lay["name"])[1]
        n += int(m.sum())
    pr.data["note"] = ("standing east frame as sent to Jay 2026-12-23, every part locked; S, N and W are empty and wait "
                       "for his answer")
    pr.save()
    print(f"{name}: {len(pr.data['layers'])} layers, {n} px locked, views {pr.data['views']}")


def verify():
    bad = 0
    for name, f in SENT.items():
        pr = studio.Project(name)
        same = (studio.compose(pr, "E", 0) == np.array(Image.open(f).convert("RGBA"))).all()
        ch = [k for k in pr.data["locks"] if studio.lock_proof(pr, *k.split("/"))[1] != pr.data["locks"][k]]
        tot = sum(studio.lock_proof(pr, "E", la["name"])[0] for la in pr.data["layers"])
        drawn = int((studio.compose(pr, "E", 0)[..., 3] > 0).sum())
        ok = same and not ch and tot == drawn
        bad += not ok
        print(f"{name}: {'ok' if ok else 'FAULT'}; frame is the picture sent: {bool(same)}; {tot} of {drawn} px locked; changed locks: {ch or 'none'}")
    return bad


if __name__ == "__main__":
    if "--verify" in sys.argv:
        sys.exit(1 if verify() else 0)
    if "--lock-east" in sys.argv:
        for k in EAST:
            if not studio.Project(f"pl4_{k}").data.get("locks"):
                lock_all(f"pl4_{k}")
        sys.exit(1 if verify() else 0)
    for k in HL9:
        make_hl9(k)
    for n in SENT:
        if not n.endswith("_east"):
            lock_all(n)
    sys.exit(1 if verify() else 0)
