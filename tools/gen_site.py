#!/usr/bin/env python3
"""Builds the public information website into website/public/ (plain HTML + one CSS file, no tracking,
no outside scripts). Pages are generated from DESIGN.md's rules, maps/floors.py and data/*.csv so the
site cannot drift from the game. Account creation, character pages and the Hall of Fame need a live
database. They are built here from a snapshot of the game's records (roadmap 7.1): the Hall of Fame,
the character pages, the Memorial, the Exile Ledger and who is online. Without a snapshot those pages say they
open with the server. Accounts and first characters are made on the sign-up page of tools/login_server.py;
the Join page explains it and links there.

Usage: python3 tools/gen_site.py            (writes website/public/: no player data, safe to commit)
       python3 tools/gen_site.py --snapshot snap.json [--signup-url URL] [--out DIR]
                                            (the live site with player data; default DIR .local/site, never committed)
       python3 tools/gen_site.py --check    (builds into temp folders, with and without the sample snapshot,
                                             and verifies links; used by tests)

Snapshot (JSON, every part optional):
  {"taken": unix time,
   "online": {"characters": 12, "people": 9},
   "floors": [{"floor": 1, "cleared_at": unix, "credit": ["Name", ...], "last_hit": "Name", "duration": seconds}],
   "characters": [{"name", "level", "vocation", "mode": 1 Normal / 2 Hardcore / 3 Death Game, "retired": bool,
                   "online": bool, "titles": [...], "created": unix}],     (sorted by experience, highest first)
   "memorial": [{"name", "level", "vocation", "cause", "time"}],
   "exiles": [{"name", "reason", "when": unix, "until": unix, or 0 for permanent}],
   "ascensions": [{"name", "weapon", "floor", "boss", "season", "at": unix}]}     (WA8, oldest first)
The fields match the server's own records (lib/spirebound/boards.lua, floors.lua, deathgame.lua).
"""
from __future__ import annotations

import csv
import datetime
import html
import json
import re
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def lua_number(rel, name):
    """A number the server's Lua sets (NAME = 20), so a page states the real rule (Floor 1 review gap 6)."""
    text = (ROOT / "server" / "data-spirebound" / rel).read_text(encoding="utf-8")
    m = re.search(r"(?<![A-Za-z_])" + re.escape(name) + r"\s*=\s*(\d+)", text)
    if not m:
        raise SystemExit(f"gen_site: {name} not found in {rel}")
    return int(m.group(1))


sys.path.insert(0, str(ROOT / "maps"))
from floors import FLOORS  # noqa: E402

SITE = "Spirebound"
FLOOR1 = dict(name="Hearthgate Plains", town="Hearthgate")

# The side menu: (group, [(page, label), ...]). Pages not built here (sign-up) are added when SIGNUP_URL is set.
MENU = [
    ("Play", [("index.html", "Home"), ("join.html", "Join the tower"), ("how-to-play.html", "How to play")]),
    ("The game", [("floors.html", "The tower"), ("vocations.html", "Vocations"), ("modes.html", "Difficulty"),
                  ("pvp.html", "PvP rules"), ("events.html", "Events")]),
    ("Community", [("hall-of-fame.html", "Hall of Fame"), ("characters.html", "Characters"), ("online.html", "Who is online"),
                   ("memorial.html", "Memorial"), ("exile-ledger.html", "Exile Ledger")]),
    ("Wiki", [("wiki/index.html", "Spirebound Wiki"), ("wiki/monsters.html", "Monsters"), ("wiki/items.html", "Items"),
              ("wiki/quests.html", "Quests"), ("wiki/spells.html", "Spells")]),
    ("Support", [("rules.html", "Rules"), ("terms.html", "Terms of service"), ("privacy.html", "Privacy")]),
]
NAV = [item for _g, items in MENU for item in items]

SNAP: dict | None = None      # the game's records for the live site (set by main); None = no player data
LAST_SNAP: dict | None = None # the latest live snapshot (tools/site_snapshot.py), for pages drawn on request
RENDER_LOCK = threading.RLock()  # the login service draws pages while its website refresh runs: one at a time
SIGNUP_URL = ""               # the sign-up page of tools/login_server.py, e.g. https://play.example/signup
MODES = {1: "Normal", 2: "Hardcore", 3: "Death Game"}
# The banner is reserved for the "money monsters" (Jay, 2026-11-25: "monsters that vets will look forward to running
# into once in the game. Bosses, the fire boar, and a few others that haven't been made yet"). Art names; each one
# walks across the banner as soon as its approved art is in website/public/img (tools/site_art.py). The "fire boar" is
# the red-crested boar (Jay: "It might be named frenzied boar or just regular boar with the red on top"); since
# 2026-11-26 that boar is the elite Old Bristleback (old_bristleback) and the common Bristle Boar wears quills.
# Not made yet: the floor bosses and the other money monsters in ART_REQUESTS.md Batch 11.
SHOWCASE = ["azhrakkar", "old_bristleback", "alpha", "gate_hound", "axe_lord", "underkeeper", "old_tusk", "moonhowl",
            "hollowfang", "briar_mother", "twin_fang_warden", "vault_wraith",
            "goldback_toad", "pale_stag", "paymaster"]   # AD4 rare roamers (approved 2026-11-27)
IMG = ROOT / "website" / "public" / "img"


def parade() -> list[str]:
    return [n for n in SHOWCASE if (IMG / f"walk_{n}.png").exists()]

