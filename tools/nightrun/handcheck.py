"""The testers' hands (client/modules/game_autopilot/hands.lua) checked with real lines planted (handcheck.lua),
through WSL's lua5.1, as night.py selftest's part: potion and spell refusals read only from the game's answer, and
weapons scored by their level (2026-12-22)."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def wsl(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    return "/mnt/" + s[0].lower() + s[2:]


def selftest() -> bool:
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    # on Windows through WSL; inside Linux (the boot test runs there, tools/test_boot.sh) lua5.1 directly: there is no wsl
    lua, conv = (["wsl", "-e", "lua5.1"], wsl) if os.name == "nt" else (["lua5.1"], lambda p: str(p.resolve()))
    try:
        r = subprocess.run(lua + [conv(ROOT / "tools/nightrun/handcheck.lua"), conv(ROOT / "client/modules/game_autopilot/hands.lua")],
                           capture_output=True, text=True, timeout=60, env=env)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"nightrun handcheck: could not run lua5.1 through WSL ({e})")
        return False
    out = (r.stdout + r.stderr).strip()
    ok = r.returncode == 0 and out.endswith("handcheck ok")
    # the client uses those rules, and the loose matches that struck potions off from a look never come back
    pilot = (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    wiring = [w for w in ("NightHands.potionRefusal(text, mine", "potionRefused(text, true)", "potionRefused(text, false)",
                          "NightHands.potionStillRefused(refusedPotion[id], now())",
                          # a fighter with a crowd on it drinks mana for its area spell (2026-12-22)
                          "if e.area and e.mana > 0 and t >= (ready[e.words] or 0) and mana < e.mana + hm",
                          "drinking a mana potion' .. (forArea and ' for an area spell'",
                          # light on Jay's PC: 10 frames a second, a small window, no sound (Jay, 2026-12-22)
                          "(plan.fps or 10)", "g_sounds.setAudioEnabled(false)", "width = 640, height = 480",
                          # the raid session's Axe-Lord fights (2026-12-22): a party's healer heals first (tank above
                          # 80%), the Pilots step off a boss's warning marks the server tells them of, a ranged Pilot
                          # boxed in a corner holds instead of walking into the boss, the tank looks for a lost boss
                          # among its party
                          "local at = c:getName():find('Vanguard') and 90 or 70", "if partyNear and #hurt > 0 then return end",
                          "if e.kind == 'party' and groupHurt >= 2 then", "if heardMarks(text) or heardSafe(text) then return end", "local function safeGo(player)", "local function stepAside(player, to)", "local function tauntWhy(player, t)", "walking back toward the gate", "drinking a mana potion for its strikes (no taunt yet)", "gold container full: changed 100 ", "if text:find('category Gold is full') then goldFullAt = now() end", "if lb and adj > 0 and step.home then", "if not partyAround(player) then return nil end", "again after the step aside", "mana this minute: ",
                          "if marked(tp) then return true end", "local n = walkSteps(me, to, 8)",
                          "holding and shooting for 3 s", "goal = goal or friend or",
                          # Jay's tester rules (2026-12-22): stand and fight, leave a lost fight's ground, the tank's
                          # taunt on cooldown, nobody on the boss before the tank, the cheapest spell on one monster,
                          # close enough to a taken waypoint
                          "not plan.fair and kite(player)", "fight lost: health", "return cast(e, 'taunt: ' .. why)",
                          "assist: the tank has", "close enough to ",
                          # the rotation a player plays (rules 9a-f): roles from rotation.lua, weapon only when low,
                          # area on three or more, buffs on long fights, mana for speed by phase, Rally Cry heard
                          "NightHands.role(e.words", "local low = mana - e.mana < healMana + maxMana / 3",
                          "score = n >= 3 and (100 +", "want = bossy() or longFight()", "local speedOk = not plan.fair",
                          "rallyHeard[name] = now()") if w not in pilot]
    # the server tells only Pilot accounts of a boss's marks, and still lays the boss's own marks
    dev = (ROOT / "server/data-spirebound/scripts/spirebound/dev_pilot.lua").read_text(encoding="utf-8")
    wiring += [w for w in ('"pilot marks: " .. table.concat(parts, " ") .. " in "', "if isPilotAccount(c) then",
                           "SpireBoss.pilotNotify = function(kind, tiles, ms)") if w not in dev]   # (boss mechanics 2026-12-23: every warning goes through SpireBoss.telegraph)
    # (the lead, 2026-12-22) right-sized shopping and leaving a hunt when the potions are gone
    wiring += [w for w in ("local lb = step.leaveBelow", "hunt: leaving, potions nearly gone", "idx = #plan.steps",
                           # (Jay, 2026-12-26) mana shield always, casters drink mana at 70%, fight while leaving
                           "not shielded and (not inPz or", "< NightHands.manaAt(player:getVocation())", "if holding and ((lb.health", "hunt: boxed in by %d on the way home") if w not in pilot]
    head_src = (ROOT / "tools/nightrun/head.py").read_text(encoding="utf-8")
    wiring += [w for w in ('s["leaveBelow"] = self.leave_below()', "self.trip_left = (count(end, HP_POTIONS)",
                           'or ("low on" in why and not short)', "bh, bm = fill(room, budget, health_share(",
                           "self.drop_junk()", "if task and self.task_done():", 'held.get("ground") == g["id"]', "need = tier_level_needed(", 'per = ((s["gold"] + s.get("loot", 0) + s.get("task_gold", 0)) if money',
                           "lost a fight in ", "self.task_errand(self.next_ground)", "self.unlock_errands()",
                           's["speed"] = self.phase() == "grind"', "wanted & {n for n, _ in ground_monsters(camp)}")
              if w not in head_src]
    hands = (ROOT / "client" / "modules" / "game_autopilot" / "hands.lua").read_text(encoding="utf-8")
    otmod = (ROOT / "client" / "modules" / "game_autopilot" / "game_autopilot.otmod").read_text(encoding="utf-8")
    wiring += [w for w in ("function H.role(", "function H.damageLine(", "mana = u.mana or 0, damage = u.damage or 0")
               if w not in hands]
    wiring += [w for w in ("scripts: [ hands, rotation, autopilot ]",) if w not in otmod]
    import sys
    sys.path.insert(0, str(ROOT / "tools/nightrun"))
    import head as HD
    import weights as WT
    sums = [(HD.fill(300, 10_000, 0.3, 0, 0, 2.7, 2.7, 50, 56), (33, 78), "fills the room, 30% health"),
            (HD.fill(300, 1_000, 0.3, 0, 0, 2.7, 2.7, 50, 56), (5, 13), "the gold runs out first"),
            (HD.fill(50, 10**6, 0.5, 10, 10, 2.7, 2.7, 50, 56), (9, 9), "what it carries weighs nothing more"),
            (HD.fill(0, 10**6, 0.5, 0, 0, 2.7, 2.7, 50, 56), (0, 0), "no room, nothing"),
            (HD.trip_earned(500, 3200, 1000), 2700, "loot earned counts the coins picked up"),
            (HD.trip_earned(500, 800, 1000), 500, "coins spent on the way are not loot lost"),
            (HD.coin_value({"bagIds": [[3031, 50], [3035, 3], [3043, 1]]}), 10350, "coins in gold"),
            (HD.fill(180, 8000, 0.1, 0, 0, 2.7, 2.7, 50, 56, 4, 70), (7, 59), "a least that does not fit still fills (night 2026-12-23)"),
            (round(HD.health_share(20, 15, 0, 0), 3), round(20 / 35, 3), "first trip: SUPPLY's split"),
            (round(HD.health_share(4, 70, 0, 300), 3), round(4 / 374, 3), "later: its own drinking"),
            (HD.junk([(1, 1), (2, 1), (3, 1)], {1: 10, 2: 200}.get, {1: 30, 2: 20, 3: 40}.get, set(), True), [1],
             "drops only what a shop paid little an ounce for"),
            (HD.junk([(1, 1)], {1: 10}.get, {1: 30}.get, set(), False), [], "nothing dropped while there is room"),
            (HD.junk([(1, 1)], {1: 10}.get, {1: 30}.get, {1}, True), [], "keepers stay"),
            (HD.money_floor("Mystic", 28), 6000, "the casters' floor at 28"), (HD.phase_of("Vanguard", 31, 9000), "money", "under the floor"),
            (HD.phase_of("Vanguard", 31, 20000), "grind", "over it"),
            (HD.tier_level_needed("Weaponsmith Garrick: Tier 5 needs level 30 to wear, and you are level 29."), 30, "Garrick's level"),
            (WT.selftest(), True, "weights")]
    sys.path.insert(0, str(ROOT / "tools"))
    import gen_rotation as RO
    import unlocks as UL
    tasks = HD.task_list()
    sums += [(RO.selftest(), True, "rotation"), (UL.selftest(), True, "unlocks"),
             (HD.task_list('{ id = "t1_x", floor = 1, monster = "Field Rat", count = 75, gold = 30, points = 1, minLevel = 9 },')[0]["minLevel"],
              9, "task table"),
             (HD.task_for(HD.camp_of("bramble_run"), tasks, 20, {}, 0)["monster"], "Meadow Wolf", "the ground's main monster"),
             (HD.task_for(HD.camp_of("bramble_run"), tasks, 20, {"t1_meadowwolf": 99}, 0)["monster"], "Thornsnap",
              "the next one while the first waits out its day"),
             (HD.ground_monsters(HD.camp_of("f2_crags"))[0][0], "Ridge Cat", "Floor 2's grounds counted from their groups"),
             ((ROOT / "client" / "modules" / "game_autopilot" / "rotation.lua").read_text(encoding="utf-8")
              .count("NightRotation"), 1, "rotation.lua generated"),
             ("| Heavy Strike |" in (ROOT / "docs" / "playtests" / "night" / "ROTATIONS.md").read_text(encoding="utf-8"),
              True, "the rotation page for Jay")]
    for got, exp, what in sums:
        if got != exp:
            out += f"\nshopping: {what}: got {got}, expected {exp}"
            ok = False
    loose = [w for w in ("text:find('can only be')", "text:find('may drink')", "text:find('only be consumed')") if w in pilot]
    if wiring or loose:
        out += f"\nthe autopilot does not use the hands' refusal rule ({wiring}) or still matches loosely ({loose})"
        ok = False
    print("nightrun handcheck: " + ("ok" if ok else out[-800:]))
    return ok
