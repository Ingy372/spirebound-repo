"""SH8: the night testers shop too (design docs/superpowers/specs/2026-12-08-spire-shop-catalogue-design.md section 4).

A tester standing in a town opens the Spire Shop window from the top bar, browses the outfits, previews one, tries it
on (five minutes, ended when it walks out of town), buys a look and a cheap trail with test coins, returns the trail
within the 72 hours, and hands a sealed token to another tester in the trade window, who opens it. Every step is the
window's own buttons or a player's chat command (`!shop return ...`): no test command, so it is fair play (design 6.4).

The shop is switched off until launch. It only opens on a night server started with SPIRE_SHOP_TEST=1
(tools/nightrun/sbnight.sh), whose test accounts get test coins (scripts/spirebound/dev_shoptest.lua); elsewhere the
window stays shut and these rounds log "the window is closed" and do nothing.

Called by tools/nightrun/head.py once per run for a tester in town, and `hand_token` once per run for two testers who
stand together (the head's party lap). Coverage: shop.lua, shop_window.lua in tools/nightrun/coverage.json.
`selftest()` (run by night.py selftest) fails when the window, the catalogue ids, the token or the client steps this rule
uses change and it no longer matches them.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOKEN = 6498                                 # the Spire token (lib/spirebound/shop.lua TOKEN_ITEM)
TRY_ON = "outfit_gilded_duelist"             # an outfit with a picture, sold in the outfits category
LOOK, TRAIL = "wings_raven", "trail_sparks"  # the cheapest wings (1,000) and a trail (400): what test coins buy
CATEGORY = "outfits"
GOLD = 3031                                  # the taker puts one gold coin on the trade table (the window needs both sides)
CLIENT_STEPS = ("shop", "myoutfit", "inboxtobag", "tradeoffer", "tradeaccept", "useitem")
EVIDENCE = re.compile(r"tries on outfit_|opened token|returned token|try-on of .+ ended \(town\)")


def browse_and_try(t):
    """Open the window, look through the outfits, preview and try one on (the tester stands in a town)."""
    st = t.play([{"do": "shop", "a": "open", "name": "shop_open"},
                 {"do": "shop", "a": "cat", "cat": CATEGORY, "name": "shop_outfits"},
                 {"do": "shop", "a": "preview", "id": TRY_ON, "name": "shop_preview"},
                 {"do": "shop", "a": "tryon", "id": TRY_ON, "name": "shop_tryon"},
                 {"do": "shop", "a": "close"}], "the Spire Shop: browse and try on")
    return [m for m in t.messages(st) if m.startswith("shop ")]


def after_town(t):
    """Once the tester has walked out of town: the try-on must be gone (its own look again)."""
    st = t.play([{"do": "myoutfit"}], "the Spire Shop: is the try-on over?")
    return [m for m in t.messages(st) if m.startswith("shop me")]


def buy_and_return(t):
    """Buy a look and a trail with test coins, then return the trail within its 72 hours (the payer, unopened)."""
    st = t.play([{"do": "shop", "a": "open"},
                 {"do": "shop", "a": "cat", "cat": "wings"},
                 {"do": "shop", "a": "buy", "id": LOOK, "name": "shop_buy_look"},
                 {"do": "shop", "a": "buy", "id": TRAIL, "name": "shop_buy_trail"},
                 {"do": "shop", "a": "close"},
                 {"do": "say", "text": "!shop return " + TRAIL},
                 {"do": "wait", "seconds": 2}], "the Spire Shop: buy, and return one")
    return t.messages(st)


def hand_token(giver, taker):
    """The giver hands its sealed token to the taker in the trade window; the taker opens it. Both stand together.
    Returns what each saw."""
    giver.play([{"do": "inboxtobag", "id": TOKEN}], "the Spire Shop: a token to the backpack")
    giver.send([{"do": "tradeoffer", "id": TOKEN, "to": taker.character},
                {"do": "tradeaccept", "with": taker.character, "timeout": 30}])
    taker.play([{"do": "tradeaccept", "offer": GOLD, "with": giver.character, "timeout": 30},
                {"do": "wait", "seconds": 2},
                {"do": "useitem", "id": TOKEN}], "the Spire Shop: take the token and open it")
    g = giver.wait(120)
    return giver.messages(g), taker.messages(taker.state)


def selftest(lua=None, autopilot=None) -> bool:
    """The rule still matches the game: the catalogue ids and the token it buys and trades, the window's requests and
    category, the return command, and the client steps it sends. A planted change must be caught."""
    lua = lua if lua is not None else (ROOT / "server/data-spirebound/lib/spirebound/shop.lua").read_text(encoding="utf-8")
    win = (ROOT / "server/data-spirebound/scripts/spirebound/shop_window.lua").read_text(encoding="utf-8")
    shop = (ROOT / "server/data-spirebound/scripts/spirebound/shop.lua").read_text(encoding="utf-8")
    ap = autopilot if autopilot is not None else (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    problems = []
    for e in ("gilded_duelist", "raven", "sparks"):
        if f'"{e}"' not in lua and f"outfit(\"{e}\"" not in lua and f'{{ "{e}"' not in lua:
            problems.append(f"the catalogue no longer has {e}")
    if not re.search(r"TOKEN_ITEM\s*=\s*%d\b" % TOKEN, lua):
        problems.append(f"the Spire token is no longer item {TOKEN}")
    if not re.search(r'id = "%s", name = "[^"]+", kinds = \{ outfit = true' % CATEGORY, lua):
        problems.append(f"the window has no '{CATEGORY}' category of outfits")
    if f"{TRY_ON} = {{" not in lua:
        problems.append(f"{TRY_ON} has no picture to try on")
    for a in ("tryon", "buy"):
        if f'a == "{a}"' not in win:
            problems.append(f"the window no longer answers '{a}'")
    if '"shopwin"' not in win or 'verb == "return"' not in shop:
        problems.append("the window's requests or !shop return changed")
    for step in CLIENT_STEPS:
        if f"function handlers.{step}(" not in ap:
            problems.append(f"the client has no '{step}' step")
    for p in problems:
        print("nightrun shopper selftest: " + p)
    return not problems


def selftest_planted() -> bool:
    ok = selftest()
    print("nightrun shopper selftest: planting a renamed token and a missing client step (both must be caught)...")
    lua = (ROOT / "server/data-spirebound/lib/spirebound/shop.lua").read_text(encoding="utf-8")
    ap = (ROOT / "client/modules/game_autopilot/autopilot.lua").read_text(encoding="utf-8")
    caught = not selftest(lua=lua.replace("TOKEN_ITEM = %d" % TOKEN, "TOKEN_ITEM = 1", 1))
    caught = caught and not selftest(autopilot=ap.replace("function handlers.tradeaccept(", "function handlers.tradeacc(", 1))
    if not caught:
        print("nightrun shopper selftest: a planted change was MISSED")
    print("nightrun shopper selftest:", "ok" if ok and caught else "FAILED")
    return ok and caught


if __name__ == "__main__":
    import sys
    sys.exit(0 if selftest_planted() else 1)
