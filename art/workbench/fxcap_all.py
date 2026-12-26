#!/usr/bin/env python3
"""The film list for every spell a class can own, read from the game's own spell table (folded spells left out).

  python art/workbench/fxcap_all.py M [--out .local/scratch/shots_M.json] [--tag all] [--only "Name,Name"] [--monster "Field Rat"]
  FXCAP_SHOTS=.local/scratch/shots_M.json python art/workbench/fxcap.py class M      # films it (one game window)
  python art/workbench/fxcap_all.py gifs M [--tag all] --to .local/review/spells_ingame/Mystic   # named by level for the page
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import gen_spellbook as G  # noqa: E402

GIFS = ROOT / ".local" / "review" / "fx_hand" / "ingame"
VOC = {"A": 1, "M": 2, "R": 3, "V": 4}
AIMED = {"attack_target", "root", "mark", "pull_target", "gravity", "attack_area", "zone", "breach", "slow_area", "taunt"}
LONG = {"zone": 4.5, "heal_zone": 4.5, "form": 4.5, "banner": 5, "trail_dash": 4, "snare_ring": 4, "attack_area": 4.2, "hot_target": 4}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def rows(cls):
    v = VOC[cls]
    return sorted((r["levels"][v], r["name"], r) for r in G.spell_rows() if v in r["voc"] and not r["retired"])


def shots(cls, tag, only=(), monster=None):
    out = []
    for n, (lv, name, r) in enumerate(rows(cls)):
        if only and name not in only:
            continue
        aim = r["kind"] in AIMED
        cast = {"words": r["words"] + (" up" if r["kind"] == "levitate" else "")}
        if aim:
            cast.update(target="monster", face="target")
        secs = LONG.get(r["kind"], 3.4)
        shot = {"name": f"{tag}_{cls}_{lv:03d}_{slug(name)}", "order": 1000 + n, "class": cls, "title": f"{name} (level {lv})", "says": name,
                "setup": ["/pilot heal"], "cast": [cast], "seconds": secs, "length": int(secs * 1000) - 500, "tiles": [9, 7]}
        if not aim:
            shot["monsters"] = 0
        if monster:
            shot["monster"] = monster
        out.append(shot)
    return out


def opt(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


if __name__ == "__main__":
    tag = opt("--tag", "all")
    only = [x.strip() for x in opt("--only", "").split(",") if x.strip()]
    if sys.argv[1] == "gifs":
        cls, to = sys.argv[2], ROOT / opt("--to")
        to.mkdir(parents=True, exist_ok=True)
        missing = []
        for lv, name, _ in rows(cls):
            if only and name not in only:
                continue
            src = GIFS / f"{tag}_{cls}_{lv:03d}_{slug(name)}.gif"
            if src.exists():
                shutil.copy2(src, to / f"Level {lv:03d} - {name}.gif")
            else:
                missing.append(name)
        print(f"{len(list(to.glob('*.gif')))} films in {to}; not filmed: {', '.join(missing) or 'none'}")
    else:
        cls = sys.argv[1]
        scene = json.loads((Path(__file__).with_name("fxcap_shots.json")).read_text(encoding="utf-8"))["scene"]
        s = shots(cls, tag, only, opt("--monster"))
        p = ROOT / opt("--out", f".local/scratch/shots_{cls}.json")
        p.write_text(json.dumps({"scene": scene, "shots": s}, indent=1), encoding="utf-8")
        print(f"{len(s)} spells for {cls} in {p}")
