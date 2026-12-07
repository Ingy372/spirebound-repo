"""Proof runs (design 14.1, roadmap NR8): one behaviour each, a few minutes each, from a prepared state on the night
server, through the real path (the same tester code a night run uses, a real client, the real game).

    python tools/nightrun/night.py prove <name>      one proof
    python tools/nightrun/night.py prove all         every proof in turn (one client window at a time)
    python tools/nightrun/night.py prove list        the proofs and their last result

How a state is prepared (said in every result): the proof character "Pilot Proof" on the night server's own database
is re-made for each proof by copying one of the night testers (its character row, items, saved progress and quest
storage), then its level, gold, place and items are changed in that database while it is offline. Nothing is done in
the game by a test command: the testers are players.

Results go to .local/nightrun/proofs.json (read by every night report: a behaviour without a passing proof is listed
as unproven) and docs/playtests/night/proofs.md; each result has a picture of the real client in
.local/nightrun/proofs/<name>.png.
"""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import client as NC

ROOT = Path(__file__).resolve().parents[2]
OUT = NC.OUT / "proofs"
RESULTS = NC.OUT / "proofs.json"
PAGE = ROOT / "docs" / "playtests" / "night" / "proofs.md"
CHAR, ACCOUNT, TAG = "Pilot Proof", "autopilot", "proof"
POTIONS = (266, 236, 239, 268, 237, 238)
COIN_IDS = (3031, 3035, 3043)
# per class: base health/mana/capacity gains per level after 8 (server/core-overrides/XML/vocations.xml)
GAIN = {"Vanguard": (15, 5, 25), "Ranger": (10, 15, 20), "Arcanist": (5, 30, 10), "Mystic": (5, 30, 10)}
SOURCE = {"Vanguard": "Pilot Dusk Vanguard", "Ranger": "Pilot Dusk Ranger", "Arcanist": "Pilot Dusk Arcanist",
          "Mystic": "Pilot Dusk Mystic"}


def exp_for(level):
    l = level - 1
    return (50 * l ** 3 - 150 * l ** 2 + 400 * l) // 3


def stats_for(cls, level):
    h, m, c = GAIN[cls]
    lo = min(level, 8) - 1
    extra = max(0, level - 8)
    return 150 + 5 * lo + h * extra, 55 + 5 * lo + m * extra, 400 + 10 * lo + c * extra


def mysql(q):
    r = NC.wsl(f"mysql -h127.0.0.1 -uspire -pspiretest spirebound_night -e \"{q}\"")
    if r.returncode != 0:
        raise RuntimeError(f"night database: {r.stderr.strip()[:300]}")
    return r


def offline():
    # also a proof character whose row was already replaced while it was still in the game (it would be rejoined by
    # the next login under the same name, old level and all)
    rows = NC.sql(f"SELECT COUNT(*) FROM players_online o LEFT JOIN players p ON p.id = o.player_id "
                  f"WHERE p.id IS NULL OR p.name = '{CHAR}'")
    return not rows or rows[0][0] in ("0", "")


def remove_char():
    mysql(f"SET @old=(SELECT id FROM players WHERE name='{CHAR}'); "
          f"DELETE FROM kv_store WHERE @old IS NOT NULL AND key_name LIKE CONCAT('player.', @old, '.%'); "
          f"DELETE FROM player_items WHERE player_id=@old; DELETE FROM player_depotitems WHERE player_id=@old; "
          f"DELETE FROM player_storage WHERE player_id=@old; DELETE FROM player_deaths WHERE player_id=@old; "
          f"DELETE FROM players WHERE name='{CHAR}';")


