"""HL10: the night testers play The First Saddle (design docs/superpowers/specs/2026-12-07-floor2-mounts-design.md section 5),
as a player would: Stablehand Wyn's {first saddle}, a coil of rope and the halter from Ropemaker Iwan, the week's herd
found from what Wyn and Iwan said (the coat and the meadow), three oat cakes held out to a pony about a minute apart
(used on the tile it stands on), the herd found again at its other meadow when it bolts, the pony led home to Wyn by
the roads, and {saddle}. Fair-play rule (design 6.4): it knows only what an NPC said, its screen ("around") and the
public map's named points (the meadows are marked on the player's map by the game itself).

Called by tools/nightrun/head.py once a tester stands on Floor 2 (testers reach Floor 2 with HL13). Coverage:
mounts.lua, mounts_data.lua, highrest_stablehand in tools/nightrun/coverage.json. `selftest()` (run by night.py
selftest) fails when the quest's words, items or meadow names change and this rule no longer matches them.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WYN, IWAN = "Stablehand Wyn", "Ropemaker Iwan"
OAT_CAKE, HALTER, ROPE = 12802, 12307, 3003
COATS = {"dun": 1, "grulla": 2, "red dun": 3}                         # Wyn's words for the three herds
PONY = {1: "Dun Fell Pony", 2: "Grulla Fell Pony", 3: "Red Dun Fell Pony"}
MEADOWS = {"the near meadow": 1, "the far meadow": 2}
WYN_WORDS = ("first saddle", "yes")                                   # the {keywords} in his lines that start it
IWAN_WORDS = ("halter", "yes")
OFFER_WAIT = 55                                                       # "about a minute apart" (the game: 45 s at least)
TRIES = 14                                                            # (a herd that bolts costs two: there and back)


def herd_from(text):
    """(coat, meadow) from what Wyn or Iwan said ("gentle one of the dun Fell Ponies, grazing ... (the near meadow"),
    or None. The longest coat name first ("red dun" before "dun")."""
    coat = next((COATS[w] for w in sorted(COATS, key=len, reverse=True) if f"the {w} Fell Ponies" in text), None)
    meadow = next((MEADOWS[w] for w in MEADOWS if w in text), 1)
    return (coat, meadow) if coat else None


def pony_tile(st, coat):
    """The tile of the nearest pony of this coat on the screen, or None."""
    me = (st.get("x"), st.get("y"), st.get("z"))
    best = None
    for c in st.get("around", []):
        if c.get("name", "").lower() == PONY[coat].lower() and c.get("dz", 0) == 0:
            d = max(abs(c["dx"]), abs(c["dy"]))
            if best is None or d < best[0]:
                best = (d, (me[0] + c["dx"], me[1] + c["dy"], me[2]))
    return best[1] if best else None


def _count(st, item):
    return sum(n for i, n in (st or {}).get("bagIds", []) if i == item)


def gentled(t):
    """The quest log says the pony is on the halter (Journal, Quests tab, "Riding")."""
    st = t.play([{"do": "journaltab", "tab": "Quests", "name": "saddle_lead"}, {"do": "wait", "seconds": 1}], "the quest log (gentled?)")
    return any("lead your haltered pony home" in m.lower() for m in t.messages(st))


def lead_home(t, wyn):
    """Lead the haltered pony home by the roads: it follows a step every 0.4 s, slower than a walk, and slips its halter
    if left 14 tiles behind, so short hops with a pause after each; a monster on the way is fought (it spooks the pony
    to a stop). True when Wyn's yard is reached with the pony."""
    import party_play as PP
    st = t.st
    hops = PP.walk_steps((st["x"], st["y"], st["z"]), tuple(PP.beside(wyn)), fight=False)   # (no blows near ponies)
    boxed = 0
    for h in hops:
        before = (t.st.get("x"), t.st.get("y"))
        if boxed >= 3:
            # boxed in by grazing ponies (proof f2_stable, 2026-12-09: ten minutes against the rocks). Since NR15
            # (2026-12-21) they step aside within a second or two, so three hops without moving means the game's
            # give-way failed: report it, then strike one so its herd bolts clear, as a player would (never the led pony)
            if boxed == 3:
                t.wd.trouble(t, "stuck", "The First Saddle: grazing ponies did not make way on the road home (NR15)")
            h = dict(h, fight=True, herd=True)
        st = t.play([h, {"do": "wait", "seconds": 3, "noDefend": boxed < 3}], "leading the pony")
        boxed = boxed + 1 if (st.get("x"), st.get("y")) == before else 0
        text = " ".join(t.messages(st))
        if "slipped its halter" in text:
            t.wd.trouble(t, "no_progress", "The First Saddle: the pony slipped its halter on the way home")
            return False
        if "Home!" in text:
            break
    t.to_npc(wyn, f"to {WYN} with the pony")
    return True