CSS = """
:root{--night:#07060a;--stone:#15120f;--panel:#1d1813;--panel2:#241e17;--edge:#5c4625;--gold:#e9c36a;--gold2:#ffdf8f;
--ember:#ff8a3d;--spire:#63d8ef;--fg:#e9e2d0;--mute:#a99f88;--row:#201a14;--row2:#2a2219;--danger:#e0533d}
*{box-sizing:border-box}
html{background:var(--night)}
body{margin:0;color:var(--fg);font:15px/1.6 "Segoe UI",Tahoma,Verdana,sans-serif;
background:radial-gradient(ellipse at 50% -10%,#2a2140 0,#120e1b 45%,var(--night) 75%) fixed,var(--night)}
body:before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.5;
background-image:radial-gradient(1px 1px at 12% 18%,#fff8 50%,#0000 51%),radial-gradient(1px 1px at 72% 9%,#fff7 50%,#0000 51%),
radial-gradient(1.5px 1.5px at 38% 30%,#fffa 50%,#0000 51%),radial-gradient(1px 1px at 88% 34%,#fff6 50%,#0000 51%),
radial-gradient(1px 1px at 55% 14%,#fff6 50%,#0000 51%),radial-gradient(1.5px 1.5px at 22% 40%,#fff5 50%,#0000 51%)}
a{color:var(--gold);text-decoration:none}a:hover{color:var(--gold2);text-decoration:underline}
h1,h2,h3,.logo,.box-title,.btn,.menu-group{font-family:"Trajan Pro","Cinzel","Palatino Linotype","Book Antiqua",Palatino,Georgia,serif}
.wrap{max-width:1180px;margin:0 auto;padding:0 16px}
/* banner */
.banner{position:relative;height:290px;overflow:hidden;border-bottom:3px solid var(--edge);
background:linear-gradient(180deg,#0000 55%,#0b0907 100%),radial-gradient(ellipse at 50% 120%,#3a2a12 0,#0000 60%)}
.banner .tower{position:absolute;right:9%;bottom:10px;height:270px;opacity:.95;filter:drop-shadow(0 0 18px #63d8ef55)}
.banner .tower.far{right:auto;left:7%;height:170px;opacity:.45;filter:drop-shadow(0 0 10px #63d8ef33) blur(.5px)}
.banner .inner{position:relative;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding-bottom:90px}
.logo{display:inline-block;font-size:clamp(2.2rem,7vw,4.4rem);font-weight:700;letter-spacing:.12em;line-height:1;color:var(--gold2);
background:linear-gradient(180deg,#fff3c4 0,#f2c75e 45%,#b9822a 55%,#f7d77f 100%);-webkit-background-clip:text;background-clip:text;
-webkit-text-fill-color:transparent;filter:drop-shadow(0 3px 0 #3b2709) drop-shadow(0 0 14px #ffb54a66)}
.logo:hover{text-decoration:none}
.tagline{margin-top:10px;color:#f4e6c2;font-size:1.05rem;letter-spacing:.06em;text-shadow:0 2px 4px #000}
.parade{position:absolute;left:0;right:0;bottom:10px;height:64px;pointer-events:none;overflow:hidden}
.parade img{position:absolute;bottom:0;left:-70px;width:64px;height:64px;animation:walk linear infinite;filter:drop-shadow(0 3px 2px #000c)}
@keyframes walk{from{left:-70px}to{left:100%}}
.ground{position:absolute;left:0;right:0;bottom:0;height:12px;background:linear-gradient(180deg,#3d2e18,#1a130b)}
/* top bar */
.topbar{background:linear-gradient(180deg,#2b2117,#1a140e);border-bottom:1px solid #000;box-shadow:0 2px 0 #3d2f1a inset}
.topbar .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-top:8px;padding-bottom:8px;flex-wrap:wrap}
.topbar .links{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:.92rem}
.topbar .links a{color:var(--fg)}.topbar .links a:hover,.topbar .links a.here{color:var(--gold2)}
/* buttons */
.btn{display:inline-block;padding:10px 26px;border-radius:6px;font-weight:700;letter-spacing:.08em;color:#2a1604!important;
background:linear-gradient(180deg,#ffe29a,#f0ad3c 50%,#c9741d);border:1px solid #6b3a0a;box-shadow:0 0 0 2px #00000080,0 0 18px #ff9a3c55,inset 0 1px 0 #fff6;
text-shadow:0 1px 0 #ffe9b0;text-decoration:none!important}
.btn:hover{filter:brightness(1.1)}
.btn.small{padding:6px 16px;font-size:.85rem}
/* three columns */
.layout{display:grid;grid-template-columns:210px minmax(0,1fr) 240px;gap:18px;padding-top:20px;padding-bottom:40px}
.box{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--edge);border-radius:6px;
box-shadow:0 0 0 1px #000,0 8px 24px #0009,inset 0 1px 0 #ffffff10;margin-bottom:18px;overflow:hidden}
.box-title{position:relative;padding:9px 14px;font-size:1.02rem;font-weight:700;letter-spacing:.08em;color:var(--gold2);
background:linear-gradient(180deg,#4a3519,#2b1f10);border-bottom:1px solid #000;text-shadow:0 2px 2px #000}
.box-title:after{content:"";position:absolute;left:10px;right:10px;bottom:-1px;height:1px;background:linear-gradient(90deg,#0000,var(--gold),#0000)}
.box-body{padding:14px 18px}
.box-body>:first-child{margin-top:0}
main .box-title{font-size:1.25rem;padding:12px 18px}
.menu-group{color:var(--gold);font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;padding:10px 14px 4px;border-top:1px solid #0006}
.menu-group:first-child{border-top:0}
.menu a{display:block;padding:5px 14px 5px 26px;color:var(--fg);position:relative;font-size:.95rem}
.menu a:before{content:"";position:absolute;left:12px;top:50%;width:6px;height:6px;margin-top:-3px;transform:rotate(45deg);background:#6d5530}
.menu a:hover,.menu a.here{background:#ffffff0d;color:var(--gold2);text-decoration:none}
.menu a.here:before,.menu a:hover:before{background:var(--ember);box-shadow:0 0 6px var(--ember)}
.status-line{display:flex;justify-content:space-between;padding:3px 0;border-bottom:1px dashed #ffffff14}
.status-line b{color:var(--gold2)}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;background:#777}
.dot.on{background:#53e07a;box-shadow:0 0 8px #53e07a}.dot.soon{background:var(--ember);box-shadow:0 0 8px var(--ember)}
.mini{list-style:none;margin:0;padding:0;counter-reset:n}
.mini li{counter-increment:n;display:flex;gap:8px;padding:3px 0;border-bottom:1px dashed #ffffff12}
.mini li:before{content:counter(n);color:var(--ember);font-weight:700;min-width:1.2em}
.mini span{margin-left:auto;color:var(--mute)}
.floorbar{height:12px;border-radius:6px;background:#0008;border:1px solid #000;overflow:hidden;margin:6px 0}
.floorbar i{display:block;height:100%;background:linear-gradient(90deg,var(--spire),#b18cff);box-shadow:0 0 10px var(--spire)}
/* content */
h2{color:var(--gold2);font-size:1.3rem;margin:1.5em 0 .5em;padding-bottom:4px;border-bottom:1px solid #5c462566}
h3{color:var(--gold);margin:1.2em 0 .3em}
p,li{max-width:75ch}
ul li::marker{color:var(--ember)}
b{color:#fff4d6}
.card{background:#0000004d;border:1px solid #5c462588;border-left:3px solid var(--ember);border-radius:4px;padding:10px 14px;margin:12px 0}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:.93rem;border:1px solid #000}
th,td{padding:6px 10px;text-align:left;vertical-align:top;border-bottom:1px solid #0007}
th{background:linear-gradient(180deg,#4a3519,#30230f);color:var(--gold2);font-family:Georgia,serif;letter-spacing:.03em}
tr:nth-child(odd) td{background:var(--row)}tr:nth-child(even) td{background:var(--row2)}
tr:hover td{background:#3a2e1d}
.scroll{overflow-x:auto}
.stat{display:flex;flex-wrap:wrap;gap:12px}.stat .card{flex:1 1 180px;margin:0;text-align:center}
.stat b{font-size:2rem;display:block;color:var(--gold2);font-family:Georgia,serif}
.pill{display:inline-block;padding:1px 10px;border-radius:99px;border:1px solid var(--edge);background:#0006;font-size:.8rem;color:var(--gold)}
.hero .lead{font-size:1.12rem;margin-top:0}
.stage{display:flex;justify-content:center;flex-wrap:wrap;gap:0 10px;margin:4px 0 0;padding:0 0 6px;
background:radial-gradient(ellipse at 50% 92%,#ff8a3d33 0,#0000 60%);border-bottom:1px solid #5c462566}
.stage figure{margin:0 10px;text-align:center}.stage img{width:64px;height:64px;display:block;margin:6px auto 0}
.stage figcaption{font-family:Georgia,serif;color:var(--gold2);font-size:.95rem}
.features{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin:14px 0}
.feature{display:flex;gap:10px;align-items:flex-start;background:#0000004d;border:1px solid #5c462566;border-radius:6px;padding:10px}
.feature img{width:64px;height:64px;flex:none;margin:-6px 0 -6px -6px}
.feature b{display:block;color:var(--gold2);font-family:Georgia,serif;font-size:1.02rem}
.voc{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;margin:14px 0}
.voc div{text-align:center;background:#0000004d;border:1px solid #5c462566;border-radius:6px;padding:8px 10px 12px}
.voc img{width:64px;height:64px;margin:4px 0 0}
.voc b{display:block;color:var(--gold2);font-family:Georgia,serif;font-size:1.15rem}
.voc a{display:block;text-align:center;background:#0000004d;border:1px solid #5c462566;border-radius:6px;padding:8px 10px 12px;text-decoration:none;color:inherit}
.voc a:hover{border-color:var(--gold2)}
.voc-h{display:flex;align-items:center;gap:10px;margin-top:34px;border-top:1px solid #5c462566;padding-top:18px}
.voc-h img{width:48px;height:48px}
.tree{margin:10px 0 16px}
.tnode{background:#0000004d;border:1px solid #5c462599;border-radius:6px;padding:8px 10px}
.tnode b{display:block;color:var(--gold2);font-family:Georgia,serif;font-size:1.05rem}
.tnode span{font-size:.82rem;opacity:.75;text-transform:uppercase;letter-spacing:.04em}
.tnode p{margin:4px 0 0;font-size:.9rem}
.tnode.root{max-width:340px;margin:0 auto;text-align:center;border-color:var(--gold2)}
.tpaths{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:22px;position:relative}
.tpaths:before{content:"";position:absolute;top:-22px;left:50%;height:11px;border-left:2px solid #5c4625}
.tpaths:after{content:"";position:absolute;top:-11px;left:25%;right:25%;height:11px;border:2px solid #5c4625;border-bottom:0}
.tpath{display:flex;flex-direction:column;gap:10px;min-width:0}
.tfinals{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;padding-top:10px;border-top:2px solid #5c4625}
.tnode.final{background:#00000026}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 12px}
.chip{background:#0000004d;border:1px solid #5c462566;border-radius:4px;padding:2px 8px 2px 2px;font-size:.88rem}
.chip i{display:inline-block;min-width:26px;text-align:center;font-style:normal;background:#5c462599;border-radius:3px;margin-right:6px;padding:0 5px;color:var(--gold2)}
.chip.gold{border-color:var(--gold2)}
@media(max-width:700px){.tpaths{grid-template-columns:1fr}.tpaths:before,.tpaths:after{display:none}}
/* forms (sign-up pages) */
.form label{display:block;margin:0 0 12px;color:var(--mute);font-size:.92rem}
.form input[type=text],.form input[type=email],.form input[type=password],.form input:not([type]){display:block;width:100%;margin-top:4px;padding:9px 10px;
border-radius:4px;border:1px solid var(--edge);background:#0c0a08;color:var(--fg);font-size:1rem}
.form input:focus{outline:2px solid var(--ember);outline-offset:0}
.form .choice{display:inline-flex;align-items:center;gap:6px;margin-right:16px;color:var(--fg)}
.msg{padding:10px 14px;background:#00000066;border:1px solid var(--edge);border-left:4px solid var(--ember);border-radius:4px}
footer{border-top:3px solid var(--edge);background:#0b0907;color:var(--mute);font-size:.85rem;padding:18px 0;text-align:center}
@media (max-width:980px){.layout{grid-template-columns:1fr}.layout main{order:1}.layout .side{order:2;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:0 18px}
.layout .side-left{order:3}.banner{height:240px}.banner .tower{right:50%;transform:translateX(50%);height:220px;opacity:.35}.banner .tower.far{display:none}
.banner .inner{padding-bottom:70px}}
@media (max-width:560px){.topbar .btn{display:none}}
@media (max-width:700px){.box,.box-body,.box-title{max-width:100%;box-sizing:border-box}.box-body table{display:block;max-width:100%;overflow-x:auto}main,.layout{min-width:0;max-width:100%}p,li,td{overflow-wrap:anywhere}img{max-width:100%;height:auto}.btn{white-space:normal}}
"""

# Our own tower, drawn here (no borrowed art): stacked tiers narrowing upwards, glowing windows, a crystal at the top.
TOWER_SVG = """<svg class="tower" viewBox="0 0 220 260" aria-hidden="true"><defs>
<linearGradient id="st" x1="0" x2="1"><stop offset="0" stop-color="#2b2433"/><stop offset=".5" stop-color="#4a3f57"/><stop offset="1" stop-color="#1c1724"/></linearGradient>
<radialGradient id="gl"><stop offset="0" stop-color="#bff6ff"/><stop offset=".4" stop-color="#63d8ef"/><stop offset="1" stop-color="#63d8ef" stop-opacity="0"/></radialGradient></defs>
<circle cx="110" cy="26" r="34" fill="url(#gl)" opacity=".8"/>
<path d="M104 8 L110 0 L116 8 L113 30 L107 30 Z" fill="#9ff0ff"/>
<path d="M60 260 L66 200 L154 200 L160 260 Z M70 200 L76 150 L144 150 L150 200 Z M80 150 L85 105 L135 105 L140 150 Z M89 105 L93 66 L127 66 L131 105 Z M96 66 L99 34 L121 34 L124 66 Z" fill="url(#st)" stroke="#0a0810" stroke-width="2"/>
<path d="M62 200 H158 M72 150 H148 M82 105 H138 M91 66 H129" stroke="#8a7650" stroke-width="3"/>
<g fill="#ffb54a"><rect x="86" y="220" width="8" height="14" rx="4"/><rect x="126" y="220" width="8" height="14" rx="4"/><rect x="106" y="230" width="8" height="30" rx="4" fill="#2a1b08" stroke="#ffb54a"/>
<rect x="92" y="170" width="7" height="12" rx="3.5"/><rect x="121" y="170" width="7" height="12" rx="3.5"/><rect x="106" y="120" width="8" height="13" rx="4"/>
<rect x="107" y="80" width="6" height="10" rx="3" fill="#9ff0ff"/><rect x="107" y="42" width="6" height="10" rx="3" fill="#9ff0ff"/></g></svg>"""


def e(s) -> str:
    return html.escape(str(s))


