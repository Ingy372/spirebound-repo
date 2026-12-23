#!/usr/bin/env python3
"""PL12: proves a machine set up by tools/host/install.sh takes a player the way a friend's client does:
sign up on the website (account and first character), log in through the login service (what the client's login
screen does) and enter the game with the session it gave (tools/loadbot.py speaks the client's game protocol).

    python3 tools/host/prove_login.py [--web 8080] [--host 127.0.0.1] [--stay 8]

Runs on the host. Reads the ports from /etc/spirebound/env when it can. Makes one throwaway account each run
on its first run (its password is made here and never printed) and keeps it in /root/.spirebound_hostcheck (root
only), so every later run, after an update or a rollback, also proves the account and character survived.
Exit 0 and "PASS" when the character got into the game.
"""
from __future__ import annotations

import argparse
import html
import re
import socket
import asyncio
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, os.environ.get("SPIRE_BASE", "/opt/spirebound") + "/current/tools")   # loadbot.py of the release in use


def host_env() -> dict:
    out = {}
    p = Path("/etc/spirebound/env")
    if p.exists():
        for line in p.read_text().splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


KEEP = Path("/root/.spirebound_hostcheck")


def port_open(host, port) -> bool:
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def post(url, body: bytes, kind: str) -> str:
    req = urllib.request.Request(url, data=body, headers={"Content-Type": kind}, method="POST")
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read().decode("utf-8", "replace")


def main() -> int:
    env = host_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", type=int, default=int(env.get("SPIRE_WEB_PORT", 8080)))
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--stay", type=float, default=8)
    a = ap.parse_args()
    base = f"http://{a.host}:{a.web}"
    game = int(env.get("SPIRE_GAME_PORT", 7172))
    for _ in range(180):                                   # just after a start, the website and the game may still be loading
        if all(port_open(a.host, x) for x in (a.web, game)):
            break
        time.sleep(1)
    else:
        print(f"  FAIL  the website ({a.web}) or the game ({game}) did not answer within 3 minutes"); return 1
    ok = True
    if KEEP.exists():
        name, pw, char = KEEP.read_text().split("\n")[:3]
        print(f"  ....  the kept account {name} (character {char}) from an earlier run")
    else:
        tag = secrets.token_hex(3)
        name = f"hostcheck{tag}"
        char = "Hostcheck " + "".join(chr(ord("a") + int(c, 16) % 26) for c in tag).capitalize()
        pw = secrets.token_urlsafe(16)
        page = post(base + "/signup", urllib.parse.urlencode({
            "name": name, "email": f"{name}@example.com", "password": pw, "password2": pw,
            "character": char, "sex": "1", "agree": "yes"}).encode(), "application/x-www-form-urlencoded")
        m = re.search(r'<p class="msg">(.*?)</p>', page, re.S)
        said = html.unescape(m.group(1)) if m else "(no message)"
        print(f"  ....  sign-up for {name} (character {char}): the page said: {said[:160]}")
        KEEP.write_text(f"{name}\n{pw}\n{char}\n")
        os.chmod(KEEP, 0o600)

    r = json.loads(post(base + "/", json.dumps({"type": "login", "email": name, "password": pw}).encode(), "application/json"))
    if "session" not in r:
        r = json.loads(post(base + "/", json.dumps({"type": "login", "email": f"{name}@example.com", "password": pw}).encode(),
                            "application/json"))
    if "session" not in r:
        print(f"  FAIL  login service refused: {r.get('errorMessage')}")
        return 1
    world = r["playdata"]["worlds"][0]
    chars = [c["name"] for c in r["playdata"]["characters"]]
    print(f"  PASS  login service gave a session; world {world['name']} at {world['externaladdress']}:{world['externalport']}; "
          f"characters {chars}")
    if char not in chars:
        print("  FAIL  the new character is not on the account"); return 1

    import loadbot
    stats = asyncio.run(loadbot.swarm(a.host, int(world["externalport"]), [(char, r["session"]["sessionkey"])], a.stay))
    entered = stats.get("online", 0) >= 1 and not stats.get("failed")
    print(f"  {'PASS' if entered else 'FAIL'}  {char} entered the game and stayed {a.stay:.0f} s: {stats.get('online')} online, "
          f"{stats.get('failed')} failed {stats.get('errors') or ''}")
    ok = ok and entered
    print("host login proof:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