def first_saddle(t, wp, npc_named):
    """Play the quest with tester t. Returns 'done', 'riding open?' notes as it goes; troubles go to the watchdog."""
    said = t.converse(WYN, list(WYN_WORDS))
    if not any("halter" in s.lower() for s in said):
        t.wd.trouble(t, "refused", f"{WYN} did not start The First Saddle")
        return "not started"
    iwan = npc_named(IWAN)
    if iwan:
        t.to_npc(iwan, f"to {IWAN}")
        t.play([{"do": "trade", "buy": [["rope", 1]]}, {"do": "wait", "seconds": 1}], "buy a rope")
    said = t.converse(IWAN, list(IWAN_WORDS), first=["halter"])
    # the game says the week's herd in a status line as the halter is handed over ("The First Saddle: gentle one of the
    # dun Fell Ponies, grazing ... (the near meadow, ...)"): every line of the conversation is read
    found = herd_from(" ".join(said + getattr(t, "heard_all", []) + t.messages()))
    if not found and any("halter" in s.lower() for s in said):
        # the game names the week's herd in the quest log ("Riding: ... gentle one of the dun Fell Ponies, grazing ...
        # (the near meadow, marked on your map)") and on the map, not in Iwan's words (proof f2_stable, 2026-12-09)
        st = t.play([{"do": "journaltab", "tab": "Quests", "name": "saddle_log"}, {"do": "wait", "seconds": 1}],
                    "the quest log (which herd)")
        found = herd_from(" ".join(m for m in t.messages(st) if m.startswith("journal: ")))
    if not found:
        t.wd.trouble(t, "refused", f"{IWAN} gave no halter, or nobody said which herd")
        return "no halter"
    coat, meadow = found
    offers = 0
    for _ in range(TRIES):
        point = wp().get(f"f2_pony_{coat}_{meadow}")
        if not point:
            t.wd.trouble(t, "stuck", f"no meadow f2_pony_{coat}_{meadow} on the map")
            return "no meadow"
        t.walk(point, fight=False, label=f"to the {PONY[coat]} meadow {meadow}")   # (a blow near the herd and it bolts)
        tile = pony_tile(t.st, coat)
        if not tile:
            t.play([{"do": "wait", "seconds": 10, "noDefend": True}], "waiting for the ponies")
            continue
        me = (t.st.get("x"), t.st.get("y"), t.st.get("z"))
        if max(abs(me[0] - tile[0]), abs(me[1] - tile[1])) > 1:   # the tile beside the pony on my side, never its own
            step_x = (me[0] > tile[0]) - (me[0] < tile[0])
            step_y = (me[1] > tile[1]) - (me[1] < tile[1])
            t.walk((tile[0] + step_x, tile[1] + step_y, tile[2]), fight=False, label="beside a pony")
        tile = pony_tile(t.st, coat) or tile
        cakes = _count(t.st, OAT_CAKE)
        st = t.play([{"do": "usewith", "id": OAT_CAKE, "at": list(tile), "creature": True, "name": PONY[coat],
                      "noDefend": True},
                     {"do": "wait", "seconds": 2, "noDefend": True}], "an oat cake")
        text = " ".join(t.messages(st))
        m = re.search(r"\((\d) of 3\)", text)
        took = _count(st, OAT_CAKE) < cakes       # the game took the cake (its "halter on" line went missing until NR15)
        if "halter on" in text or (not m and took and offers >= 2) or (not m and "bolts" not in text
                                                                         and "skittish" not in text and gentled(t)):
            # (NR14, 2026-12-09: the game took the third cake and put the halter on, but its line never reached the
            # client log; the quest log says so too: "lead your haltered pony home". NR15, 2026-12-21: fixed, the led
            # pony no longer hides its health; the fallbacks stay for older servers)
            t.note("The First Saddle: the pony is gentled, leading it home")
            break
        if m:
            offers = int(m.group(1))
            t.play([{"do": "wait", "seconds": OFFER_WAIT, "noDefend": True}], "standing by the pony")
        elif "bolts" in text or "skittish" in text:
            meadow = 3 - meadow
            t.note(f"The First Saddle: the herd bolted ({offers} offerings kept), on to meadow {meadow}")
    else:
        t.wd.trouble(t, "no_progress", f"The First Saddle: {offers} of 3 offerings after {TRIES} tries")
        return "not gentled"
    wyn = npc_named(WYN)
    if wyn and not lead_home(t, wyn):
        return "lost the pony"
    said = t.converse(WYN, ["saddle"], first=["saddle"])
    if any("saddled" in s.lower() for s in said):
        t.note("MILESTONE The First Saddle: Rider of the Downs (the mount key is not in the testers' hands yet: "
               "riding itself is checked by tools/loadtest.py review --only HL10)")
        return "done"
    t.wd.trouble(t, "refused", f"{WYN} did not saddle the pony")
    return "not saddled"


