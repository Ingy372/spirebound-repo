"""Install PL5's NPC looks (the NPCs of Floors 1 and 2, the hired companions and the house staff) in one go, once Jay
has approved them.

  python art/npckit/install.py table                       the NPC-to-look table (art/npckit/LOOKS.md)
  python art/npckit/install.py dryrun                      everything, in a snapshot of the last commit, into a
                                                           throw-away copy of the client, with the client check
  python art/npckit/install.py install --approved "<Jay's words>"   the real thing, in this folder

What "install" does, in order:
  1. copies each pick's frames (.local/review/pl5/frames/<tag>) to art/output/npc_<name>/frames with a meta.json;
  2. lists those names in art/APPROVED.txt under a line quoting Jay;
  3. gives each a new look number of its own (NPCs 2029 up, below 2100; the companions, on the humanoid body, after the
     highest 22xx in use) and adds them to NEW_LOOKS in tools/make_creature_sheets.py;
  4. points every NPC at its look: the generator tables (gen_npcs, gen_townsfolk, highrest_people, gen_quest_npcs,
     rerun afterwards), the hand-written NPC files, the taskmasters of Floors 1 and 2, the house staff's man's and
     woman's looks (lib/spirebound/staff.lua) and the three companions (monster/floor1/hired_*.lua);
  5. packs the sprite sheets (tools/make_creature_sheets.py) and checks every NPC file names its new look.
It never commits, restarts the server or installs into the client: windows/Restart-Server.ps1 installs the pack in
the client, and the server's build adds the new looks to its appearances file. Commit, then restart.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
ROOT = KIT.parents[1]
LOCAL = Path(os.environ.get("SPIRE_LOCAL") or ROOT / ".local")     # a snapshot reads the frames from the real .local
FRAMES = LOCAL / "review" / "pl5" / "frames"
NPC = ROOT / "server" / "data-spirebound" / "npc"
GENERATORS = ["tools/gen_npcs.py", "tools/gen_townsfolk.py", "tools/highrest_people.py", "tools/gen_quest_npcs.py"]

# (pick, sprite name, who, where): where is an NPC file stem (its generator is found by itself), or
# ("task", floor), ("staff", kind, "look" | "alt"), ("monster", path)
PICKS = [
    # batch one (Hearthgate)
    ("ketta_C", "npc_ketta", "Warden Ketta", "warden_ketta"),
    ("hesta_A", "npc_hesta", "Armorer Hesta", "hearthgate_armorer"),
    ("tamsin_B", "npc_tamsin", "Fletcher Tamsin", "hearthgate_fletcher"),
    ("roan_A", "npc_roan", "Innkeeper Roan", "hearthgate_innkeeper"),
    ("osric_C", "npc_osric", "Trader Osric", "hearthgate_junk_trader"),
    ("rhen_B", "npc_rhen", "Taskmaster Rhen", ("task", 1)),
    ("halsey_B", "npc_halsey", "Crier Halsey", "town_crier"),
    ("gimble_A", "npc_gimble", "Porter Gimble", "town_porter"),
    ("nell_A", "npc_nell", "Broker Nell", "hearthgate_broker"),
    ("maren_B", "npc_maren", "Archivist Maren", "archivist_maren"),
    # batch two (Hearthgate)
    ("old_teodric_A", "npc_teodric", "Old Teodric", "town_elder"),
    ("lysa_A", "npc_lysa", "Lysa the Florist", "town_florist"),
    ("corwin_A", "npc_corwin_minstrel", "Corwin the Minstrel", "town_minstrel"),
    ("wenna_A", "npc_wenna", "Baker Wenna", "town_baker"),
    ("ansel_C", "npc_ansel", "Banker Ansel", "hearthgate_banker_branch"),
    ("quill_A", "npc_quill", "Tailor Quill", "hearthgate_tailor"),
    ("ferro_B", "npc_ferro", "Coachman Ferro", "hearthgate_coachman"),
    ("hobb_A", "npc_hobb", "Postmaster Hobb", "hearthgate_postmaster"),
    ("odo_A", "npc_odo", "Lamplighter Odo", "town_lamplighter"),
    ("orla_A", "npc_orla", "Housewright Orla", "hearthgate_housewright"),
    # batch three (Highrest and the hired companions)
    ("brisa_A", "npc_brisa", "Armourer Brisa", "highrest_armourer"),
    ("hollis_A", "npc_hollis", "Banker Hollis", "highrest_banker"),
    ("odila_B", "npc_odila", "Elder Odila", "highrest_elder"),
    ("cadoc_A", "npc_cadoc", "Herdsman Cadoc", "highrest_herdsman"),
    ("morwen_A", "npc_morwen", "Innkeeper Morwen", "highrest_innkeeper"),
    ("gethin_C", "npc_gethin", "Trader Gethin", "highrest_merchant"),
    ("rhosyn_A", "npc_rhosyn", "Outfitter Rhosyn", "highrest_outfitter"),
    ("anwen_A", "npc_anwen", "Keeper Anwen", "highrest_priest"),
    ("tavish_A", "npc_tavish", "Quartermaster Tavish", "highrest_quartermaster"),
    ("iwan_A", "npc_iwan", "Ropemaker Iwan", "highrest_ropemaker"),
    ("shieldbearer_A", "hired_shieldbearer", "Hired Shieldbearer", ("monster", "monster/floor1/hired_shieldbearer.lua")),
    ("mender_A", "hired_mender", "Hired Mender", ("monster", "monster/floor1/hired_mender.lua")),
    ("striker_A", "hired_striker", "Hired Striker", ("monster", "monster/floor1/hired_striker.lua")),
    # batch four (Highrest, Floor 2's others, the Stair Camp)
    ("tesk_C", "npc_tesk", "Runewright Tesk", "highrest_runewright"),
    ("lowen_A", "npc_lowen", "Scout Lowen", "highrest_scout"),
    ("nessa_A", "npc_nessa", "Shepherdess Nessa", "highrest_shepherdess"),
    ("garrow_D", "npc_garrow", "Smith Garrow", "highrest_smith"),
    ("wyn_B", "npc_wyn", "Stablehand Wyn", "highrest_stablehand"),
    ("bryce_A", "npc_bryce", "Winchmaster Bryce", "highrest_winchmaster"),
    ("petrin_A", "npc_petrin", "Woolfactor Petrin", "highrest_woolfactor"),
    ("doral_A", "npc_doral", "Taskmaster Doral", ("task", 2)),
    ("ysolde_A", "npc_ysolde", "Pedlar Ysolde", "f2_pedlar"),
    ("reyne_A", "npc_reyne", "Quartermaster Reyne", "stair_quartermaster"),
    # batch five (the fence, the coaches, the manors and mansions, two keepers)
    ("marrow_A", "npc_marrow", "Fence Marrow", "quest_marrow"),
    ("dara_B", "npc_dara", "Coachwoman Dara", "millcross_coachman"),
    ("mirelle_A", "npc_mirelle", "Housekeeper Mirelle", "manor_housekeeper"),
    ("tansy_B", "npc_tansy", "Housekeeper Tansy", "manor_housekeeper_f2"),
    ("aldous_B", "npc_aldous", "Steward Aldous", "manor_steward"),
    ("bramwell_F", "npc_bramwell", "Steward Bramwell", "manor_steward_f2"),
    ("roswyn_C", "npc_roswyn", "Banker Roswyn", "mansion_banker"),
    ("odran_A", "npc_odran", "Banker Odran", "mansion_banker_f2"),
    ("brannagh_C", "npc_brannagh", "Forgemistress Brannagh", "keeper_forge"),
    ("corlo_B", "npc_corlo", "Harbour-master Corlo", "keeper_harbour"),
    # batch six (the last keepers, the house staff as a man and as a woman)
    ("isla_B", "npc_isla", "Kennelwarden Isla", "keeper_kennel"),
    ("odell_B", "npc_odell", "Stablemaster Odell", "keeper_stable"),
    ("cook_B2", "staff_cook_m", "Hired Cook (man)", ("staff", "cook", "look")),
    ("cook_B", "staff_cook_f", "Hired Cook (woman)", ("staff", "cook", "alt")),
    ("doorkeeper_E", "staff_doorkeeper_m", "Hired Doorkeeper (man)", ("staff", "doorkeeper", "look")),
    ("doorkeeper_E2", "staff_doorkeeper_f", "Hired Doorkeeper (woman)", ("staff", "doorkeeper", "alt")),
    ("bard_B2", "staff_bard_m", "Hired Bard (man)", ("staff", "bard", "look")),
    ("bard_B", "staff_bard_f", "Hired Bard (woman)", ("staff", "bard", "alt")),
    ("gardener_A", "staff_gardener_m", "Hired Gardener (man)", ("staff", "gardener", "look")),
    ("gardener_A2", "staff_gardener_f", "Hired Gardener (woman)", ("staff", "gardener", "alt")),
]
SHEETS = ROOT / "tools" / "make_creature_sheets.py"
FRAME_IDS = [f"{d}_{i}" for d in "NESW" for i in range(9)]


def new_looks_now():
    """name -> look of NEW_LOOKS as the sheet maker has it today"""
    sys.path.insert(0, str(ROOT / "tools"))
    import importlib
    import make_creature_sheets as M
    importlib.reload(M)
    return dict(M.NEW_LOOKS)


def used_looks():
    used = set(new_looks_now().values())
    for f in (ROOT / "server" / "data-spirebound").rglob("*.lua"):
        used |= {int(n) for n in re.findall(r"lookType\s*=\s*(\d{4})", f.read_text(encoding="utf-8", errors="ignore"))}
    return used


def allocate():
    """sprite name -> new look number: NPCs from 2029 (the NPC range ends at 2099), companions after the highest 22xx"""
    have = new_looks_now()
    used = used_looks()
    out, npc, mon = {}, 2029, max([n for n in used if 2200 <= n < 2300] + [2200]) + 1
    for tag, name, who, where in PICKS:
        if name in have:                                 # installed before: keep its number
            out[name] = have[name]
            continue
        if isinstance(where, tuple) and where[0] == "monster":
            while mon in used:
                mon += 1
            out[name], mon = mon, mon + 1
        else:
            while npc in used:
                npc += 1
            out[name], npc = npc, npc + 1
    if max(v for v in out.values() if v < 2200) > 2099:
        sys.exit("install: the NPC look range (2010-2099) is full")
    return out


def where_text(where):
    if isinstance(where, str):
        g = generator_of(where)
        return f"npc/{where}.lua" + (f" (from {g})" if g else "")
    if where[0] == "task":
        return f"npc/taskmasters.lua, Floor {where[1]}"
    if where[0] == "staff":
        return f"lib/spirebound/staff.lua, {where[1]} ({'the man' if where[2] == 'look' else 'the woman'})"
    return where[1]


def generator_of(stem):
    for g in GENERATORS:
        s = (ROOT / g).read_text(encoding="utf-8")
        if f'"{stem}"' in s or f'file="{stem}"' in s:
            return g
    return None


def write_table(looks):
    rows = ["# PL5: every NPC and the look of ours it gets", "",
            "Written by `python art/npckit/install.py table`. The look numbers are the ones `install` would give today",
            "(it gives the free ones at the time it runs). Frames: `.local/review/pl5/frames/<pick>/`.", "",
            "| Who | Pick | Sprite | Look | Where the look is set |", "|---|---|---|---|---|"]
    for tag, name, who, where in PICKS:
        rows.append(f"| {who} | {tag} | {name} | {looks[name]} | {where_text(where)} |")
    (KIT / "LOOKS.md").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"install: {len(PICKS)} looks in {KIT / 'LOOKS.md'}")


# ---------------------------------------------------------------- the edits
LOOK_TUPLE = re.compile(r"look=\(\s*\d+\s*,[^)]*\)")


def set_gen(gen, stem, look):
    p = ROOT / gen
    s = p.read_text(encoding="utf-8")
    i = s.find(f'"{stem}"')
    if i < 0:
        i = s.find(f'file="{stem}"')
    m = LOOK_TUPLE.search(s, i)
    assert m, f"{gen}: no look=(...) after {stem}"
    s = s[:m.start()] + f"look=({look}, 0, 0, 0, 0, 0)" + s[m.end():]
    p.write_text(s, encoding="utf-8", newline="\n")


def set_lua(stem, look):
    p = NPC / f"{stem}.lua"
    s = p.read_text(encoding="utf-8")
    m = re.search(r"local l = \{[^}]*\}", s)
    if m:
        s = s[:m.start()] + f"local l = {{ {look}, 0, 0, 0, 0, 0 }}" + s[m.end():]
    else:
        m = re.search(r"npcConfig\.outfit = \{[^}]*\}", s)
        assert m, f"{p}: no outfit line"
        s = s[:m.start()] + (f"npcConfig.outfit = {{ lookType = {look}, lookHead = 0, lookBody = 0, lookLegs = 0, "
                             f"lookFeet = 0, lookAddons = 0 }}") + s[m.end():]
    p.write_text(s, encoding="utf-8", newline="\n")


def set_task(floor, look):
    """Floors 1 and 2's taskmasters get looks of their own; the others keep the shared Tibia looks (which cycle by floor)"""
    p = NPC / "taskmasters.lua"
    s = p.read_text(encoding="utf-8")
    if "local OWN = {" not in s:
        s = s.replace("\n-- each taskmaster's own answer", "\n-- looks of our own (PL5), by floor; the floors not listed keep LOOKS\nlocal OWN = {\n}\n"
                      "\n-- each taskmaster's own answer", 1)
        a = "npcConfig.outfit = LOOKS[(floor - 1) % #LOOKS + 1]"
        assert a in s, "taskmasters.lua: the outfit line moved"
        s = s.replace(a, "npcConfig.outfit = OWN[floor] or LOOKS[(floor - 1) % #LOOKS + 1]")
    line = (f"\t[{floor}] = {{ lookType = {look}, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, "
            f"lookAddons = 0 }},\n")
    s = re.sub(rf"\t\[{floor}\] = \{{ lookType = \d+[^\n]*\n", "", s)
    s = s.replace("local OWN = {\n", "local OWN = {\n" + line, 1)
    p.write_text(s, encoding="utf-8", newline="\n")