def prepare(cls=None, level=None, bank=None, coins=None, pos=None, drop=(), add=(), kv_delete=(), health=None,
            fresh=False, clear_loot=False):
    """Re-make "Pilot Proof" on the night server's database. Returns the sentence every result carries."""
    # a client closed in a fight leaves its character standing in the game (the online list drops it at once), and the
    # next login under the same name would rejoin that old character: every proof starts on a freshly restarted night
    # server (25 seconds), and rows left by a character removed while it stood in the game are cleared
    NC.server("start")
    mysql("DELETE FROM player_items WHERE player_id NOT IN (SELECT id FROM players);")
    remove_char()
    if fresh:
        mysql(f"SET @acc=(SELECT id FROM accounts WHERE name='{ACCOUNT}'); "
              f"INSERT INTO players (name, group_id, account_id, level, vocation, health, healthmax, experience, lookbody, "
              f"lookfeet, lookhead, looklegs, looktype, mana, manamax, town_id, conditions, cap, sex) VALUES ('{CHAR}', 1, @acc, "
              f"1, 0, 150, 150, 0, 68, 76, 78, 58, 128, 55, 55, 1, '', 400, 1);")
        return "prepared on the night server: a new level 1 character as the website makes one (database insert)"
    src = SOURCE[cls]
    mysql(f"SET @src=(SELECT id FROM players WHERE name='{src}'); SET @acc=(SELECT id FROM accounts WHERE name='{ACCOUNT}'); "
          f"DROP TEMPORARY TABLE IF EXISTS tp; CREATE TEMPORARY TABLE tp SELECT * FROM players WHERE id=@src; "
          f"UPDATE tp SET id=0, name='{CHAR}', account_id=@acc; INSERT INTO players SELECT * FROM tp; "
          f"SET @new=(SELECT id FROM players WHERE name='{CHAR}'); "
          f"INSERT INTO player_items SELECT @new, pid, sid, itemtype, count, attributes FROM player_items WHERE player_id=@src; "
          f"INSERT INTO player_storage SELECT @new, s.key, s.value FROM player_storage s WHERE s.player_id=@src; "
          f"INSERT INTO kv_store SELECT REPLACE(key_name, CONCAT('player.', @src, '.'), CONCAT('player.', @new, '.')), "
          f"timestamp, value FROM kv_store WHERE key_name LIKE CONCAT('player.', @src, '.%');")
    new = NC.sql(f"SELECT id FROM players WHERE name='{CHAR}'")[0][0]
    sets, said = [], [f"copied from {src}"]
    if level:
        hp, mp, cap = stats_for(cls, level)
        sets += [f"level={level}", f"experience={exp_for(level)}", f"healthmax={hp}", f"manamax={mp}", f"cap={cap}",
                 f"health={hp}", f"mana={mp}"]
        said.append(f"level set to {level}")
    if health is not None:
        hp = stats_for(cls, level or int(NC.sql(f"SELECT level FROM players WHERE id={new}")[0][0]))[0]
        sets.append(f"health={max(1, int(hp * health))}")
        said.append(f"health set to {int(health * 100)}%")
    if bank is not None:
        sets.append(f"balance={bank}")
        said.append(f"bank {bank} gold")
    if pos:
        sets += [f"posx={pos[0]}", f"posy={pos[1]}", f"posz={pos[2]}"]
        said.append(f"placed at {tuple(pos)}")
    if sets:
        mysql(f"UPDATE players SET {', '.join(sets)} WHERE id={new};")
    if clear_loot:                               # an empty backpack apart from what a player keeps (potions, food, tools...)
        import head as HD
        keep = ", ".join(str(i) for i in sorted(HD.KEEP_IDS))
        mysql(f"DELETE FROM player_items WHERE player_id={new} AND pid=(SELECT sid FROM (SELECT sid FROM player_items "
              f"WHERE player_id={new} AND pid=3) b) AND itemtype NOT IN ({keep});")
        said.append("loot taken out of the backpack")
    drop = tuple(drop) + (COIN_IDS if coins is not None else ())
    if drop:
        mysql(f"DELETE FROM player_items WHERE player_id={new} AND itemtype IN ({', '.join(map(str, drop))});")
        said.append("removed items " + ", ".join(map(str, drop)))
    add = list(add) + ([(3031, coins % 100), (3035, coins // 100)] if coins else [])
    if add:
        bp = NC.sql(f"SELECT sid FROM player_items WHERE player_id={new} AND pid=3")
        top = NC.sql(f"SELECT MAX(sid) FROM player_items WHERE player_id={new}")
        if not bp:
            raise RuntimeError("the copied character wears no backpack")
        sid = int(top[0][0] or 100)
        vals = []
        for item, n in add:
            if n <= 0:
                continue
            sid += 1
            vals.append(f"({new}, {bp[0][0]}, {sid}, {item}, {n}, '')")
        if vals:
            mysql(f"INSERT INTO player_items (player_id, pid, sid, itemtype, count, attributes) VALUES {', '.join(vals)};")
        said.append("added " + ", ".join(f"{n} x item {i}" for i, n in add if n > 0))
    for k in kv_delete:
        mysql(f"DELETE FROM kv_store WHERE key_name = 'player.{new}.{k}';")
        said.append(f"forgot saved progress {k}")
    return "prepared on the night server (database, character offline): " + "; ".join(said)


def set_level(char, cls, level, supplies=((266, 15), (268, 30))):
    """NR10: put one night tester at a level in place (its own gear and progress), with potions, in town, offline.
    Returns the sentence the report carries."""
    for _ in range(40):
        rows = NC.sql(f"SELECT COUNT(*) FROM players_online o JOIN players p ON p.id = o.player_id WHERE p.name = '{char}'")
        if not rows or rows[0][0] in ("0", ""):
            break
        time.sleep(3)
    hp, mp, cap = stats_for(cls, level)
    pid = NC.sql(f"SELECT id FROM players WHERE name = '{char}'")[0][0]
    mysql(f"UPDATE players SET level={level}, experience={exp_for(level)}, healthmax={hp}, health={hp}, manamax={mp}, "
          f"mana={mp}, cap={cap}, posx=0, posy=0, posz=0 WHERE id={pid};")
    bp = NC.sql(f"SELECT sid FROM player_items WHERE player_id={pid} AND pid=3")
    top = NC.sql(f"SELECT MAX(sid) FROM player_items WHERE player_id={pid}")
    if bp:
        sid = int(top[0][0] or 100)
        vals = []
        for item, n in supplies:
            sid += 1
            vals.append(f"({pid}, {bp[0][0]}, {sid}, {item}, {n}, '')")
        mysql(f"INSERT INTO player_items (player_id, pid, sid, itemtype, count, attributes) VALUES {', '.join(vals)};")
    return f"{char}: set to level {level} in the night server's database (own gear kept; 15 health and 30 mana potions; at the temple)"


# ---------------------------------------------------------------------------------------------- one proof
class Proof:
    def __init__(self, name, cls):
        import head as HD
        import watchdog as WD
        self.name, self.cls = name, cls
        HD.CLASSES[TAG] = cls or "Vanguard"
        self.out = OUT / name
        if self.out.exists():
            shutil.rmtree(self.out, ignore_errors=True)
        self.out.mkdir(parents=True, exist_ok=True)
        self.wd = WD.Watchdog(self.out, NC.write_dir(), NC.OUT / "server.log")
        self.t = HD.Tester(TAG, CHAR, ACCOUNT, self.out, self.wd)
        self.HD = HD

    def start(self):
        self.t.client.start()
        self.wd.started(self.t)
        return self.t.st

    def stop(self):
        try:
            self.t.client.stop()
        finally:
            self.t.client.kill()

    def picture(self):
        st = self.t.st or {}
        src = st.get("screenshot")
        if src and (NC.write_dir() / src).exists():
            dst = OUT / f"{self.name}.png"
            shutil.copyfile(NC.write_dir() / src, dst)
            return str(dst.relative_to(ROOT)).replace("\\", "/")
        return None


def p_resupply():
    """Level 14, no potions, gold in the bank and none carried: goes to town, buys enough for the next trip."""
    how = prepare("Vanguard", level=14, bank=1500, coins=0, drop=POTIONS, pos=None)
    p = Proof("resupply", "Vanguard")
    try:
        st = p.start()
        HD = p.HD
        before = (HD.count(st, HD.HP_POTIONS), NC.sql(f"SELECT balance FROM players WHERE name='{CHAR}'")[0][0])
        why = p.t.needs_town()
        if not why:
            return False, f"it did not see that it needs supplies (no reason to go to town) [{how}]", p
        p.t.town(why)
        st = p.t.st
        hp = HD.count(st, HD.HP_POTIONS)
        want = HD.SUPPLY["Vanguard"][0]
        ok = hp >= max(10, want // 2)
        return ok, (f"went to town ({why}); health potions {before[0]} -> {hp} (wants {want}), bank {before[1]} gold at "
                    f"the start, none carried [{how}]"), p
    finally:
        p.stop()


def p_weapon10():
    """Level 10 Ranger without the barracks weapon: answers Captain Dorrow's question and gets it."""
    how = prepare("Ranger", level=10, kv_delete=("spirebound.gear_main_1",))
    p = Proof("weapon10", "Ranger")
    try:
        p.start()
        p.t.read_upgrade()
        if "dorrow" not in p.t.upgrade_line.lower():
            return False, f"the Next line did not send it to Captain Dorrow: {p.t.upgrade_line!r} [{how}]", p
        p.t.upgrade_errand()
        line = p.t.upgrade_line
        ok = "level 10 weapon" in p.t.milestones and "ask for a weapon" not in line.lower()
        return ok, f"Next line after the visit: {line!r} [{how}]", p
    finally:
        p.stop()


def p_yard():
    """A new character passes every Arrival Yard gate and the Proving, and reaches Hearthgate with a class."""
    how = prepare(fresh=True)
    p = Proof("yard", "Vanguard")
    try:
        p.start()
        t, end = p.t, time.time() + 13 * 60
        while time.time() < end:
            st = t.st
            if st.get("vocation", 0) and st.get("z") == 7 and not (1270 <= st["x"] <= 1333 and 1336 <= st["y"] <= 1360):
                break
            if st.get("vocation", 0) == 0 and st["z"] in (7, 8):
                t.yard()
            elif st["z"] == 9:
                t.proving()
            else:
                t.play([{"do": "wait", "seconds": 3}], "wait")
        st = t.st
        ok = bool(st.get("vocation")) and st.get("z") == 7
        return ok, (f"class {st.get('vocation')} (client number), at {(st.get('x'), st.get('y'), st.get('z'))}, level "
                    f"{st.get('level')} after {t.played / 60:.0f} minutes [{how}]"), p
    finally:
        p.stop()


def p_ground_choice():
    """At level 20 it chooses a ground for its level (not the starter grounds it hunted before) and gains experience."""
    how = prepare("Arcanist", level=20, add=SUPPLIED, clear_loot=True)
    p = Proof("ground_choice", "Arcanist")
    try:
        p.start()
        t = p.t
        t.ground_stats["starter_south"] = dict(secs=3600, xp=40000, gold=0, deaths=0, laps=10, title="Sproutling Glade")
        t.upgrade_line = ""                         # by level alone: no quest naming a ground (that rule goes first)
        settled(t)
        g = t.pick_ground()
        lvl = t.st.get("level")
        fits = g["lo"] <= lvl <= g["hi"] + 2
        b = t.st.get("experience", 0)
        t.hunt_lap(g)
        gained = t.st.get("experience", 0) - b
        ok = fits and g["id"] != "starter_south" and gained > 0
        return ok, f"chose {g['title']} (levels {g['lo']}-{g['hi']}) at level {lvl}; one lap gained {gained} experience [{how}]", p
    finally:
        p.stop()


def p_give_up():
    """A ground that kills it twice in an hour is left: the next choice is another ground."""
    import head as HD
    how = prepare("Mystic", level=9, drop=POTIONS, clear_loot=True)
    p = Proof("give_up", "Mystic")
    try:
        p.start()
        t = p.t
        deadly = next(g for g in HD.grounds() if g["id"] == "wolf_copse")
        t.death_times[deadly["id"]] = [t.played - 60]          # one death there a minute ago (seeded)
        settled(t)
        end = time.time() + 12 * 60
        while time.time() < end and deadly["id"] not in t.avoid:
            settled(t)
            t.hunt_lap(deadly)
        nxt = t.pick_ground()
        ok = deadly["id"] in t.avoid and nxt["id"] != deadly["id"]
        return ok, (f"deaths at Wolf Copse this proof: {t.total('died')}; left it: {deadly['id'] in t.avoid}; next choice "
                    f"{nxt['title']} [{how}; one earlier death there seeded in the tester's memory]"), p
    finally:
        p.stop()


def p_sell_bank():
    """Carrying loot and 600 gold: sells the loot and puts the gold in the bank."""
    how = prepare("Ranger", coins=600, bank=100, add=((9668, 20), (9640, 5), (3738, 3)))
    p = Proof("sell_bank", "Ranger")
    try:
        st = p.start()
        HD = p.HD
        loot0 = HD.count(st, (9668, 9640, 3738))
        bank0 = int(NC.sql(f"SELECT balance FROM players WHERE name='{CHAR}'")[0][0])
        p.t.town("carrying loot worth selling")
        st = p.t.st
        loot1 = HD.count(st, (9668, 9640, 3738))
        bank1 = getattr(p.t, "funds", bank0)          # the balance the banker said ("Your account balance is ...")
        ok = loot1 < loot0 and bank1 >= bank0 + 500 and HD.coins(st) < 100
        return ok, (f"loot stacks {loot0} -> {loot1}; bank {bank0} -> {bank1}; coins carried after: {HD.coins(st)} [{how}]"), p
    finally:
        p.stop()


def p_tier():
    """With the shards and the gold, it takes tier 1 at Weaponsmith Garrick."""
    how = prepare("Vanguard", add=((16124, 10),), coins=800, bank=1000)
    p = Proof("tier", "Vanguard")
    try:
        p.start()
        t = p.t
        t.read_upgrade()
        line0 = t.upgrade_line
        t.upgrade_errand()
        ok = any(k.startswith("tier") for k in t.milestones)
        return ok, f"Next line before: {line0!r}; after: {t.upgrade_line!r} [{how}]", p
    finally:
        p.stop()


SUPPLIED = ((266, 15), (268, 30))          # potions, so the proof is not cut short by a trip to town


def settled(t):
    """As if it had just come back from town: a proof of one behaviour is not interrupted by another."""
    t.last_town, t.last_town_why = t.played, "just back from town (proof)"


def _hunt(p, ground, seconds=None):
    """One real hunting lap (the night run's own: the walk through the ground's planned path, fighting on the way)."""
    import head as HD
    settled(p.t)
    g = next(x for x in HD.grounds() if x["id"] == ground)
    p.t.hunt_lap(g)
    return p.t.st


def _used(st, kinds):
    return sum(u.get("used", 0) for u in (st.get("spells") or {}).values() if u.get("kind") in kinds)


def p_attack_one():
    """On single monsters it uses its attack spells and weapon skills, and kills."""
    how = prepare("Arcanist", level=12, add=SUPPLIED, clear_loot=True)
    p = Proof("attack_one", "Arcanist")
    try:
        p.start()
        st = _hunt(p, "wasp_fields")              # the Arcanist's own ground (levels 7-12)
        n = _used(st, ("attack_target", "skill (opener)", "skill (link)", "skill (finisher)", "strike"))
        ok = n > 0 and p.t.total("kills") > 0
        return ok, f"single-target spells and skills used {n}, kills {p.t.total('kills')}; kit: {st.get('kit')} [{how}]", p
    finally:
        p.stop()


def p_attack_three():
    """With three or more monsters around it, an area spell is used."""
    how = prepare("Mystic", level=21, add=SUPPLIED, clear_loot=True)
    p = Proof("attack_three", "Mystic")
    try:
        p.start()
        st = _hunt(p, "wolf_copse")               # wolves come in packs
        n = _used(st, ("attack_area",))
        ok = n > 0
        return ok, f"area spells used {n}, kills {p.t.total('kills')}; kit: {st.get('kit')} [{how}]", p
    finally:
        p.stop()


def p_heal():
    """Hurt (35% health) and hunting: it heals itself back up."""
    how = prepare("Mystic", level=15, health=0.35, clear_loot=True)
    p = Proof("heal", "Mystic")
    try:
        st = p.start()
        h0 = st.get("health", 0) / max(1, st.get("maxHealth", 1))
        st = _hunt(p, "starter_south")
        h1 = st.get("health", 0) / max(1, st.get("maxHealth", 1))
        n = _used(st, ("heal", "heal_party", "heal_last", "heal_target"))
        ok = n > 0 and h1 >= 0.6
        return ok, f"health {h0:.0%} -> {h1:.0%}; heal spells used {n}; potions drunk {p.t.total('potions')} [{how}]", p
    finally:
        p.stop()


def p_quest_step():
    """A quest NPC named on the Next line (or in its log): it talks to them and takes the step."""
    how = prepare("Vanguard")
    p = Proof("quest_step", "Vanguard")
    try:
        p.start()
        said = p.t.converse("Hunter Brannoch", ["quest", "mission", "task", "report", "yes"], first=["quest"])
        text = " | ".join(said)
        ok = "quest log" in text.lower() or "thank you" in text.lower() or "well done" in text.lower()
        return ok, f"Hunter Brannoch: {text[-300:]} [{how}]", p
    finally:
        p.stop()


def p_party():
    """Four testers form a party (design 6.3)."""
    return False, ("not built: the testers have no party behaviour yet (roadmap NR4), and a proof of four needs four "
                   "client windows, which wait for a time Jay is away"), None


PROOFS = {"resupply": p_resupply, "weapon10": p_weapon10, "yard": p_yard, "ground_choice": p_ground_choice,
          "give_up": p_give_up, "sell_bank": p_sell_bank, "tier": p_tier, "attack_one": p_attack_one,
          "attack_three": p_attack_three, "heal": p_heal, "quest_step": p_quest_step, "party": p_party}


def results():
    return json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {}


def run_one(name):
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    pic = None
    try:
        ok, why, p = PROOFS[name]()
        pic = p.picture() if p else None
    except Exception as e:                   # a proof that breaks is a FAIL with the reason, never a silent skip
        ok, why = False, f"the proof itself broke: {type(e).__name__}: {e}"
    res = results()
    res[name] = dict(result="PASS" if ok else "FAIL", reason=why, picture=pic, at=time.strftime("%Y-%m-%d %H:%M"),
                     minutes=round((time.time() - t0) / 60, 1), commit=_commit())
    RESULTS.write_text(json.dumps(res, indent=1), encoding="utf-8")
    write_page(res)
    print(f"{name}: {'PASS' if ok else 'FAIL'}: {why}" + (f" (picture {pic})" if pic else ""), flush=True)
    return ok


def _commit():
    import subprocess
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def write_page(res):
    L = ["# Night run proofs (`night.py prove`)", "",
         "Each proof puts one tester in a prepared state on the night server and checks one behaviour through the real "
         "path (design 14.1). States are prepared in the night server's own database while the proof character is "
         "offline; each line says how. Pictures stay on Jay's PC in `.local/nightrun/proofs/`.", "",
         "| Proof | Result | When | Minutes | Why |", "|---|---|---|---|---|"]
    for name in PROOFS:
        r = res.get(name)
        if not r:
            L.append(f"| {name} | not run | | | |")
            continue
        L.append(f"| {name} | **{r['result']}** | {r['at']} ({r.get('commit')}) | {r['minutes']} | {r['reason'].replace('|', '/')} |")
    status = PAGE.parent / "proofs_status.md"           # the night-run session's latest report for the lead (kept by hand)
    if status.exists():
        L += ["", status.read_text(encoding="utf-8").strip()]
    PAGE.parent.mkdir(parents=True, exist_ok=True)
    PAGE.write_text("\n".join(L) + "\n", encoding="utf-8")


def main(argv):
    if not argv or argv[0] == "list":
        res = results()
        for name in PROOFS:
            r = res.get(name)
            print(f"{name:14} {r['result'] if r else 'not run':8} {(r or {}).get('reason', '')[:120]}")
        return 0
    if NC.jay_playing():
        print("nightrun prove: Jay's own game client is open: not starting")
        return 3
    if NC.server("status") != "online":
        print("nightrun prove: starting the night server:", NC.server("start"))
    NC.setup()
    names = list(PROOFS) if argv[0] == "all" else argv
    bad = [n for n in names if n not in PROOFS]
    if bad:
        print("nightrun prove: no such proof:", ", ".join(bad), "| proofs:", ", ".join(PROOFS))
        return 2
    oks = [run_one(n) for n in names]
    print(f"nightrun prove: {sum(oks)} of {len(oks)} passed")
    return 0 if all(oks) else 1