def side_status() -> str:
    """The right-hand boxes: server status, how far the tower is open, the top climbers, a join button."""
    snap = SNAP
    if snap is None:
        status = ('<div class="status-line"><span><i class="dot soon"></i>Server</span><b>Opening soon</b></div>'
                  '<div class="status-line"><span>Floors</span><b>10</b></div>'
                  '<div class="status-line"><span>Start</span><b>Floor 1</b></div>')
        opened = 1
        top = '<p style="margin:0;color:var(--mute)">The race to the top starts on opening day.</p>'
    else:
        o = snap.get("online", {})
        status = (f'<div class="status-line"><span><i class="dot on"></i>Online</span><b>{e(o.get("characters", 0))}</b></div>'
                  f'<div class="status-line"><span>Real people</span><b>{e(o.get("people", 0))}</b></div>'
                  f'<div class="status-line"><span>Climbers</span><b>{len(snap.get("characters", []))}</b></div>')
        opened = 1 + len([f for f in snap.get("floors", []) if f.get("cleared_at")])
        chars = snap.get("characters", [])[:5]
        top = ('<ol class="mini">' + "".join(f'<li>{char_link(c["name"]).html}<span>{e(c.get("level", 0))}</span></li>' for c in chars)
               + "</ol>" + '<p style="margin:8px 0 0"><a href="hall-of-fame.html">Hall of Fame &raquo;</a></p>') if chars else \
            '<p style="margin:0;color:var(--mute)">Nobody yet. Be the first.</p>'
    opened = min(opened, 10)
    return (f'<div class="box"><div class="box-title">Server</div><div class="box-body">{status}</div></div>'
            f'<div class="box"><div class="box-title">The tower</div><div class="box-body"><div class="status-line"><span>Floors open</span>'
            f'<b>{opened} / 10</b></div><div class="floorbar"><i style="width:{opened * 10}%"></i></div>'
            '<p style="margin:6px 0 0;font-size:.88rem;color:var(--mute)">Beat a floor boss first and the next floor opens for everyone.</p></div></div>'
            f'<div class="box"><div class="box-title">Top climbers</div><div class="box-body">{top}</div></div>'
            '<div class="box"><div class="box-title">Join the climb</div><div class="box-body" style="text-align:center">'
            '<img src="img/walk_vesper.png" alt="" width="64" height="64" style="margin:2px 0 -4px">'
            '<p style="margin:8px 0 12px">Free to play. Never pay-to-win.</p><a class="btn" href="join.html">Play now</a></div></div>')


def page(name: str, title: str, body: str) -> str:
    groups = []
    for group, items in MENU:
        links = "".join(f'<a href="{href}"{" class=here" if href == name else ""}>{e(label)}</a>' for href, label in items)
        if group == "Play" and SIGNUP_URL:
            links += (f'<a href="{e(SIGNUP_URL)}">Create account</a><a href="{e(newchar_url())}">New character</a>'
                      f'<a href="{e(security_url())}">Account security</a>')
        groups.append(f'<div class="menu-group">{e(group)}</div>{links}')
    top = "".join(f'<a href="{h}"{" class=here" if h == name else ""}>{e(l)}</a>' for h, l in
                  [("index.html", "Home"), ("floors.html", "The tower"), ("hall-of-fame.html", "Hall of Fame"),
                   ("online.html", "Who is online"), ("rules.html", "Rules")])
    # the money monsters, evenly spaced along the road, each at a slightly different pace
    walkers = "".join(f'<img src="img/walk_{n}.png" alt="" style="animation-duration:{d}s;animation-delay:-{d * i / len(shown):.1f}s">'
                      for shown in [parade()] for i, n in enumerate(shown) for d in [52 + (i % 3) * 4])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} - {SITE}</title><link rel="stylesheet" href="style.css"></head>
<body>
<header class="banner">{TOWER_SVG.replace('class="tower"', 'class="tower far"')}{TOWER_SVG}<div class="inner"><a class="logo" href="index.html">SPIREBOUND</a>
<div class="tagline">Climb the tower. Open each floor for everyone.</div></div>
<div class="parade">{walkers}</div><div class="ground"></div></header>
<div class="topbar"><div class="wrap"><nav class="links">{top}</nav><a class="btn small" href="join.html">Play now</a></div></div>
<div class="wrap layout">
<aside class="side-left"><div class="box menu"><div class="box-title">Menu</div>{"".join(groups)}<div style="height:8px"></div></div></aside>
<main><section class="box"><div class="box-title">{e(title)}</div><div class="box-body">
{body}
</div></section></main>
<aside class="side">{side_status()}</aside>
</div>
<footer><div class="wrap">{SITE} is a fan-made, non-commercial Open Tibia project. Never pay-to-win.
The creatures on this site are our own art. This site is rebuilt from the game's own data.</div></footer></body></html>
"""


def shell(title: str, body: str, here: str = "", signup_url: str = "/signup") -> str:
    """A page in the website's frame for the login service's own pages (sign-up, another character), drawn on request
    with the latest live snapshot in the side boxes."""
    global SNAP, SIGNUP_URL
    with RENDER_LOCK:
        old = SNAP, SIGNUP_URL
        SNAP, SIGNUP_URL = LAST_SNAP, signup_url
        try:
            return page(here, title, body)
        finally:
            SNAP, SIGNUP_URL = old


class Raw:
    """A table cell that is already HTML (a link built here), so it is not escaped again."""
    def __init__(self, html_text: str):
        self.html = html_text


def table(head: list[str], rows: list[list]) -> str:
    th = "<tr>" + "".join(f"<th>{e(h)}</th>" for h in head) + "</tr>" if head else ""
    tr = "".join("<tr>" + "".join(f"<td>{c.html if isinstance(c, Raw) else e(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="scroll"><table>{th}{tr}</table></div>'


def csv_rows(name: str) -> list[dict]:
    with open(ROOT / "data" / name, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- pages

def home() -> str:
    feats = [
        ("ram", "One shared tower", "Floors open for everyone, with a server-wide announcement when a boss falls."),
        ("alpha", "PvP with teeth, not bullying", "Newbie and level-range protection, outnumbered shields, bounties and harsh red skulls."),
        ("shardling", "Exploration pays", "Secrets hidden on every floor, bought by the Info Broker."),
        ("mole", "Houses do things", "Portals, trophy halls, training rooms and ponds."),
        ("sproutling", "Never pay-to-win", "The best gear and spells come only from playing."),
        ("thornsnap", "Choose your risk", "Normal (a death below level 30 costs nothing), Hardcore, or Death Game, where dying retires the character."),
    ]
    tiles = "".join(f'<div class="feature"><img src="img/stand_{s}.png" alt=""><div><b>{e(t)}</b>{e(d)}</div></div>' for s, t, d in feats)
    return f"""
<div class="hero"><div>
<p class="lead">An Open Tibia server shaped like a floating tower. Everyone starts on <b>Floor 1</b>.
Each floor ends in a labyrinth and a boss. The first time anyone beats a floor boss, the next floor opens
<b>for the whole server</b>.</p>
<p><a class="btn" href="join.html">Start climbing</a> &nbsp; <a href="how-to-play.html">How to play &raquo;</a></p></div></div>
<h2>Four vocations</h2>
<div class="stage">{"".join(f'<figure><img src="img/walk_{v}.png" alt=""><figcaption>{v.title()}</figcaption></figure>' for v in ("vanguard", "ranger", "arcanist", "mystic"))}</div>
<h2>What makes it different</h2>
<div class="features">{tiles}</div>
<h2>Seasons</h2>
<p>Each season the tower resets with remixed bosses and secrets. Titles and cosmetics you earn stay on your account forever.</p>
"""


def how_to_play() -> str:
    return """
<h2>Getting started</h2>
<ol>
<li>Create an account on this site (opens with the server).</li>
<li>Download the Spirebound client. It is the only allowed client; the cavebot and helpers are built in.</li>
<li>Make a character and pick a vocation and difficulty. You can move <i>down</i> a difficulty later, never up.</li>
<li>You start in Hearthgate. Talk to the people there: every quest says what to do next.</li>
</ol>
<h2>Useful commands</h2>
""" + table(["Say", "What it does"], [
        ["J (key)", "Open the Journal: secrets, fishing log, quests, hunting task, top climbers, Memorial"],
        ["!language en / pt / es", "Switch language (English, Portugu&ecirc;s, Espa&ntilde;ol)".replace("&ecirc;", "ê").replace("&ntilde;", "ñ")],
        ["!path", "Your Season Path: daily and weekly goals for cosmetic rewards"],
        ["!top  /  !memorial", "Leaderboards and the Death Game Memorial"],
        ["!arena join  /  !siege join", "Sign up for Arena events and the weekly Spire Siege"],
        ["!lfg", "Looking-for-guild flag and party finder"],
        ["!buyhouse", "Buy a house at its door"],
    ]) + """