def set_staff(kind, which, look):
    p = ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "staff.lua"
    s = p.read_text(encoding="utf-8")
    i = s.index(f"\t\t{kind} = {{")
    m = re.compile(rf"{which} = \{{ lookType = \d+[^}}]*\}}").search(s, i)
    assert m, f"staff.lua: no {which} look for {kind}"
    s = s[:m.start()] + (f"{which} = {{ lookType = {look}, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0 }}") + s[m.end():]
    p.write_text(s, encoding="utf-8", newline="\n")


def set_monster(path, look):
    p = ROOT / "server" / "data-spirebound" / path
    s = p.read_text(encoding="utf-8")
    m = re.search(r"lookType = \d+, lookHead = \d+, lookBody = \d+, lookLegs = \d+, lookFeet = \d+, lookAddons = \d+", s)
    assert m, f"{p}: no outfit"
    s = s[:m.start()] + f"lookType = {look}, lookHead = 0, lookBody = 0, lookLegs = 0, lookFeet = 0, lookAddons = 0" + s[m.end():]
    p.write_text(s, encoding="utf-8", newline="\n")


def add_new_looks(looks, approved):
    s = SHEETS.read_text(encoding="utf-8")
    have = new_looks_now()
    add = {n: v for n, v in looks.items() if n not in have}
    if not add:
        return
    m = re.search(r"NEW_LOOKS = \{.*?\}\n", s, re.S)
    body = m.group(0).rstrip()[:-1].rstrip()
    lines = [f"             # PL5, the NPCs of Floors 1 and 2 in our own looks (Jay: {approved}): people, placed like"
             " people (the 8 px shift)"]
    items = [f'"{n}": {v}' for n, v in add.items()]
    for k in range(0, len(items), 5):
        lines.append("             " + ", ".join(items[k:k + 5]) + ",")
    s = s[:m.start()] + body + ",\n" + "\n".join(lines).rstrip(",") + "}\n" + s[m.end():]
    SHEETS.write_text(s, encoding="utf-8", newline="\n")


