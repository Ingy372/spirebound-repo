"""What things weigh and what a character can carry, read from the game itself (the lead, 2026-12-22: "Use the game's
real item weights and each class's real capacity at its level ... read them from the server's items and vocations").

- Item weights and names: the built server's items file (downloaded and patched by the setup, never in git), read once
  through WSL and kept in .local/nightrun/item_weights.json.
- Capacity: our vocations file (server/core-overrides/XML/vocations.xml, gaincap per level) by the engine's rule:
  400 oz at level 1 and the vocation's gain on every level after it (the same 470 oz a level 8 character has in Tibia
  with a gain of 10). A tester's own client reports its real total; this is the cross-check and the fallback.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".local" / "nightrun" / "item_weights.json"
SOURCES = ("/root/sbnight/.build/server/data/items/items.xml", "/root/sb/.build/server/data/items/items.xml")
VOCATIONS = ROOT / "server" / "core-overrides" / "XML" / "vocations.xml"
_items: dict[int, tuple[str, float]] | None = None


def parse_items(xml: str) -> dict[int, tuple[str, float]]:
    """Pure: id -> (name, weight in oz) from an items.xml text; ranges (fromid/toid) included; no weight = 0."""
    out: dict[int, tuple[str, float]] = {}
    for m in re.finditer(r"<item\s+([^>]*?)(/?)>(.*?)(?=<item\s|\Z)", xml, re.S):
        head, body = m.group(1), m.group(3) if not m.group(2) else ""
        name = re.search(r'name="([^"]*)"', head)
        w = re.search(r'<attribute key="weight" value="(\d+)"', body)
        oz = int(w.group(1)) / 100 if w else 0.0
        one = re.search(r'\bid="(\d+)"', head)
        rng = re.search(r'fromid="(\d+)"\s+toid="(\d+)"', head)
        ids = [int(one.group(1))] if one else (range(int(rng.group(1)), int(rng.group(2)) + 1) if rng else [])
        for i in ids:
            out[i] = (name.group(1) if name else "", oz)
    return out


def items() -> dict[int, tuple[str, float]]:
    """id -> (name, oz), from the cache or the built server's items file; empty when neither can be read."""
    global _items
    if _items is not None:
        return _items
    if CACHE.exists():
        _items = {int(k): (v[0], v[1]) for k, v in json.loads(CACHE.read_text(encoding="utf-8")).items()}
        return _items
    _items = {}
    for src in SOURCES:
        try:
            r = subprocess.run(["wsl", "-e", "cat", src], capture_output=True, timeout=60,
                               env={"MSYS_NO_PATHCONV": "1", **__import__("os").environ})
        except (OSError, subprocess.TimeoutExpired):
            continue
        if r.returncode == 0 and r.stdout:
            _items = parse_items(r.stdout.decode("utf-8", errors="replace"))
            if _items:
                CACHE.parent.mkdir(parents=True, exist_ok=True)
                CACHE.write_text(json.dumps({str(k): list(v) for k, v in _items.items()}), encoding="utf-8")
                break
    return _items


def weight(item_id: int, default: float | None = None) -> float | None:
    e = items().get(item_id)
    return e[1] if e else default


def name(item_id: int) -> str | None:
    e = items().get(item_id)
    return e[0] if e else None


def gaincap() -> dict[str, int]:
    """Vocation name -> capacity gained per level, from our vocations file."""
    text = VOCATIONS.read_text(encoding="utf-8")
    return {m.group(1): int(m.group(2)) for m in re.finditer(r'name="([^"]+)"[^>]*?gaincap="(\d+)"', text)}


def capacity(cls: str, level: int) -> float:
    """Pure-ish: the capacity in oz a character of this class has at this level (400 at level 1, the gain after)."""
    return 400 + gaincap().get(cls, 10) * max(0, level - 1)


def selftest() -> bool:
    xml = ('<items><item id="266" article="a" name="health potion">\n<attribute key="weight" value="270"/>\n</item>\n'
           '<item fromid="240" toid="242" name="linen"/>\n<item id="3031" name="gold coin">\n'
           '<attribute key="weight" value="10"/>\n</item></items>')
    got = parse_items(xml)
    ok = got.get(266) == ("health potion", 2.7) and got.get(241) == ("linen", 0.0) and got.get(3031) == ("gold coin", 0.1)
    gc = gaincap()
    ok = ok and gc.get("Vanguard") == 25 and gc.get("Arcanist") == 10 and capacity("Arcanist", 8) == 470
    print("nightrun weights selftest: " + ("ok" if ok else f"FAILED ({got}, {gc})"))
    return ok