<h2>Weapons and spells</h2>
<p>Attack a monster and your weapon strikes by itself. Every class also learns about twenty spells of its own, on the action
bar at the bottom of the screen: attacks, heals and support. Spells unlock automatically as you level; no trainer, no gold.</p>
<h2>Fishing, secrets and hunting tasks</h2>
<p>Fish every floor for rare catches and a log to complete. Find hidden secrets and sell what you know to the Info Broker
in Hearthgate. Take daily hunting tasks from Taskmaster Rhen. There is no level cap.</p>
"""


def floors() -> str:
    out = ["<p>Ten floors at launch. Level bands are hunting targets, not doors. Floor 1 is open at the start; every other "
           "floor opens when the server beats the floor boss before it.</p>"]
    sys.path.insert(0, str(ROOT / "maps"))
    from floor1_plan import CAMPS
    f1 = sorted({mon for c in CAMPS for mon, _g, _s in c["mix"]})
    # a floor not shown here is not named at all (Jay, 2026-12-23, of Floor 2: "Yes it should be hidden until it's
    # unlocked"): data/wiki_secrets.json "released_floors", the wiki's own list; the wiki shows a signed-in reader
    # every floor their characters have reached (tools/login_server.py)
    released = set(json.loads((ROOT / "data" / "wiki_secrets.json").read_text(encoding="utf8")).get("released_floors", [1]))
    rows = [[1, FLOOR1["name"], FLOOR1["town"], "1-35", ", ".join(f1[:8]), "Axe-Lord of the Stair"]]
    for n, f in sorted(FLOORS.items()):
        if n not in released:
            continue
        band = f"{f['band'][0]}-{f['band'][1]}"
        hunt = list(f["camp"]) + [f["elite"], f["apex"]]
        rows.append([n, f["name"], f["town"], band, ", ".join(hunt), f"{f['floor_boss']} (field boss: {f['field_boss']})"])
    out.append(table(["Floor", "Name", "Town", "Level band", "Hunting grounds", "Bosses"], rows))
    if any(n not in released for n in FLOORS):
        sign = f'<a href="{e(signin_url())}">Sign in</a>' if signin_url() else "Sign in on the website"
        out.append(f'<p><b>Climb to see more.</b> The floors above stay hidden until you reach them. {sign} '
                   'and the <a href="wiki/index.html">wiki</a> shows every floor your characters have reached.</p>')
    fish = [[n, ", ".join(f["fish"])] for n, f in sorted(FLOORS.items()) if n in released]
    if fish:
        out.append("<h2>Fish by floor</h2>")
        out.append(table(["Floor", "Fish to catch"], fish))
    out.append("<h2>Secrets</h2>")
    with open(ROOT / "tools" / "secrets_src.csv", encoding="utf8", newline="") as fh:
        sec = list(csv.DictReader(fh))
    by_floor: dict[str, int] = {}
    for s in sec:
        if int(s["floor"]) in released:
            by_floor[s["floor"]] = by_floor.get(s["floor"], 0) + 1
    out.append("<p>Secrets are not listed here: finding them is the game. Your in-game Journal shows hints for the ones you have not found.</p>")
    out.append(table(["Floor", "Secrets hidden"], [[k, v] for k, v in sorted(by_floor.items(), key=lambda kv: int(kv[0]))]))
    return "\n".join(out)


VOCS = [  # (id in the game's data, key, like Tibia's, weapons, role, promotion, weapon kinds)
    (4, "vanguard", "Knight", "Sword, axe or club, with a shield or a second blade", "Tank, front line", "Blade Warden", ["sword", "axe", "club"]),
    (3, "ranger", "Paladin", "Bow, crossbow or thrown spear", "Ranged damage, some healing", "Far Warden", ["bow", "crossbow", "spear"]),
    (1, "arcanist", "Sorcerer", "Wand", "Area damage, big flashy spells", "High Arcanist", ["wand"]),
    (2, "mystic", "Druid", "Rod", "Healer, support, nature damage", "Elder Mystic", ["rod"]),
]


def vocations() -> str:
    """The four classes and what each works towards: promotion, the style tree (mastery, path, final style), the spells
    by level. Everything is read from the game's own data (Jay, 2026-12-11: "we need to add the
    vocation system so players can have an understanding of what they are working towards")."""
    sys.path.insert(0, str(ROOT / "tools"))
    import lua_data as L
    lib = ROOT / "server" / "data-spirebound" / "lib" / "spirebound"

    def tab(file, marker, env=None):
        return L.table_after((lib / file).read_text(encoding="utf-8"), marker, env)
    styles = tab("gear_data.lua", "SpireGearData.style =")
    spells = [s for s in L.array(tab("spells.lua", "SpireSpells.list =", {"A": 1, "M": 2, "R": 3, "V": 4})) if isinstance(s, dict) and not s.get("retired")]     # (SP2: folded spells keep a row for their ids only)
    promo = lua_number("lib/spirebound/facts.lua", "PROMOTION_LEVEL")

    def cost(x):
        c = str(x.get("cost", ""))
        return "" if c.startswith("nothing") else f'<i>Price: {e(c)}.</i>'

    def node(x, cls):
        return (f'<div class="tnode {cls}"><b>{e(x["name"])}</b><span>{e(x.get("role", ""))}</span>'
                f'<p>{e(str(x.get("gain", ""))[:1].upper() + str(x.get("gain", ""))[1:])}. {cost(x)}</p></div>')

    import gen_gear as G                                         # AR3: each class's weapon ladder on Floor 1
    ladder = G.ladder_rows()

    def rungs(vid):
        """The class's Floor 1 weapons by level: name, kind and the kind of source (no monster is named here; the
        wiki's ladder page has the details)."""
        rows = []
        for r in sorted((r for r in ladder if vid in r["classes"] and r["floor"] == 1 and r["kind"] not in ("helmet", "body", "legs", "boots", "shield", "spellbook") and not r["usedUp"]),
                        key=lambda r: (r["level"], r["name"])):
            src = ("your class's own" if r["own"] else
                   "shop" if r["where"].startswith("Sold") else "monster drop")
            two = "two-handed " if r["hands"] == 2 and r["kind"] in ("sword", "axe", "club") else ""
            rows.append(f'<span class="chip"><i>{r["level"]}</i>{e(r["name"])} <small>({two}{e(r["kind"])}, {src})</small></span>')
        return "".join(rows)

    cards = "".join(f'<a href="#{k}"><img src="img/walk_{k}.png" alt=""><b>{k.title()}</b>{e(role)}</a>'
                    for _, k, _, _, role, _, _ in VOCS)
    out = [f'<div class="voc">{cards}</div>',
           "<p>Four classes, familiar to anyone who has played Tibia. You pick one from Registrar Maelis in your first ten "
           "minutes. From there every class grows in three ways at once, and this page shows where each one leads.</p>",
           "<h2>What you work towards</h2>",
           table(["", "How you earn it", "What it gives"], [
               ["Levels and spells", "Experience, as in Tibia", "A new spell every few levels, learned by itself, no gold and no trainer"],
               ["Promotion", f"Level {promo}, at the Ascendancy", "A new title and faster health and mana regeneration"],
               ["Style tree", "Every monster you kill fills it, on top of your level",
                "Mastery 1 to 10 in your class, then a path (one of two), then a final style (one of two): three stages of ten levels, each a little stronger, with a new spell at level 10 of each stage"],
           ]),
           "<p><b>Choosing a path.</b> The first choice comes when you arrive on Floor 2. Your class trainer lets you try both "
           "paths in a sealed Path Trial first, so nobody picks blind. The second choice, your final style, opens when your "
           "path reaches level 10. Type <code>!style</code> in the game to see where you stand and what comes next.</p>"]
    for vid, key, like, weapons, role, promoted, fams in VOCS:
        st = styles.get(vid) or {}
        paths = [p for p in L.array(st.get("paths")) if isinstance(p, dict)]
        tree = f'<div class="tree"><div class="tnode root"><b>{e(st.get("name", key.title() + " Mastery"))}</b><span>levels 1 to 10</span><p>A little more damage at every level.</p></div><div class="tpaths">'
        for p in paths:
            finals = "".join(node(f, "final") for f in L.array(p.get("finals")) if isinstance(f, dict))
            tree += f'<div class="tpath">{node(p, "path")}<div class="tfinals">{finals}</div></div>'
        tree += "</div></div>"
        mine = [s for s in spells if isinstance(s.get("voc"), list) and vid in s["voc"]]
        by_level = sorted([s for s in mine if not s.get("style") and not s.get("lostArt") and isinstance(s.get("level"), (int, float))],
                          key=lambda s: s["level"])
        chips = "".join(f'<span class="chip"><i>{int(s["level"])}</i>{e(s["name"])}</span>' for s in by_level)
        stage = {1: "Mastery 10", 2: "Path 10", 3: "Final style 10"}
        earned = "".join(f'<span class="chip gold"><i>{stage[s["style"]]}</i>{e(s["name"])}</span>'
                         for s in sorted([s for s in mine if s.get("style") in stage], key=lambda s: s["style"]))
        lost = [s["name"] for s in mine if s.get("lostArt")]
        out.append(
            f'<h2 id="{key}" class="voc-h"><img src="img/walk_{key}.png" alt="">{key.title()}</h2>'
            f"<p><b>{e(role)}.</b> Like Tibia's {like.lower()}. Weapons: {e(weapons.lower())}. "
            f"Promotion at level {promo}: <b>{e(promoted)}</b>.</p>"
            f"<h3>Style tree</h3>{tree}"
            f"<h3>Spells by level</h3><div class=\"chips\">{chips}</div>"
            + (f'<p>Earned in the style tree:</p><div class="chips">{earned}</div>' if earned else "")
            + ("<p>Some spells are Lost Arts, taught only by the story quests of later floors.</p>" if lost else "")
            + f'<p>Every spell with its words, mana and cooldown: <a href="wiki/spells-{key}.html">{key.title()} spells on the wiki</a>.</p>'
            + f'<h3>Weapon ladder on Floor 1</h3><p>From the first shop weapon to the rare drops, each a little stronger and '
            f'asking a little more: a higher level, a harder ground or a lucky find. In the game, <code>!upgrade</code> shows the '
            f'next rung for your level and where it comes from.</p><div class="chips">{rungs(vid)}</div>'
            + f'<p>Every rung with where it drops, armour too: <a href="wiki/ladder-{key}.html">{key.title()} ladder on the wiki</a>.</p>')
    out.append("<p>Every class also learns six shared spells at its own pace: light, finding a player, a cleanse, a step up a "
               "level, food and haste. The rare <b>Twin Fang</b> trial (Vanguards only, three per season) unlocks a "
               'second-blade fighting style. More: <a href="wiki/mech-style.html">style trees</a> on the wiki.</p>')
    return "".join(out)


def modes() -> str:
    return "<p>Chosen at creation. You can move <b>down</b> a difficulty at the Registrar, never up.</p>" + table(
        ["", "Normal", "Hardcore", "Death Game"],
        [
            ["Death", "Below level 30: nothing lost. From 30: the standard Tibia penalty", "Heavier penalty (1.5x skill and experience loss, double item drop chance)", "Character is retired to the Memorial"],
            ["Experience bonus", "none", "+25%", "+50%"],
            ["Loot bonus", "none", "+15%", "+30%"],
            ["Exclusive", "-", "Hardcore title", "Deathbound title, exclusive outfit, own leaderboard"],
        ],
    ) + ("<p><b>Player killers can never delete a Death Game character.</b> If another player damaged you in the 60 seconds "
         "before you died and did real damage (at least 15% of your health), or another player dragged the monster "
         "that killed you onto you, it counts as a PvP death: you are not deleted and take the Hardcore penalty instead. "
         "Party members, guildmates and same-IP characters do not count, so nobody can tag themselves immortal.</p>"
         "<p><b>Unfair deaths.</b> A Death Game character killed by a server crash or by lag on the server is restored by "
         "a gamemaster. Your own internet dropping is not unfair: the tower is cruel. Ask a gamemaster within a day.</p>"
         "<p><b>Stepping down</b> to Hardcore or Normal is allowed in town at any time, but it costs the extra experience "
         "the harder path gave you.</p>")


def pvp() -> str:
    return """
<p>PvP is real, but the game protects newer and weaker players. Toxicity is the thing we are built against.</p>
<h2>Where you can fight</h2>
""" + table(["Zone", "Rule"], [
        ["Safe (towns)", "No attacks of any kind: streets, temple, depot, bank, shops, houses."],
        ["Guarded", "Roads and starter fields. An unjust kill counts as three, and town guards hunt the killer for 30 minutes."],
        ["Open", "Most hunting grounds. Normal skull rules."],
        ["Contested", "Each floor's apex spawn. Kills give no skull; killers earn Blood Marks, spent at the Bounty Warden in Hearthgate on potions and titles. No marks between guildmates, party members or the same connection, or on someone far below your level. Victims drop more of what they carry, never what is bound to them."],
        ["Deadzone", "The deepest areas. Contested rules, bigger losses, the best experience and loot."],
        ["Boss rooms", "No PvP of any kind, on any floor: boss rooms, private halls and house summoning circles. You can still heal each other."],
    ]) + "<h2>Protections</h2><ol>" + "".join(f"<li>{e(x)}</li>" for x in [
        f"Newbie protection: below level {lua_number('lib/spirebound/pvp.lua', 'NEWBIE_LEVEL')} you cannot attack players and they cannot attack you anywhere, even on Contested and Deadzone ground. From level {lua_number('lib/spirebound/arbiter.lua', 'OPT_OUT_LEVEL')} you may give that up with !pvp fight. The line rises as more floors open. New characters also get 2 hours of play-time protection.",
        "Level-range protection: you cannot start a fight with a player below 70% of your level, outside Contested and Deadzone. They can still defend themselves.",
        "Outnumbered shield: if 3 or more different players hit you within 10 seconds, you take 10% less player damage per attacker beyond 2 (up to 40% less).",
        "Guild-farming shield: if the same guild kills you twice within 6 hours outside a war, you get a 30-minute Sanctuary against that guild.",
        "Bounties on red players, paid only to killers who are not in the same guild, party or network as the target.",
        "Wars are by consent: both guild leaders must sign, and war kills never cause skulls.",
        "A kill on a player 30+ levels below you counts double toward skulls.",
    ]) + "</ol><h2>Skulls</h2>" + table(["Skull", "You get it for", "Lasts", "Penalty"], [
        ["Orange", "1-2 unjust kills in 24 hours", "30 minutes per kill, max 2 hours", "Killing you is justified"],
        ["Red", "3 unjust kills in 24 h, 5 in 7 days, or 10 in 30 days", "7 days after the last unjust kill", "Lose your whole backpack and equipment on death; double death penalty; towns closed to you; no boss rooms; automatic bounty"],
        ["Black", "6 unjust kills in 24 h, or 10 in 7 days", "14 days after the last unjust kill", "Red penalties, plus no teleport gates or party-share experience"],
    ])