def copy_frames():
    for tag, name, who, where in PICKS:
        src = FRAMES / tag
        dst = ROOT / "art" / "output" / name
        (dst / "frames").mkdir(parents=True, exist_ok=True)
        for fid in FRAME_IDS:
            shutil.copy(src / f"{fid}.png", dst / "frames" / f"{fid}.png")
        (dst / "meta.json").write_text(json.dumps({"palette": "none", "parts": [], "canvas_offset": [8, 8],
                                                   "from": f"PL5 kit pick {tag}"}), encoding="utf-8")


def approve(approved):
    p = ROOT / "art" / "APPROVED.txt"
    s = p.read_text(encoding="utf-8")
    have = {l.strip() for l in s.splitlines()}
    new = [name for _t, name, _w, _x in PICKS if name not in have]
    if new:
        s = s.rstrip("\n") + f"\n# PL5, the NPCs of Floors 1 and 2 in our own looks (Jay: {approved})\n" + "\n".join(new) + "\n"
        p.write_text(s, encoding="utf-8", newline="\n")


def run(cmd, env=None):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=env)
    if r.returncode:
        sys.exit(f"install: {' '.join(map(str, cmd))} failed:\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}")
    return r.stdout


def verify(looks):
    bad = []
    for tag, name, who, where in PICKS:
        n = looks[name]
        if isinstance(where, str):
            text = (NPC / f"{where}.lua").read_text(encoding="utf-8")
        elif where[0] == "task":
            text = (NPC / "taskmasters.lua").read_text(encoding="utf-8")
        elif where[0] == "staff":
            text = (ROOT / "server/data-spirebound/lib/spirebound/staff.lua").read_text(encoding="utf-8")
        else:
            text = (ROOT / "server/data-spirebound" / where[1]).read_text(encoding="utf-8")
        if not re.search(rf"(lookType = |local l = \{{ ){n}\b", text):
            bad.append(f"{who}: look {n} not set ({where_text(where)})")
    man = json.loads((ROOT / "art/creatures/game/creatures.json").read_text())["creatures"]
    packed = {c["name"]: c.get("new_look") for c in man}
    for tag, name, who, where in PICKS:
        if packed.get(name) != looks[name]:
            bad.append(f"{who}: {name} not packed with look {looks[name]}")
    if bad:
        sys.exit("install: CHECK FAILED\n  " + "\n  ".join(bad))
    print(f"install: all {len(PICKS)} NPCs point at their own look, and every look is packed")