def selftest(text=None) -> bool:
    """The rule still matches the game: Wyn's lines offer its words, Iwan answers 'halter', the items and the meadows'
    names and points are the game's."""
    lib = text if text is not None else (ROOT / "server/data-spirebound/lib/spirebound/mounts.lua").read_text(encoding="utf-8")
    bad = []
    for w in ("{first saddle}", "{yes}", "{saddle}"):
        if w not in lib:
            bad.append(f"Wyn never offers {w}")
    if 'MsgContains(lower, "halter")' not in lib:
        bad.append("Ropemaker Iwan no longer answers 'halter'")
    for w in list(COATS) + list(MEADOWS):
        if f'"{w}"' not in lib:
            bad.append(f"the quest no longer names '{w}'")
    if "the %s Fell Ponies" not in lib or "(%d of %d)" not in lib or "halter on" not in lib or "bolts" not in lib:
        bad.append("the herd line, the offering count, the halter line or the bolt line changed")
    gm = (ROOT / "tools/gen_mounts.py").read_text(encoding="utf-8")
    if f"OAT_CAKE_ITEM = ({OAT_CAKE}," not in gm or f"HALTER_ITEM = ({HALTER}," not in gm:
        bad.append("the oat cake's or halter's item id changed (tools/gen_mounts.py)")
    herds = (ROOT / "maps/floor2_herds.py").read_text(encoding="utf-8")
    if 'f"f2_pony_{coat}_{meadow}"' not in herds:
        bad.append("the meadows' points are no longer f2_pony_<coat>_<meadow> (maps/floor2_herds.py)")
    if "gentle one of %s." not in lib:
        bad.append("the quest log no longer names the herd (M.journalLines 'gentle one of ...')")
    if herd_from("gentle one of the red dun Fell Ponies, grazing north of Highrest (the far meadow, marked") != (3, 2):
        bad.append("herd_from misreads Wyn's line")
    # the oat cake and the halter are used ON something (a pony): the game's item data must allow "use with" (2026-12-09:
    # the first oat cake was a cookie that could only be eaten, so no player could hold one out)
    try:
        import sys as _sys
        _sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "maps")]
        import appearances as _AP
        import wilds as _W
        found = _W.appearances_file(ROOT)
        if found:
            _AP.FLAG_FIELDS.setdefault(9, "multiuse")
            items = _AP.load(str(found))
            for iid, what in ((OAT_CAKE, "oat cake"), (HALTER, "halter")):
                if not items.get(iid, ({}, ""))[0].get("multiuse"):
                    bad.append(f"the {what} ({iid}) cannot be used on a pony (not a use-with item in the game's data)")
    except Exception as e:                      # no client files on this machine: the check is skipped, never failed
        print(f"nightrun saddle selftest: item flags not checked ({type(e).__name__})")
    if bad:
        print("nightrun saddle selftest: " + "; ".join(bad))
    return not bad