def events() -> str:
    return """
<p>Times are server time.</p>""" + table(["Event", "When", "What"], [
        ["Arena", "Daily, sign-ups at 19:00 and 22:00", "Last Man Standing, Team Rush and Capture the Banner on a walled arena. Same health and fixed hits for everyone, so level and gear do not matter. Nobody dies or loses anything. Level 20+, 4-20 fighters. Say <b>!arena join</b>.".replace("<b>", "").replace("</b>", "")],
        ["Spire Siege", "Every Sunday, sign-ups 19:45, starts 20:00", "Guilds fight over a throne room for 30 minutes. The winner holds the keep for a week: +5% experience and loot and a leader title. Level-scaled like the Arena. Say !siege join."],
        ["Weekend bonuses", "Fridays to Sundays", "Rotating bonuses for fishing, secrets and experience."],
        ["New floor", "When a floor boss falls", "The whole server is told and the next floor opens for everyone."],
        ["Seasons", "Every few months", "The tower resets and bosses and secrets are remixed. Titles and cosmetics are kept."],
    ])


# ---------------------------------------------------------------- accounts and the game's records (roadmap 7.1)

def slug(name: str) -> str:
    return "char-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".html"


def when(ts) -> str:
    if not ts:
        return "-"
    return datetime.datetime.fromtimestamp(int(ts), datetime.timezone.utc).strftime("%Y-%m-%d")


def span(seconds) -> str:
    s = int(seconds or 0)
    return f"{s // 60} min {s % 60:02d} s" if s else "-"


def char_link(name: str) -> Raw:
    known = {c["name"] for c in (SNAP or {}).get("characters", [])}
    return Raw(f'<a href="{slug(name)}">{e(name)}</a>' if name in known else e(name))


def not_yet(what: str, records: bool = True) -> str:
    tail = " This page is rebuilt from the game's own records while the server runs." if records else ""
    return f'<div class="card"><b>Opens with the server.</b> {e(what)}{e(tail)}</div>'


def taken() -> str:
    ts = (SNAP or {}).get("taken")
    return f'<p class="pill">Updated {e(when(ts))}</p>' if ts else ""


def security_url() -> str:
    """The account security page (two-step login, new password) of tools/login_server.py."""
    return SIGNUP_URL.rsplit("signup", 1)[0] + "security" if "signup" in SIGNUP_URL else ""


def signin_url() -> str:
    """The website sign-in of tools/login_server.py (the wiki then shows the floors the account has reached)."""
    return SIGNUP_URL.rsplit("signup", 1)[0] + "signin" if "signup" in SIGNUP_URL else ""


def newchar_url() -> str:
    """The make-another-character page sits next to the sign-up page (tools/login_server.py /newchar)."""
    return SIGNUP_URL.rsplit("signup", 1)[0] + "newchar" if "signup" in SIGNUP_URL else ""


def join() -> str:
    if SIGNUP_URL:
        go = (f'<p><a class="pill" href="{e(SIGNUP_URL)}">Create your account</a></p>'
              "<p>The sign-up page asks for an e-mail address, a password (8 characters or more) and your first "
              "character's name.</p>")
    else:
        go = not_yet("Account sign-up opens here when the server opens. During the friends test, the person who invited you sends you the address.", records=False)
    more = ("<p>Extra characters are welcome: up to 10 on one account, and they can hunt anywhere. "
            + (f'<a href="{e(newchar_url())}">Make another character</a> with your account name and password.</p>'
               if SIGNUP_URL else "The page to make them opens with the server.</p>"))
    return go + """
<h2>How joining works</h2>
<ol>
<li><b>Read the <a href="rules.html">rules</a>.</b> The sign-up page asks you to agree to them.</li>
<li><b>Make an account.</b> Your password is never stored as plain text. Extra accounts are fine (up to 3 game clients on one computer at once).</li>
<li><b>Name your first character</b> on the same page: 3 to 20 letters, each word starting with a capital
(for example Mira or Tom Reed). Pick a name of your own: names from other games, real people's names and rude
names break the <a href="rules.html">rules</a>, and a gamemaster will ask you to change them.</li>
<li><b>Download the Spirebound client</b> and log in with your e-mail and password.</li>
<li><b>Pick your vocation in the game, not here.</b> Every character wakes in the Arrival Yard with no vocation.
A short guided path (under ten minutes) ends at the Registrar in Hearthgate, where you choose your vocation and
your difficulty. You will know how fighting feels before you choose.</li>
</ol>
<h2>More characters</h2>
""" + more + """
<h2>Keeping your account safe</h2>
<ul><li>Use a password you use nowhere else.</li>
<li>Staff will never ask for your password, in game or anywhere else.</li>
<li>Too many wrong passwords from one address make that address wait a few minutes.</li>
<li>Switch on <b>two-step login</b> on the Account security page: logging in then also needs a code from an
authenticator app on your phone.</li></ul>
"""


def hall_of_fame() -> str:
    more = ('<p>See also the <a href="memorial.html">Memorial</a>, the <a href="exile-ledger.html">Exile Ledger</a> and '
            '<a href="online.html">who is online</a>.</p>')
    if SNAP is None:
        return not_yet("The first clear of every floor, the top climbers and the Death Game leaderboard will be listed here.") + more
    out = [taken(), "<h2>First clears</h2>",
           "<p>The first group to beat each floor boss opened the next floor for the whole server.</p>"]
    fl = [f for f in sorted(SNAP.get("floors", []), key=lambda f: f.get("floor", 0)) if f.get("cleared_at")]
    if fl:
        out.append(table(["Floor", "Cleared", "By", "Final blow", "Fight time"], [
            [f["floor"], when(f.get("cleared_at")),
             Raw(", ".join(char_link(n).html for n in f.get("credit", [])) or "-"),
             char_link(f["last_hit"]) if f.get("last_hit") else "-", span(f.get("duration"))] for f in fl]))
    else:
        out.append("<p>No floor has been cleared yet. Floor 1's boss is waiting.</p>")
    out.append("<h2>Ascended weapons</h2>")    # WA8: scripts/spirebound/ascension.lua keeps the record
    asc = sorted(SNAP.get("ascensions", []), key=lambda a: -int(a.get("at") or 0))
    if asc:
        out.append("<p>Every weapon that has ascended, with the climber whose name is carved in it.</p>")
        out.append(table(["When", "Character", "Weapon", "Where", "Season"], [
            [when(a.get("at")), char_link(a["name"]), a["weapon"], f"Floor {a.get('floor', 0)} boss" + (f" ({a['boss']})" if a.get("boss") else ""),
             a.get("season", 1)] for a in asc]))
    else:
        out.append("<p>No weapon has ascended yet.</p>")
    chars = SNAP.get("characters", [])
    for title, mode in (("Top climbers", None), ("Hardcore", 2), ("Death Game", 3)):
        rows = [c for c in chars if mode is None or c.get("mode") == mode][:20]
        out.append(f"<h2>{e(title)}</h2>")
        if not rows:
            out.append("<p>Nobody yet.</p>")
            continue
        out.append(table(["#", "Character", "Level", "Vocation", "Difficulty", ""], [
            [i + 1, char_link(c["name"]), c.get("level", 0), c.get("vocation", "None"), MODES.get(c.get("mode", 1), "Normal"),
             "fallen" if c.get("retired") else ""] for i, c in enumerate(rows)]))
    return "\n".join(out) + more


def characters() -> str:
    if SNAP is None:
        return not_yet("Every character gets a page: level, vocation, difficulty and titles.")
    chars = sorted(SNAP.get("characters", []), key=lambda c: c["name"].lower())
    if not chars:
        return taken() + "<p>No characters yet.</p>"
    return taken() + f'<p>{len(chars)} characters, A to Z. Ranked lists are in the <a href="hall-of-fame.html">Hall of Fame</a>.</p>' + \
        table(["Character", "Level", "Vocation", "Difficulty", ""], [
            [char_link(c["name"]), c.get("level", 0), c.get("vocation", "None"), MODES.get(c.get("mode", 1), "Normal"),
             "online" if c.get("online") else ("fallen" if c.get("retired") else "")] for c in chars])


def character(c: dict) -> str:
    rank = next((i + 1 for i, x in enumerate(SNAP.get("characters", [])) if x["name"] == c["name"]), None)
    rows = [["Level", c.get("level", 0)], ["Vocation", c.get("vocation", "None")],
            ["Difficulty", MODES.get(c.get("mode", 1), "Normal")], ["Rank", f"#{rank} in the tower" if rank else "-"],
            ["Status", "Online now" if c.get("online") else ("Fallen (Death Game)" if c.get("retired") else "Offline")]]
    if c.get("created"):
        rows.append(["Climbing since", when(c["created"])])
    clears = sorted(f["floor"] for f in SNAP.get("floors", []) if c["name"] in f.get("credit", []))
    if clears:
        rows.append(["First clears", ", ".join(f"Floor {n}" for n in clears)])
    mine = [a for a in SNAP.get("ascensions", []) if a.get("name") == c["name"]]
    if mine:  # WA8
        rows.append(["Ascended", ", ".join(f"{a['weapon']} (Floor {a.get('floor', 0)})" for a in mine)])
    if c.get("formerly"):  # SH3: a name change keeps the old name on the profile for the 30 days it is held
        rows.append(["Formerly", ", ".join(c["formerly"])])
    out = [taken(), table([], rows)]
    if c.get("titles"):
        out.append("<h2>Titles</h2><p>" + " ".join(f'<span class="pill">{e(x)}</span>' for x in c["titles"]) + "</p>")
    fell = next((m for m in SNAP.get("memorial", []) if m["name"] == c["name"]), None)
    if fell:
        out.append(f"<h2>On the Memorial</h2><p>Fell at level {e(fell.get('level', 0))} to {e(fell.get('cause', 'unknown'))} "
                   f"on {e(when(fell.get('time')))}.</p>")
    out.append('<p><a href="characters.html">All characters</a></p>')
    return "\n".join(out)


