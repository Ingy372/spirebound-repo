#!/usr/bin/env python3
"""Our names for our items in the client (2026-12-23: the Millcross Stew Pot showed as Tibia's "valuable vase").

The server names a custom item on the item itself (keepsakes, boss rewards, records, secret gear) or for every copy of an
id (data/item_renames*.json), but the client is sent only the item's id and looks its name up in Tibia's own item table:
the Cyclopedia's item list, the market, the stash and the action bar show that name. This writes the table the client
module client/modules/game_spirebound_names reads, so those windows show our name instead.

What it reads: every data/item_renames*.json (names for every copy of an id), and the named custom items in the
server's data files (tools/client_names_collect.lua, run with a plain Lua). An id that carries several custom items gets
one shared name of ours (SHARED); an id that is also an ordinary item players get under Tibia's name cannot be renamed
by id at all (KEEP_TIBIA, with the reason; the fix is a look of its own).

    python tools/gen_client_names.py           write client/modules/game_spirebound_names/names_data.lua
    python tools/gen_client_names.py --check   fail if that file is stale or a custom item would show another name
                                               (run by the boot test)
"""
from __future__ import annotations

import glob
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "server" / "data-spirebound"
OUT = ROOT / "client" / "modules" / "game_spirebound_names" / "names_data.lua"
COLLECT = ROOT / "tools" / "client_names_collect.lua"

# ids that carry several custom items: one name of ours for all of them (the item's own name still shows on Look)
SHARED = {
    641: "old record",        # the First Climb's and the Highlands' record pages (their own item since PL6, 2026-12-24)
    637: "old letter",        # their letters and scraps
    2837: "old ledger",       # their boards, ledgers and logs
}
# ids the server hands our things out on without naming them in its data: a house decoration that can't be carried
# comes wrapped as a kit (scripts/spirebound/rewards.lua makeItem), and Tibia's kit has no name of its own, so the
# client showed "item 23398" for the Gate Hound Pelt (seen in a client 2026-12-23); the exercise dummy kit shares it
WRAPPED = {
    23398: "decoration kit",
}
# custom items on an id that players also get as an ordinary Tibia item: the client can only show Tibia's name.
# Each needs a look of its own (ART_REQUESTS) before it can show ours.
KEEP_TIBIA = {
    3003: "Sallow's coil is a rope, and ropes are sold in every town: it needs a look of its own",
}


def lua():
    for exe in ("lua5.1", "lua", "luajit"):
        if shutil.which(exe):
            return [exe], str(PACK)
    if shutil.which("wsl"):
        p = PACK.resolve().as_posix()
        p = "/mnt/" + p[0].lower() + p[2:] if re.match(r"^[A-Za-z]:", p) else p
        return ["wsl", "-u", "root", "--", "lua5.1"], p
    return None, None


def collected():
    """[(id, name, source)] from the server's data files"""
    exe, pack = lua()
    if not exe:
        if "--check" in sys.argv:
            print("gen_client_names: no Lua found (lua5.1, or WSL's); skipped")
            raise SystemExit(0)
        raise SystemExit("gen_client_names: no Lua found (lua5.1, or WSL's)")
    src = COLLECT.read_text(encoding="utf-8")
    out = subprocess.run(exe + ["-", pack], input=src.encode("utf-8"), capture_output=True)
    err = out.stderr.decode("utf-8", "replace").strip()
    if out.returncode != 0 or err:
        raise SystemExit("gen_client_names: the collector failed:\n" + err)
    rows = []
    for line in out.stdout.decode("utf-8").splitlines():
        i, name, source = line.split("\t")
        rows.append((int(i), name, source))
    if len(rows) < 20:
        raise SystemExit(f"gen_client_names: only {len(rows)} custom items read; the collector lost its tables")
    return rows


def renames():
    out = {}
    for f in sorted(glob.glob(str(ROOT / "data" / "item_renames*.json"))):
        for k, v in json.loads(Path(f).read_text(encoding="utf-8")).items():
            out[int(k)] = v["name"]
    return out


def shop_ids():
    out = defaultdict(set)
    for f in glob.glob(str(PACK / "npc" / "*.lua")):
        for m in re.finditer(r'itemName\s*=\s*"([^"]+)",\s*clientId\s*=\s*(\d+)', Path(f).read_text(encoding="utf-8")):
            out[int(m.group(2))].add(m.group(1))
    return out


def build():
    """(names {id: name}, problems [str])"""
    ren = renames()
    shops = shop_ids()
    by_id = defaultdict(set)
    for i, name, source in collected():
        by_id[i].add((name, source))
    names = dict(ren)
    names.update(WRAPPED)
    problems = []
    for i, items in sorted(by_id.items()):
        own = {n for n, _ in items}
        if i in KEEP_TIBIA:
            continue
        if i in ren:
            if own - {ren[i]} and i not in SHARED:
                problems.append(f"item {i}: {', '.join(sorted(own))} on an id renamed for everyone as {ren[i]!r}")
            continue
        sold = {s for s in shops.get(i, ()) if s.lower() not in {n.lower() for n in own}}
        if sold:
            problems.append(f"item {i}: {', '.join(sorted(own))} share the id of {', '.join(sorted(sold))}, sold in a shop "
                            f"under Tibia's name (give it a look of its own, or list it in KEEP_TIBIA with the reason)")
            continue
        if len(own) > 1 and i not in SHARED:
            problems.append(f"item {i} carries {len(own)} custom items ({', '.join(sorted(own)[:3])}...): give it a SHARED name")
            continue
        names[i] = SHARED.get(i) or next(iter(own))
    for i in KEEP_TIBIA:
        if i not in by_id:
            problems.append(f"KEEP_TIBIA lists item {i}, which no custom item uses any more: take it out")
    return names, problems, by_id


def lua_text(names):
    q = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    lines = ["-- Generated by tools/gen_client_names.py: our names for our items, by client id (do not edit by hand).",
             "SpireNames = SpireNames or {}", "SpireNames.NAMES = {"]
    lines += [f"\t[{i}] = {q(n)}," for i, n in sorted(names.items())]
    lines.append("}")
    return "\n".join(lines) + "\n"


def main(argv):
    names, problems, by_id = build()
    text = lua_text(names)
    if "--check" in argv:
        have = OUT.read_text(encoding="utf-8").replace("\r\n", "\n") if OUT.exists() else ""
        if have != text:
            problems.append(f"{OUT.relative_to(ROOT)} is stale: run python tools/gen_client_names.py")
        for i, items in by_id.items():   # the end-to-end question: does every custom item show ours (or its shared name)?
            if i in KEEP_TIBIA:
                continue
            for n, source in items:
                want = {n, SHARED.get(i), renames().get(i)}
                if names.get(i) not in want:
                    problems.append(f"the {source} {n!r} (item {i}) would show as {names.get(i)!r} in the client")
        if problems:
            print("gen_client_names: " + str(len(problems)) + " problem(s):\n  " + "\n  ".join(problems))
            return 1
        print(f"gen_client_names: {len(names)} items carry our name in the client; {len(KEEP_TIBIA)} wait for a look of their own")
        return 0
    if problems:
        print("gen_client_names: " + "\n  ".join(problems))
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(text.encode("utf-8"))
    print(f"gen_client_names: wrote {OUT.relative_to(ROOT)} ({len(names)} names)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
