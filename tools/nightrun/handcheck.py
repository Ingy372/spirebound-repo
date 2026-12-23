"""The testers' hands (client/modules/game_autopilot/hands.lua) checked with real lines planted (handcheck.lua),
through WSL's lua5.1, as night.py selftest's part: potion and spell refusals read only from the game's answer, and
weapons scored by their level (2026-12-22)."""
from __future__ import annotations

import os
import subprocess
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
                          "local at = c:getName():find('Vanguard') and 80 or 70", "if partyNear and #hurt > 0 then return end",
                          "if e.kind == 'party' and groupHurt >= 2 then", "if heardMarks(text) then return end",
                          "if marked(tp) then return true end", "local n = walkSteps(me, to, 8)",
                          "holding and shooting for 3 s", "goal = goal or friend or") if w not in pilot]
    # the server tells only Pilot accounts of a boss's marks, and still lays the boss's own marks
    dev = (ROOT / "server/data-spirebound/scripts/spirebound/dev_pilot.lua").read_text(encoding="utf-8")
    wiring += [w for w in ('"pilot marks: " .. table.concat(parts, " ") .. " in "', "if isPilotAccount(c) then",
                           "return markTiles(bossId, tiles, minDmg, maxDmg, minMs)") if w not in dev]
    # (the lead, 2026-12-22) right-sized shopping and leaving a hunt when the potions are gone
    wiring += [w for w in ("local lb = step.leaveBelow", "hunt: leaving, potions nearly gone", "idx = #plan.steps") if w not in pilot]
    head_src = (ROOT / "tools/nightrun/head.py").read_text(encoding="utf-8")
    wiring += [w for w in ('s["leaveBelow"] = self.leave_below()', "self.trip_left = (count(end, HP_POTIONS)",
                           'or ("low on" in why and not short)', "h, m = fit_weight(") if w not in head_src]
    import sys
    sys.path.insert(0, str(ROOT / "tools/nightrun"))
    import head as HD
    sums = [(HD.grown(20, None, 0), 20, "first trip buys the least"), (HD.grown(20, 40, 0), 50, "drank 40: 50"),
            (HD.grown(20, 40, 35), 20, "drank 5: never below the least"), (HD.fit_weight(100, 50, 300), (58, 30), "weight cut"),
            (HD.fit_weight(10, 10, 300), (10, 10), "light enough")]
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