def memorial() -> str:
    intro = ("<p>Every Death Game climber who fell this season. Only monsters, bosses, traps and the tower itself can "
             "put a name here.</p>")
    if SNAP is None:
        return intro + not_yet("Fallen Death Game characters will be listed here.")
    m = sorted(SNAP.get("memorial", []), key=lambda r: (-int(r.get("level", 0)), r.get("time", 0)))
    if not m:
        return intro + taken() + "<p>Nobody has fallen yet.</p>"
    return intro + taken() + table(["#", "Character", "Level", "Vocation", "Fell to", "Date", "Their stone"], [
        [i + 1, char_link(r["name"]), r.get("level", 0), r.get("vocation", "?"), r.get("cause", "unknown"), when(r.get("time")),
         stone_words(r)]
        for i, r in enumerate(m)])


def stone_words(r: dict) -> str:
    """SH6: how a fallen character's Memorial place is dressed (its stone, epitaph, candles, statue), in words"""
    parts = []
    if r.get("stone"):
        parts.append(f"{r['stone']} stone")
    if r.get("epitaph"):
        parts.append(f'"{r["epitaph"]}"')
    if r.get("candles"):
        parts.append("a ring of candles burns")
    if r.get("statue"):
        parts.append("a small statue stands by it")
    return ", ".join(parts) or "-"


def exile_ledger() -> str:
    intro = ("<p>Every ban for cheating (third-party bots, modified clients, selling gold or accounts for money) is "
             "public, with its reason. A ban covers the person's other accounts too. Mutes and short chat bans are not "
             'listed. The <a href="rules.html">Rules</a> say what leads where.</p>')
    if SNAP is None:
        return intro + not_yet("Bans will be listed here.")
    x = sorted(SNAP.get("exiles", []), key=lambda r: -int(r.get("when", 0)))
    if not x:
        return intro + taken() + "<p>Nobody has been banned. Long may it last.</p>"
    return intro + taken() + table(["Character", "Reason", "Since", "Until"], [
        [r["name"], r.get("reason", ""), when(r.get("when")), when(r["until"]) if r.get("until") else "permanent"] for r in x])


def online() -> str:
    intro = ("<p>Characters online and real people online, side by side, so nobody wonders whether the count is padded. "
             "One person may run up to two clients.</p>")
    if SNAP is None:
        return intro + not_yet("The live count will be shown here.")
    o = SNAP.get("online", {})
    names = sorted((c for c in SNAP.get("characters", []) if c.get("online")), key=lambda c: -int(c.get("level", 0)))
    out = [intro, taken(), f'<div class="stat"><div class="card"><b>{e(o.get("characters", len(names)))}</b>characters online</div>'
           f'<div class="card"><b>{e(o.get("people", "-"))}</b>real people online</div></div>']
    if names:
        out.append(table(["Character", "Level", "Vocation"], [[char_link(c["name"]), c.get("level", 0), c.get("vocation", "None")] for c in names]))
    return "\n".join(out)


# A made-up snapshot so --check exercises every data page (no real players in it).
SAMPLE = {
    "taken": 1795000000, "online": {"characters": 3, "people": 2},
    "floors": [{"floor": 1, "cleared_at": 1794900000, "credit": ["Mira Vale", "Tom Reed", "Odessa Thorne"], "last_hit": "Tom Reed", "duration": 1260}],
    "characters": [
        {"name": "Tom Reed", "level": 61, "vocation": "Blade Warden", "mode": 1, "online": True, "titles": ["Floor 1 First Clear"], "created": 1794000000},
        {"name": "Mira Vale", "level": 58, "vocation": "Elder Mystic", "mode": 2, "online": True},
        {"name": "Odessa Thorne", "level": 55, "vocation": "Far Warden", "mode": 3},
        {"name": "Pip Hollow", "level": 22, "vocation": "Arcanist", "mode": 3, "retired": True},
        {"name": "Wren", "level": 3, "vocation": "None", "mode": 1, "online": True},
    ],
    "memorial": [{"name": "Pip Hollow", "level": 22, "vocation": "Arcanist", "cause": "a Grey Alpha", "time": 1794950000}],
    "exiles": [{"name": "Quick Coin", "reason": "Selling gold for real money", "when": 1794960000, "until": 0}],
    "ascensions": [{"name": "Tom Reed", "weapon": "Stairlord's Edge", "floor": 2, "boss": "the Crowned Aurochs", "season": 1, "at": 1794990000}],
}


def rules() -> str:
    """The full rulebook, from tools/player_rules.py (the same text the sign-up page shows)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import player_rules
    return player_rules.to_html({"pvp": "pvp.html", "modes": "modes.html", "ledger": "exile-ledger.html"})


def legal_html(name: str) -> str:
    """PL11: the terms or the privacy page, from docs/legal/<name>.md (headings, paragraphs, lists, **bold**, `code` and
    [links](url) only). The drafting note above the first heading is left out."""
    e = html.escape
    lines = (ROOT / "docs" / "legal" / f"{name}.md").read_text(encoding="utf8").splitlines()
    while lines and not lines[0].startswith("## "):
        lines.pop(0)

    def inline(s):
        s = e(s, quote=False)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        return re.sub(r"\[(.+?)\]\((/?[a-z0-9_-]*(?:\.html)?|https?://[^)\s]+)\)", r'<a href="\2">\1</a>', s)
    out, para, items = [], [], []

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
    for line in lines:
        if line.startswith("## "):
            flush()
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:].strip())
        elif line.startswith("  ") and items:
            items[-1] += " " + line.strip()
        elif not line.strip():
            flush()
        else:
            if items:
                flush()
            para.append(line.strip())
    flush()
    return "\n".join(out)


def terms() -> str:
    return legal_html("terms")


def privacy() -> str:
    return legal_html("privacy")


SHOP_SRC = ROOT / "website" / "shop"         # the shop page's own style, drawings and behaviour, put inside the page
SHOP_LUA = "lib/spirebound/shop.lua"
# (Jay, 2026-12-26: "some kinda if native tibia background to it as well") our own map as the game shows it, made by
# tools/shop_backdrop.py; the pictures hold Tibia's tiles, so they live under .local/ and the page does without them
SHOP_WORLD = ROOT / ".local" / "shop_backdrop"
SHOP_PLACES = (("square", "Hearthgate square"), ("temple", "The temple"), ("pond", "The pond"), ("copse", "Wolf Copse"))


def shop_places() -> list[tuple[str, str]]:
    return [(i, n) for i, n in SHOP_PLACES if (SHOP_WORLD / f"{i}.webp").exists()]

# A trail falls through the air, footprints lie on the ground, and only one of the two is worn at a time (Jay,
# 2026-12-26). The shop's list calls all of them trails, so the prints are named here.
FOOTPRINTS = {"trail_frost", "trail_ink", "trail_storm", "trail_flowers", "trail_molten", "trail_ducklings"}
KIND_WORDS = {"namelook": "name look", "furniture": "furniture house piece", "decoration": "decoration house piece",
              "gear": "weapon armour", "respec": "mastery", "effect": "effect", "set": "room set bundle"}


def shop_things(d: dict) -> list[dict]:
    """Every item as the page shows it: the shop's own words, tidied, and only what the list says. A saving is worked
    out from the pieces' own prices, never typed in."""
    lua = (ROOT / "server" / "data-spirebound" / SHOP_LUA).read_text(encoding="utf-8")
    kinds = lambda name: set(re.findall(r"(\w+) = true", re.search(name + r" = \{(.*?)\}", lua, re.S).group(1)))
    gifts, looks = kinds("SpireShop.GIFT_KINDS"), kinds("SpireShop.LOOK_KINDS")
    released = set(json.loads((ROOT / "data" / "wiki_secrets.json").read_text(encoding="utf8")).get("released_floors", [1]))
    cap = lambda t: t[:1].upper() + t[1:]
    bare = lambda t: re.sub(r"^(a|an|the) ", "", t)
    price = {i["name"]: i["price"] for c in d["categories"] for i in c["items"] if i.get("price")}
    out = []
    for c in d["categories"]:
        for i in c["items"]:
            name, line = cap(bare(i["name"])), re.sub(r"\s*\(Q\d+\)", "", i["line"])
            grade = next((g for g in ("garden", "town", "grand") if f"{g} estate" in name), "manor" if "manor" in i["id"] else "")
            t = {"id": i["id"], "g": c["id"], "kind": i["kind"], "name": name, "line": line, "price": i.get("price"), "at": i.get("at")}
            if i.get("floor", 1) not in released:      # a floor nobody has opened is not named (Jay, 2026-12-23)
                t["name"] = f"{cap(grade)} on Floor {i['floor']}" if grade == "manor" else f"{cap(grade)} estate on Floor {i['floor']}"
                t["line"] = f"A house for your account; no stats, no bonuses. Sealed until Floor {i['floor']} opens, its name included."
                t["sealed"] = True
            for a, b in (("look", "look"), ("addon1", "a1"), ("addon2", "a2"), ("set", "set"), ("limit", "limit")):
                if i.get(a):
                    t[b] = i[a]
            t["tier"] = i.get("tier")
            if grade:
                t["grade"] = grade
            if i.get("pieces"):
                t["pieces"] = [{"count": p["count"], "name": cap(bare(p["name"])), "price": price[p["name"]]} for p in i["pieces"]]
                t["full"] = sum(p["count"] * p["price"] for p in t["pieces"])
            if i["id"].endswith("_bundle"):            # the season's set: the other things on the same shelf
                rest = [x for x in c["items"] if x["id"] != i["id"]]
                t["pieces"] = [{"count": 1, "name": cap(bare(x["name"])), "price": x["price"]} for x in rest]
                t["full"], t["of"] = sum(x["price"] for x in rest), [x["id"] for x in rest]
            if t.get("full", 0) <= (t["price"] or 0):
                t.pop("full", None)
            kind = i["kind"] if i["kind"] != "seasonal" else next((k for k in ("outfit", "mount", "trail") if name.endswith(k)), "")
            slot = {"outfit": "outfit", "wings": "wings", "aura": "aura", "trail": "trail", "mount": "mount", "tack": "mount",
                    "effect": "level" if i["id"].startswith("levelup_") else None}.get(kind)
            if slot:
                t["slot"] = slot
            if kind == "trail":
                t["way"] = "ground" if i["id"] in FOOTPRINTS else "air"
            t["gift"], t["back"] = i["kind"] in gifts, i["kind"] in looks
            for ext in ("gif", "png"):                 # a real picture takes the drawing's place; a .gif may move
                if (IMG / "shop" / f'{i["id"]}.{ext}').exists():
                    t["still" if "pic" in t else "pic"] = f'img/shop_{i["id"]}.{ext}'
            t["find"] = " ".join(filter(None, [t["name"], "" if c["id"] == "wings" else c["name"], KIND_WORDS.get(i["kind"], i["kind"]), i.get("look"),
                                               "" if not t.get("way") else "footprints" if t["way"] == "ground" else "trail"])).lower()
            out.append({k: v for k, v in t.items() if v not in (None, False)})
    return out