def install(approved, client=None):
    for tag, *_ in PICKS:
        missing = [f for f in FRAME_IDS if not (FRAMES / tag / f"{f}.png").exists()]
        if missing:
            sys.exit(f"install: {tag} is missing frames {missing[:4]}")
    looks = allocate()
    copy_frames()
    approve(approved)
    add_new_looks(looks, approved)
    gens = set()
    for tag, name, who, where in PICKS:
        n = looks[name]
        if isinstance(where, str):
            g = generator_of(where)
            if g:
                set_gen(g, where, n)
                gens.add(g)
            else:
                set_lua(where, n)
        elif where[0] == "task":
            set_task(where[1], n)
        elif where[0] == "staff":
            set_staff(where[1], where[2], n)
        else:
            set_monster(where[1], n)
    for g in sorted(gens):
        run([sys.executable, g])
    print(run([sys.executable, "tools/make_creature_sheets.py"]).strip()[-300:])
    verify(looks)
    if client:
        print(run([sys.executable, "tools/install_effects.py", "client", str(client)]).strip()[-600:])
        print(run([sys.executable, "tools/install_effects.py", "check", str(client)]).strip()[-600:])
    return looks


def dryrun_inside():
    """runs inside a snapshot (board.py snapshot): installs there, then into a throw-away copy of the client's files
    (in the system's temp folder, never inside .local), and patches a copy of the client's original appearances file
    the way the server's build patches its own (tools/build_server.py), so Canary would accept every new look"""
    import tempfile
    src = LOCAL / "client" / "data" / "things" / "1511"
    tmp = Path(tempfile.mkdtemp(prefix="pl5_dryrun_"))
    try:
        client = tmp / "client"
        shutil.copytree(src, client / "data" / "things" / "1511")
        state = json.loads((src / "spirebound_effects.json").read_text())
        shutil.copy(src / state["original"], tmp / "appearances.dat")
        install("dry run", client)
        print(run([sys.executable, "tools/install_effects.py", "server", str(tmp / "appearances.dat")]).strip()[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("install: DRY RUN PASSED (the snapshot and the client copy are thrown away)")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "table"
    if cmd == "table":
        write_table(allocate())
    elif cmd == "dryrun":
        r = subprocess.run([sys.executable, "tools/board.py", "snapshot", "--", "python", "art/npckit/install.py",
                            "_inside"], cwd=ROOT, text=True)
        sys.exit(r.returncode)
    elif cmd == "_inside":
        dryrun_inside()
    elif cmd == "install":
        if "--approved" not in sys.argv:
            sys.exit('install: give Jay\'s words: install --approved "<his words>"')
        install(sys.argv[sys.argv.index("--approved") + 1])
        print("install: done. Run tools/check_records.py, commit, then restart the server (it installs the client pack).")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