def shop(d: dict | None = None) -> str:
    """SH7: every item the Spire Shop's own list holds (data/shop_catalogue.json, tools/shop_catalogue.py). The shelves
    are written here, so they read without scripts; website/shop/ makes them move."""
    d = d or json.loads((ROOT / "data" / "shop_catalogue.json").read_text(encoding="utf-8"))
    things = shop_things(d)
    by = {t["id"]: t for t in things}
    rate = d["packs"][0]["coins"] // d["packs"][0]["dollars"]
    hours = lua_number(SHOP_LUA, "RETURN_SECONDS")          # written there as 72 * 3600
    groups = [c for c in d["categories"] if c["items"]]
    usd = lambda n: f"${n / rate:,.2f}".replace(".00", "")
    coin = lambda n: f'<span class="coins"><i class="coin"></i>{n:,}</span>'
    art = lambda t: (f'<img class="art" src="{t["pic"]}" alt="" loading="lazy">' if "pic" in t else
                     f'<canvas class="art" data-art="{e(t["id"])}" width="64" height="64" aria-hidden="true"></canvas>')
    shut = not d["enabled"]
    cap = lambda t: t[:1].upper() + t[1:]

    def card(t: dict, shared: str) -> str:
        tag = ('<span class="tag seasonal">This season only</span>' if t["g"] == "season" else
               f'<span class="tag save">Saves {t["full"] - t["price"]:,} coins</span>' if t.get("full") else
               '<span class="tag">Radiant</span>' if t.get("tier") == "radiant" else "")
        price = f'{coin(t["price"])}<small>{usd(t["price"])}</small>' if t.get("price") else f'<span class="coins">Given at {t["at"]:,} coins bought</span>'
        said = t.get("look") or ("Holds " + ", ".join((f'{p["count"]} x ' if p["count"] > 1 else "") + p["name"][:1].lower() + p["name"][1:]
                                                        for p in t["pieces"]) if t.get("pieces") else "" if t.get("way") or t["line"] == shared else t["line"])
        said = said[:1].upper() + said[1:].rstrip(".") + "." if said else ""
        way = {"air": "<b>Trail: falls through the air.</b>", "ground": "<b>Footprints: lie on the ground.</b>"}.get(t.get("way"))
        way = f'<p class="way {t["way"]}">{way} Wear one trail or one set of footprints, never both.</p>' if way else ""
        return (f'<article class="ware lean k-{e(t["kind"])} g-{e(t["g"])}" id="{e(t["id"])}"><div class="alcove{" sealed" if t.get("sealed") else ""}">{art(t)}{tag}</div>'
                f'<div class="words"><h4><a class="open" href="#{e(t["id"])}">{e(t["name"])}</a></h4><p class="price">{price}</p>'
                + (f'<p class="desc">{e(said)}</p>' if said else "") + f'{way}</div></article>')

    shelves, rail = [], ['<button type="button" data-g="all" style="--n:0" aria-pressed="true">Everything</button>']
    for n, c in enumerate(groups, 1):
        mine = [t for t in things if t["g"] == c["id"]]
        lines = {t["line"] for t in mine if not t.get("sealed")}
        shared = lines.pop() if len(lines) == 1 else ""      # one honest line for the whole shelf, not on every card
        shelves.append(f'<header class="shelf-head" data-g="{e(c["id"])}"><h3>{e(c["name"])}</h3>{f"<p>{e(shared)}</p>" if shared else ""}'
                       '<button type="button" class="link more" hidden></button></header>' + "".join(card(t, shared) for t in mine))
        rail.append(f'<button type="button" data-g="{e(c["id"])}" style="--n:{n}" aria-pressed="false">{e(c["name"])}</button>')

    season = ""
    bundle = next((t for t in things if t.get("of") and t.get("full")), None)
    if bundle:
        four = "".join(f'<button type="button" data-look="{e(x)}">{art(by[x])}<span>{e(cap(by[x]["name"].replace("First Ascent ", "")))}</span>{coin(by[x]["price"])}</button>'
                       for x in bundle["of"])
        season = f"""<section class="season" aria-labelledby="season-h"><div class="wrap"><div class="say"><h2 id="season-h">First Ascent</h2>
<p>Climbing leathers, a mountain goat, a streamer of wind and a flag for your house. The set is sold in this one season and never again.</p>
<p class="big"><s>{bundle["full"]:,}</s> {coin(bundle["price"])} for all {len(bundle["of"])}. You save {bundle["full"] - bundle["price"]:,} coins.</p>
<div class="cta needs-js"><button type="button" class="btn" data-look="{bundle["id"]}">See the whole set</button><button type="button" class="btn ghost" data-wish="{bundle["id"]}">Add to wish list</button></div></div>
<div class="four">{four}</div></div></section>"""

    packs = []
    for p in d["packs"]:
        extra = round((p["coins"] / (p["dollars"] * rate) - 1) * 100)
        packs.append(f'<div class="pack"><div class="heap" aria-hidden="true">{"<i></i>" * min(34, 3 + p["dollars"] // 3)}</div><h3>{e(p["name"])}</h3>{coin(p["coins"])}'
                     f'<span class="usd">${p["dollars"]}</span><span class="more-coins">{f"{extra}% more coins" if extra > 0 else ""}</span>'
                     f'<button type="button" class="link needs-js" data-afford="{p["coins"]}">What it covers</button></div>')
    gear = by.get("starter_set")
    exception = f'<p class="full"><b>The one piece of gear:</b> {e(gear["name"])}. {e(gear["line"])}</p>' if gear else ""
    data = {"enabled": d["enabled"], "rate": rate, "back": hours, "packs": d["packs"], "groups": {c["id"]: c["name"] for c in groups}, "items": things,
            "bundle": {k: bundle[k] for k in ("id", "price", "of")} if bundle else None}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    places = "".join(f'<button type="button" class="chip" data-place="{i}" aria-pressed="false">{e(n)}</button>' for i, n in shop_places())
    places = (f'<div class="places" id="places" role="group" aria-label="Where the climber stands">{places}'
              '<button type="button" class="chip" data-place="" aria-pressed="false">Tower room</button></div>') if places else ""
    caps = "".join(f'<button type="button" class="chip" data-cap="{n}" aria-pressed="false">Up to {n:,}</button>' for n in (300, 600, 1500))
    return f"""<section class="hero" aria-labelledby="hero-h"><div class="sky"><canvas id="scene" aria-hidden="true"></canvas></div>
<div class="wrap"><h1 id="hero-h">Be seen on the climb.</h1>
<p class="lead">Armour that glows like banked coals. Wings of ember and glass. A stag with fire in its antlers. The Spire Shop sells looks and comforts only, never power.</p>
<div class="cta"><a class="btn needs-js" href="#fitting">Dress a climber</a><a class="btn ghost" href="#shelves">Browse all {len(things)}</a></div></div>
<div class="now-worn needs-js"><span><b id="worn-by"></b></span><span id="worn-cost"></span><button type="button" class="link" id="take-look">Try this look</button><span id="dots" role="group" aria-label="Choose a look"></span></div></section>
<div class="oath"><ul class="wrap"><li><b>Looks and comforts, never power</b>No faster levels, no better loot, no boxes with a surprise inside.</li>
<li><b>Yours to give</b>Most looks can be bought for a friend, with a note.</li><li><b>{hours} hours to change your mind</b>An unopened look goes back for its coins.</li></ul></div>
<section class="part needs-js" id="fitting" aria-labelledby="fit-h"><div class="wrap"><div class="intro"><h2 id="fit-h">The fitting room</h2><p class="mute">Put a whole look together and see what it comes to. The climber is a stand-in drawn by this page; the finished game art is on its way.</p></div>
<div class="fitting"><div class="mirror"><div class="hold"><canvas id="stage" role="img" aria-label="A climber wearing the pieces you picked. The list beside it names them."></canvas></div>
{places}<div class="knobs"><span id="addons" style="display:contents"><button type="button" class="chip" id="a1" aria-pressed="true">First addon</button><button type="button" class="chip" id="a2" aria-pressed="true">Second addon</button></span><button type="button" class="chip" id="build" aria-pressed="false">Long hair</button><button type="button" class="chip" id="surprise">Surprise me</button></div></div>
<div class="closet"><div class="tabs" id="slots" role="tablist" aria-label="What to try on"></div><div id="racks" role="tabpanel"></div>
<ul id="wearing" aria-label="Wearing now"></ul>
<div class="till"><span id="total" aria-live="polite"></span><button type="button" class="link" id="strip">Take it all off</button><button type="button" class="btn" id="keep-look">Add look to wish list</button></div></div></div></div></section>
{season}
<section class="part" id="shelves" aria-labelledby="shelf-h"><div class="wrap"><div class="intro"><h2 id="shelf-h">The shelves</h2><p class="mute">Everything the shop will sell. Where the finished art is not ready yet, this page draws a stand-in.</p></div>
<div class="shop"><nav class="needs-js" aria-label="Shelves"><div id="rail">{"".join(rail)}</div></nav><div>
<div class="desk needs-js" role="search"><input id="q" type="search" placeholder="Search: wings, wolf, lantern" aria-label="Search the shop"><select id="sort" aria-label="Sort by"><option value="shelf">Shelf by shelf</option><option value="low">Cheapest first</option><option value="high">Dearest first</option><option value="name">By name</option></select>
<span id="caps" role="group" aria-label="Price in coins">{caps}<button type="button" class="chip" id="cap-own" hidden></button></span><button type="button" class="chip" id="gift" aria-pressed="false">Can be a gift</button><button type="button" class="chip" id="mine" aria-pressed="false">My wish list</button></div>
<div class="result needs-js"><span id="count" role="status"></span><button type="button" class="link" id="reset" hidden>Show everything</button></div>
<div id="grid">{"".join(shelves)}</div><div id="none" hidden><p id="none-why"></p><button type="button" class="btn ghost" id="none-reset">Show everything</button></div></div></div></div></section>
<section class="part" id="coins" aria-labelledby="coin-h"><div class="wrap"><div class="intro"><h2 id="coin-h">From wish to wardrobe</h2><p class="mute">{rate} Spire Coins are worth $1. They sit on your account, for every character on it.</p></div>
<ol class="steps"><li><b>Pick what you like</b>Tap a heart. Your wish list adds it up and stays in this browser.</li><li><b>Get coins</b>Your wish list tells you the cheapest packs that cover it.</li><li><b>Buy it in the game</b>Looks arrive in your Store Inbox, unopened.</li><li><b>Open it and wear it</b>The look is on your account for good, across seasons.</li></ol>
<div class="packs">{"".join(packs)}</div>
<p class="shut-note">{'<button type="button" class="btn shut" data-buy>Buying is not open yet</button><span class="mute">Coins and items go on sale at the public launch. The climb itself is free.</span>' if shut else '<span class="mute">Open the Spire Shop inside the game to buy.</span>'}<a class="btn ghost" href="join.html">Make your climber</a></p></div></section>
<section class="part" aria-labelledby="fair-h"><div class="wrap"><div class="intro"><h2 id="fair-h">What we will not sell</h2></div><div class="fair">
<div><h3>Strength</h3><p>No experience boosts, no loot bonuses, no potions, no upgrade materials, no teleports. A player who never pays never meets a wall.</p></div>
<div><h3>Chance</h3><p>No mystery boxes and nothing with a random result. You see the thing and its price before you spend a coin.</p></div>{exception}</div></div></section>
<dialog id="look" aria-labelledby="look-name"><div class="look-in"><div id="look-pic" class="look-pic"></div><div class="look-words">
<div class="look-top"><span id="look-group"></span><button type="button" id="look-prev" aria-label="Previous item">&#8592;</button><button type="button" id="look-next" aria-label="Next item">&#8594;</button><button type="button" data-close aria-label="Close">&#215;</button></div>
<h2 id="look-name"></h2><div id="look-price"></div><p id="look-line"></p><p id="look-way" hidden><b id="look-way-b"></b>You can own both kinds, but wear only one at a time: a trail or footprints, never both.</p><dl id="look-facts"></dl>
<div class="acts"><button type="button" class="btn" id="look-wish" data-wish=""></button><button type="button" class="btn ghost" id="look-try" data-try="">Try it on</button><button type="button" class="btn shut" id="look-buy" data-buy></button></div>
<div class="goes"><span class="mute">From the same shelf</span><div id="look-more"></div></div></div></div></dialog>
<dialog id="wish" aria-labelledby="wish-h"><div class="wish-in"><header><h2 id="wish-h">Wish list</h2><button type="button" class="x" id="wish-close" data-close aria-label="Close">&#215;</button></header>
<p id="wish-empty">Nothing here yet. Tap the heart on anything you like and it is kept in this browser.</p><ul id="wish-list"></ul>
<div id="wish-foot"><div id="wish-sum"></div><button type="button" class="btn shut" data-buy>{"Buying is not open yet" if shut else "Buy it in the game"}</button><div><button type="button" class="link" id="wish-copy">Copy as text</button> <button type="button" class="link" id="wish-clear">Empty the list</button></div></div></div></dialog>
<div id="say" role="status" aria-live="polite"></div>
<script type="application/json" id="shop-data">{blob}</script>"""


def shop_page(title: str, body: str) -> str:
    """The shop has its own full-width frame. Its style and scripts are inside the page: nothing is fetched."""
    src = {n: (SHOP_SRC / n).read_text(encoding="utf8") for n in ("shop.css", "art.js", "shop.js")}
    lived = '<body class="lived"><div id="world" aria-hidden="true"><i></i></div>' if (SHOP_WORLD / "town.webp").exists() else "<body>"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#0b0822">
<title>{e(title)} - {SITE}</title><link rel="icon" href="data:,"><style>
{src["shop.css"]}</style></head>
{lived}<a class="skip" href="#shelves">Skip to the shelves</a>
<header class="bar"><div class="wrap"><a class="logo" href="index.html">SPIREBOUND</a><nav aria-label="Site"><a href="index.html">Home</a><a href="floors.html">The tower</a><a class="needs-js" href="#fitting">Fitting room</a><a href="#shelves">Shelves</a><a href="#coins">Coins</a></nav>
<button type="button" class="tool needs-js" id="motion" aria-pressed="false"><span aria-hidden="true">&#10023;</span><span class="t">Motion on</span></button>
<button type="button" class="tool needs-js" id="wish-open"><span class="h" aria-hidden="true">&#9829;</span><span>Wish list</span><span id="wish-n">0</span></button></div></header>
<main>{body}</main>
<footer><div class="wrap"><p><a href="index.html">Home</a><a href="join.html">Join the tower</a><a href="rules.html">Rules</a><a href="terms.html">Terms of service</a><a href="privacy.html">Privacy</a></p>
<p>{SITE} is a fan-made Open Tibia project. Never pay-to-win. Everything sold here is our own drawing.</p></div></footer>
<script>
{src["art.js"]}
{src["shop.js"]}</script></body></html>
"""


def shop_open() -> bool:
    f = ROOT / "data" / "shop_catalogue.json"
    return f.exists() and json.loads(f.read_text(encoding="utf-8"))["enabled"]


PAGES = {
    "index.html": ("Welcome to the tower", home),
    "how-to-play.html": ("How to play", how_to_play),
    "floors.html": ("The tower", floors),
    "vocations.html": ("Vocations", vocations),
    "modes.html": ("Difficulty", modes),
    "pvp.html": ("PvP rules", pvp),
    "events.html": ("Events", events),
    "rules.html": ("Rules", rules),
    "terms.html": ("Terms of service", terms),
    "privacy.html": ("Privacy", privacy),
    "join.html": ("Join the tower", join),
    "hall-of-fame.html": ("Hall of Fame", hall_of_fame),
    "characters.html": ("Characters", characters),
    "memorial.html": ("Memorial", memorial),
    "exile-ledger.html": ("Exile Ledger", exile_ledger),
    "online.html": ("Who is online", online),
}


def build(out: Path, with_shop: bool = False) -> list[str]:
    # the shop's page and its menu line only once the shop is open (or for a private look: tools/shop_catalogue.py)
    group = next(items for g, items in MENU if g == "The game")
    group[:] = [x for x in group if x[0] != "shop.html"] + ([("shop.html", "Spire Shop")] if with_shop or shop_open() else [])
    PAGES.pop("shop.html", None)
    if len(group) and group[-1][0] == "shop.html":
        PAGES["shop.html"] = ("Spire Shop", shop)
    out.mkdir(parents=True, exist_ok=True)
    (out / "style.css").write_text(CSS.strip() + "\n", encoding="utf8")
    img, src = out / "img", ROOT / "website" / "public" / "img"
    if src.is_dir() and img.resolve() != src.resolve():
        img.mkdir(exist_ok=True)
        for f in src.iterdir():
            if f.is_file():
                (img / f.name).write_bytes(f.read_bytes())
    # the shop's own pictures go out with its page only, as img/shop_<id>: the live site serves no folder inside img
    if "shop.html" in PAGES and (IMG / "shop").is_dir():
        img.mkdir(exist_ok=True)
        for f in (IMG / "shop").iterdir():
            (img / f"shop_{f.name}").write_bytes(f.read_bytes())
    if "shop.html" in PAGES and SHOP_WORLD.is_dir():
        img.mkdir(exist_ok=True)
        for f in SHOP_WORLD.glob("*.webp"):
            (img / f"world_{f.name}").write_bytes(f.read_bytes())
    wiki, wsrc = out / "wiki", ROOT / "website" / "public" / "wiki"   # the wiki (tools/gen_wiki.py) comes along
    if wsrc.is_dir() and wiki.resolve() != wsrc.resolve():
        import shutil
        shutil.copytree(wsrc, wiki, dirs_exist_ok=True)
    for old in out.glob("char-*.html"):          # characters can be renamed or deleted between snapshots
        old.unlink()
    names = []
    for name, (title, fn) in PAGES.items():
        (out / name).write_text((shop_page if name == "shop.html" else lambda t, b: page(name, t, b))(title, fn()), encoding="utf8")
        names.append(name)
    for c in (SNAP or {}).get("characters", []):
        name = slug(c["name"])
        (out / name).write_text(page(name, c["name"], character(c)), encoding="utf8")
        names.append(name)
    return names


def check(out: Path, names: list[str]) -> list[str]:
    problems = []
    for name in names:
        text = (out / name).read_text(encoding="utf8")
        for href in re.findall(r'href="([^"#]+)"', text):
            if SIGNUP_URL and html.unescape(href) in (SIGNUP_URL, newchar_url(), security_url(), signin_url()):
                continue
            if href.startswith("data:"):               # the shop page's empty tab icon
                continue
            if href.startswith("http"):
                problems.append(f"{name}: external link {href}")
            elif not (out / href).exists():
                problems.append(f"{name}: broken link {href}")
        for src in re.findall(r'src="([^"]+)"', text):
            if not (out / src).exists():
                problems.append(f"{name}: missing picture {src}")
        if name == "shop.html":                     # the one page with scripts: its own, inside it, reaching nowhere
            if "<script src" in text.lower() or re.search(r"https?://|\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|import)\s*\(", text):
                problems.append(f"{name}: reaches outside the page")
            if "<form" in text.lower():
                problems.append(f"{name}: has a form")
        elif "<script" in text.lower():
            problems.append(f"{name}: has a script")
        import check_sleepers                       # SP2: no page pairs a spell with the older ground it wakes
        for g in check_sleepers.giveaways(check_sleepers.plain(text, ".html")):
            problems.append(f"{name}: {g} (the game never points it out)")
    return problems


def arg(flag: str) -> str | None:
    i = sys.argv.index(flag) if flag in sys.argv else -1
    return sys.argv[i + 1] if 0 <= i < len(sys.argv) - 1 else None


def main() -> int:
    global SNAP, SIGNUP_URL
    if "--check" in sys.argv:
        problems, count = [], 0
        for snap, url in ((None, ""), (SAMPLE, "https://play.example/signup")):
            SNAP, SIGNUP_URL = snap, url
            with tempfile.TemporaryDirectory() as d:
                names = build(Path(d))
                problems += [f"{'sample' if snap else 'plain'}: {p}" for p in check(Path(d), names)]
                count += len(names)
        SNAP, SIGNUP_URL = None, ""
        print(f"site: {count} pages (plain + sample snapshot), {len(problems)} problems")
        for p in problems:
            print("  " + p)
        return 1 if problems else 0
    SIGNUP_URL = arg("--signup-url") or ""
    snap = arg("--snapshot")
    public = ROOT / "website" / "public"
    if snap:
        SNAP = json.loads(Path(snap).read_text(encoding="utf8"))
        out = Path(arg("--out") or ROOT / ".local" / "site")
        if out.resolve() == public.resolve():
            sys.exit("A site with player data must not go into website/public (that folder is committed). Use --out.")
    else:
        out = public
    names = build(out)
    print(f"site: wrote {len(names)} pages to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
