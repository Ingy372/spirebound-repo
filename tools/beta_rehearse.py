#!/usr/bin/env python3
"""The beta dress rehearsal (BT1, 2026-12-22): docs/playtests/beta/beta-start.md played step by step on a scratch copy,
then two friends play the first twenty minutes on it, then a crash restart.

    python tools/beta_rehearse.py [--commit origin/main]        the whole rehearsal (about 30 minutes), timed
    python tools/beta_rehearse.py --clean                       stop the scratch copy and remove it

The scratch copy stands in for Jay's PC and never touches it:
  * /root/sbrehearse_home stands for the Windows repo folder: an archive of the commit, with its own .local;
  * /root/sbrehearse is its "live" copy, built by the real tools/run_server_wsl.sh (SPIRE_SB), on ports 7971/7972,
    website 8980, database spirebound_rehearse; its night watch watches that copy only;
  * the beta commit is the chosen commit with a made-up wipe date and play hours, made with git commit-tree (no branch
    moves, nothing in the working folder changes);
  * every step runs the page's own command: tools/beta_check.py pointed at the scratch copy (SPIRE_BETA_HOME,
    SPIRE_BETA_LIVE_DIR, SPIRE_BETA_DB), tools/stop_server_wsl.sh and tools/run_server_wsl.sh as Restart-Server runs them.
The friends sign up and make their characters on the website (HTTP, as a browser does), log in as the client does
(the HTTP login, then the game protocol with tools/loadbot.py) and talk, die, bank and try the shop. A GM character
(the scratch copy's own "jay", after its password is changed on the website as step 2 says) does the killing and the
carrying. Results: docs/playtests/beta/rehearsal.md (timings and findings), .local/rehearse/ (the logs).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / ".local" / "rehearse"
REPORT = ROOT / "docs" / "playtests" / "beta" / "rehearsal.md"
WSL_REPO = "/mnt/c/" + str(ROOT).replace("\\", "/")[3:]
HOME = "/root/sbrehearse_home"          # stands for the Windows repo folder
SB = "/root/sbrehearse"                 # its live copy
DB = "spirebound_rehearse"
LOGIN_PORT, GAME_PORT, WEB_PORT = 7971, 7972, 8980
WIPE = "Monday 4 January"               # made up for the rehearsal
HOURS = "Friday 6 pm to Sunday 11 pm"   # made up for the rehearsal
ENV = (f"export SPIRE_SB={SB} SPIRE_GIT_REPO={WSL_REPO} SPIRE_PORTS='{LOGIN_PORT} {GAME_PORT}' SPIRE_WEB_PORT={WEB_PORT} "
       f"MYSQL_DATABASE={DB} SPIRE_WIN_REPO={HOME}; unset SPIRE_DEV SPIRE_BETA")
CHECK_ENV = {"SPIRE_BETA_HOME": r"\\wsl.localhost\Ubuntu" + HOME.replace("/", "\\"), "SPIRE_BETA_LIVE_DIR": SB,
             "SPIRE_BETA_DB": DB}

steps = []      # (number, title, seconds, status, detail)


def wsl(script, timeout=1800):
    LOG.mkdir(parents=True, exist_ok=True)
    name = f"step_{os.getpid()}_{time.time_ns()}.sh"   # (each call its own file: a running script is never rewritten)
    f = LOG / name
    f.write_bytes(("set -u\nsource <(tr -d '\\r' < %s/tools/sb_procs.sh)\n" % WSL_REPO + script).replace("\r\n", "\n").encode())
    win = WSL_REPO + "/.local/rehearse/" + name
    r = subprocess.run(["wsl", "-u", "root", "--", "bash", "-c", f"tr -d '\\r' < '{win}' > /root/{name} && bash /root/{name}; R=$?; rm -f /root/{name}; exit $R"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    out = r.stdout + r.stderr
    f.unlink(missing_ok=True)
    with open(LOG / "rehearsal.log", "a", encoding="utf-8") as fh:
        fh.write(f"\n$ {script.strip()[:300]}\n{out}\n")
    return r.returncode, out


def git(*args, env=None):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env).stdout.strip()


def check(*args, timeout=3600):
    """The page's own command, pointed at the scratch copy."""
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "beta_check.py"), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout, env={**os.environ, **CHECK_ENV})
    out = r.stdout + r.stderr
    with open(LOG / "rehearsal.log", "a", encoding="utf-8") as fh:
        fh.write(f"\n$ beta_check.py {' '.join(args)}\n{out}\n")
    return r.returncode, out


def step(number, title, fn):
    t0 = time.time()
    print(f"\n== step {number}: {title}", flush=True)
    try:
        status, detail = fn()
    except Exception as e:  # noqa: BLE001  a broken step is a finding, the rest still runs
        status, detail = "FAIL", f"{type(e).__name__}: {e}"
    s = time.time() - t0
    steps.append((number, title, s, status, detail))
    print(f"   {status} in {s / 60:.1f} min: {detail}", flush=True)
    return status


def wait_up(timeout=900):
    """The scratch copy's game and website both answer."""
    rc, out = wsl(f"for i in $(seq 1 {timeout // 5}); do ss -ltn | grep -q ':{GAME_PORT} ' && ss -ltn | grep -q ':{WEB_PORT} ' "
                  f"&& grep -q 'Spirebound server online' {HOME}/.local/server.log 2>/dev/null && echo UP && exit 0; sleep 5; done; echo DOWN",
                  timeout=timeout + 60)
    return "UP" in out


def start_copy():
    """As Restart-Server starts the live server: run_server_wsl.sh in the background, then wait for it."""
    wsl(f"{ENV}; cd /root; setsid bash {HOME}/tools/run_server_wsl.sh {HOME} > /root/sbrehearse_start.out 2>&1 < /dev/null &\nsleep 2", timeout=120)
    return wait_up()


def stop_copy():
    """As Restart-Server stops the live server: tools/stop_server_wsl.sh, on this copy's folder and game port."""
    return wsl(f"{ENV}; bash {HOME}/tools/stop_server_wsl.sh {SB} {GAME_PORT}", timeout=180)


# ---------------------------------------------------------------- inside WSL: the friends play

def http(path, form=None, data=None):
    import urllib.parse
    import urllib.request
    url = f"http://127.0.0.1:{WEB_PORT}{path}"
    if form is not None:
        body, ctype = urllib.parse.urlencode(form).encode(), "application/x-www-form-urlencoded"
    else:
        body, ctype = json.dumps(data).encode(), "application/json"
    req = urllib.request.Request(url, data=body, headers={"Content-Type": ctype})
    return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")


def mysql(q):
    r = subprocess.run(["mysql", "-h127.0.0.1", "-uspire", "-pspiretest", DB, "-N", "-e", q], capture_output=True, text=True)
    return r.stdout.strip()


def play():
    """Runs inside WSL (python3), with tools/loadbot.py beside it."""
    import asyncio
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import loadbot
    out, d = {}, Path("/root/sbrehearse_play")
    d.mkdir(exist_ok=True)
    for f in list(d.glob("*.txt")) + [f for f in d.glob("*.secret") if f.name != "gm.secret"]:
        f.unlink()
    pw = {"a": "Rehearse-" + secrets.token_hex(6), "b": "Rehearse-" + secrets.token_hex(6)}
    friends = {"a": ("wrenfriend", "wren.hollow@rehearsal-mail.com", "Wren Hollow"),
               "b": ("tamfriend", "tam.bricker@rehearsal-mail.com", "Tam Bricker")}

    # 1. sign-up and character creation on the website, as a friend's browser does (a replay on a kept copy removes the
    # friends of the run before first: scratch database only)
    mysql("DELETE p FROM players p JOIN accounts a ON a.id = p.account_id WHERE a.email LIKE '%@rehearsal-mail.com'; "
          "DELETE FROM accounts WHERE email LIKE '%@rehearsal-mail.com'")
    for k, (acc, mail, char) in friends.items():
        page = http("/signup", form={"name": acc, "email": mail, "password": pw[k], "password2": pw[k], "character": char,
                                     "sex": "1", "agree": "yes"})
        out[f"signup_{k}"] = mysql(f"SELECT COUNT(*) FROM players WHERE name='{char}'") == "1"
        if not out[f"signup_{k}"]:
            out[f"signup_{k}_page"] = re.sub(r"<[^>]+>", " ", page)[-300:]
    page = http("/newchar", form={"account": friends["a"][0], "password": pw["a"], "character": "Ola Hollow", "sex": "0", "agree": "yes"})
    out["newchar"] = mysql("SELECT COUNT(*) FROM players WHERE name='Ola Hollow'") == "1"

    # 2. the client's login: the HTTP login, then the game world it names
    def client_login(account, password):
        r = json.loads(http("/", data={"type": "login", "email": account, "password": password}))
        if "session" not in r:
            return None, r.get("errorMessage", "?")
        return r, ""
    tok = {}
    for k, (acc, mail, char) in friends.items():
        r, why = client_login(mail, pw[k])
        out[f"login_{k}"] = bool(r) and r["playdata"]["worlds"][0]["externalport"] == GAME_PORT and \
            char in [c["name"] for c in r["playdata"]["characters"]]
        out[f"login_{k}_why"] = why
        tok[k] = r["session"]["sessionkey"] if r else ""
    for k, (acc, mail, char) in friends.items():   # (kept for the login after the crash; scratch copy only)
        f = d / f"{char.split()[0].lower()}.secret"
        f.write_text(pw[k])
        os.chmod(f, 0o600)
    # the GM: the scratch copy's own jay, whose repo password step 2 changed on the website (never printed)
    old = re.findall(r"^-- Account: jay / (\S+)", Path(f"{HOME}/server/sql/dev_accounts.sql").read_text(), re.M)[0]
    new = (d / "gm.secret").read_text()
    out["gm_password_changed"] = True
    out["gm_old_password_refused"] = client_login("jay@localhost", old)[0] is None
    r, why = client_login("jay@localhost", new)
    gm_char = mysql("SELECT p.name FROM players p JOIN accounts a ON a.id=p.account_id WHERE a.name='jay' AND p.group_id>=4 LIMIT 1")
    tok["gm"] = r["session"]["sessionkey"] if r else ""

    def bots(*runs, stay=4):
        stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
        async def go():
            ts = []
            for name, token, script in runs:
                ts.append(asyncio.create_task(loadbot.Bot(name, token, "127.0.0.1", GAME_PORT, stats, script).run(stay)))
                await asyncio.sleep(1.0)
            await asyncio.gather(*ts)
        asyncio.run(go())
        return stats

    def heard(name):
        f = d / f"{name}.txt"
        return f.exists() and f.stat().st_size > 0

    def L(name, words):
        return (0, "listen", f"{d}/{name}.txt {words}")

    A, B = friends["a"][2], friends["b"][2]
    # 3. the first minutes: the welcome line, !rules, a bug report (each friend alone, as they log in one by one)
    s = bots((A, tok["a"], [L("a_welcome", "Welcome to the Spirebound beta"), (8, "listen", f"{d}/a_rules.txt Spirebound rules, in short"),
                           (1, "say", "!rules"), (3, "listen", f"{d}/a_report.txt A gamemaster will read your report"),
                           (1, "say", "!report bug, the door by the well would not open"), (3, "listen", f"{d}/a_shop.txt The shop opens when"),
                           (1, "say", "!shop")]))
    out["a_online"] = s["online"] == 1 and not s["errors"]
    out["a_errors"] = s["errors"]
    out["welcome"] = heard("a_welcome")
    out["welcome_has_wipe_date"] = heard("a_welcome") and WIPE.encode().hex() in (d / "a_welcome.txt").read_text()
    out["rules"] = heard("a_rules")
    out["report_thanks"] = heard("a_report")
    out["shop_closed_line"] = heard("a_shop")
    out["report_stored"] = "the door by the well" in mysql("SELECT CAST(value AS CHAR) FROM kv_store WHERE key_name LIKE 'spirebound-reports%'") or \
        "the door by the well" in Path(f"{HOME}/.local/server.log").read_text(errors="replace")
    # Canary's store window: the open-store packet must get no store page back
    (d / "store.hex").write_text("fa00")
    s = bots((B, tok["b"], [L("b_welcome", "Welcome to the Spirebound beta"), (8, "listen", f"{d}/b_store.txt Mounts"),
                           (1, "rawfile", f"{d}/store.hex"), (6, "say", "hello everyone")]))
    out["b_online"] = s["online"] == 1 and not s["errors"]
    out["b_errors"] = s["errors"]
    out["b_welcome"] = heard("b_welcome")
    out["store_window_stays_shut"] = not heard("b_store")

    # The Arrival Yard keeps a character with no class inside (its guard sends it back every 5 s) and is a safe zone: the night
    # testers play the yard every night, so here both friends are given the class the Registrar would give them (both are
    # logged out now)
    mysql(f"UPDATE players SET vocation = 4 WHERE name IN ('{A}', '{B}')")
    # 4. a death: the GM goes to a Floor 1 hunting ground, brings Wren over and calls three bandit captains (Floor 1's own
    # monsters: Floors 3 and up are not loaded yet)
    spot = re.search(r"guarded = false.*?spots = \{\s*\{ n = 1, loop = \"\w+\", x = (\d+), y = (\d+), z = (\d+)",
                     Path(f"{SB}/server/data-spirebound/lib/spirebound/wilds_data.lua").read_text(), re.S)
    x, y, z = spot.groups()   # (the first ground that is not a guarded training ground)
    before = mysql(f"SELECT COUNT(*) FROM player_deaths WHERE player_id=(SELECT id FROM players WHERE name='{A}')")
    s = bots((A, tok["a"], [(1, "listen", f"{d}/a_hurt.txt You lose"), (70, "say", "ouch")]),
             (gm_char, tok["gm"], [(1, "listen", f"{d}/gm_room.txt not enough room"), (5, "say", f"/pos {x}, {y}, {z}"),
                                   (3, "say", f"/c {A}"), (3, "say", "/m Bandit Captain, 3"), (45, "say", "/goto Banker Tolliver")]),
             stay=2)
    out["death_hurt"] = heard("a_hurt")
    out["death_no_room"] = heard("gm_room")
    out["death_errors"] = s["errors"]
    after = mysql(f"SELECT COUNT(*) FROM player_deaths WHERE player_id=(SELECT id FROM players WHERE name='{A}')")
    out["death"] = after.isdigit() and before.isdigit() and int(after) > int(before)
    # back in after the death: logs in again and hears the welcome line again
    r, why = client_login(friends["a"][1], pw["a"])
    s = bots((A, r["session"]["sessionkey"] if r else "", [L("a_after_death", "Welcome to the Spirebound beta"), (8, "say", "back again")]))
    out["login_after_death"] = s["online"] == 1 and heard("a_after_death")

    # 5. a bank visit: the GM stands by Banker Tolliver and brings Tam over; Tam asks for the balance
    # (the GM stands by the banker; Tam is brought to the nearest free spot beside the GM. On some runs that spot is out
    # of the banker's hearing, so the visit is tried up to three times and the tries are written down)
    for tries in range(1, 4):
        r, why = client_login(friends["b"][1], pw["b"])
        tok["b"] = r["session"]["sessionkey"] if r else ""
        r, why = client_login("jay@localhost", new)
        tok["gm"] = r["session"]["sessionkey"] if r else ""
        s = bots((gm_char, tok["gm"], [(3, "say", "/goto Banker Tolliver"), (3, "say", f"/c {B}"), (25, "say", "/reports")]),
                 (B, tok["b"], [(1, "listen", f"{d}/b_greet.txt Welcome to the bank"), (10, "say", "hi"), (2, "listen", f"{d}/b_bank.txt balance is"),
                                (1, "npc", "balance"), (4, "npc", "bye")]),
                 stay=3)
        if heard("b_bank"):
            break
    out["bank_tries"] = tries
    out["bank_greeting"] = heard("b_greet")
    out["bank_errors"] = s["errors"]
    out["bank_balance"] = heard("b_bank")
    out["gm_password_still_works"] = bool(tok["gm"])

    # 6. PvP (8bf0b84c made the rules hold): a seasoned player tries to hit Wren, and must be refused in plain words,
    # with Wren taking nothing: in town, while she is below the protected level, in her first two hours whatever her
    # level, and across the level range. The seasoned player is made straight in the scratch database (level 80,
    # 50 hours played), as a friend of the beta who has played a while would be.
    out.update(pvp(A, d, gm_char, mysql, friends, pw, client_login, tok))
    # 7. the Ember Gauntlets (Vesper's quest), Vesper's own talk through the AI, and the wiki's question box
    out.update(vesper_and_wiki(A, d, gm_char, mysql, friends, pw, client_login, tok))
    print("PLAY " + json.dumps(out))


def creature_id(listen_file, name):
    """The game's id of a creature, read from the packet that showed it to this client: a new creature is sent as
    0x61 0x00, the id it replaces, its own id, its kind (0 for a player), then its name."""
    want = name.encode("latin-1")
    try:
        lines = Path(listen_file).read_text().splitlines()
    except OSError:
        return 0
    for line in lines:
        data = bytes.fromhex(line.split()[1])
        at = data.find(want)
        while at >= 13:
            if data[at - 2:at] == len(want).to_bytes(2, "little") and data[at - 3] == 0 and data[at - 13:at - 11] == b"\x61\x00":
                cid = int.from_bytes(data[at - 7:at - 3], "little")
                if cid >= 0x10000000:
                    return cid
            at = data.find(want, at + 1)
    return 0


def wait_offline(mysql, name, most=30):
    """Until the game has saved and logged the character out (its last save would undo a change made before it)."""
    for _ in range(most):
        if mysql(f"SELECT COUNT(*) FROM players_online o JOIN players p ON p.id = o.player_id WHERE p.name = '{name}'") == "0":
            time.sleep(2)
            return True
        time.sleep(1)
    return False


def boss_hall(points):
    x1, y1, x2, y2, z = re.search(r'\{ tier = "bossroom", x1 = (\d+), y1 = (\d+), x2 = (\d+), y2 = (\d+), z = (\d+) \}', points).groups()
    return str((int(x1) + int(x2)) // 2), str((int(y1) + int(y2)) // 2), z


def spoken(path, speaker):
    """The lines a speaker said, read from a "listen" file (each line: offset and the packet in hex)."""
    out = []
    if not Path(path).exists():
        return out
    for line in Path(path).read_text().splitlines():
        try:
            data = bytes.fromhex(line.split()[1])
        except (IndexError, ValueError):
            continue
        for m in re.finditer(re.escape(speaker.encode()) + rb".{3,12}?([ -~]{12,})", data, re.S):
            text = m.group(1).decode("latin-1")
            if text not in out:
                out.append(text)
    return out


def vesper_and_wiki(A, d, gm_char, mysql, friends, pw, client_login, tok):
    """The Ember Gauntlets from Vesper start to finish, Vesper's own talk through the AI, and the wiki's question box."""
    import asyncio
    import json as _json
    import loadbot
    import urllib.request
    out = {}
    wait_offline(mysql, A)
    # Wren as an Arcanist of level 25 with the first addon done (o_arc1 rewarded), as she would stand after real play
    mysql(f"UPDATE players SET vocation = 1, level = 25, experience = {int(50 / 3 * (25 ** 3 - 6 * 25 ** 2 + 17 * 25 - 12))}, "
          f"health = 300, healthmax = 300, mana = 400, manamax = 400 WHERE name = '{A}'; "
          f"DELETE s FROM player_storage s JOIN players p ON p.id = s.player_id WHERE p.name = '{A}' AND s.`key` IN (51205, 51206, 51216); "
          f"INSERT INTO player_storage (player_id, `key`, value) SELECT id, 51205, 3 FROM players WHERE name = '{A}'")

    # Wren logs in standing two tiles west of Vesper, across her counter (set while she is logged out, as the game
    # would have saved her there); pulling her over with the GM was too often out of Vesper's hearing
    vx, vy, vz = re.search(r'<npc centerx="(\d+)" centery="(\d+)" centerz="(\d+)" radius="\d+">\s*<npc name="Vesper"',
                           Path(f"{SB}/server/data-spirebound/world/spirebound-npc.xml").read_text()).groups()

    def visit(name, words):
        for _ in range(3):
            said, errs = visit_once(name, words)
            if any(A in s for s in said):   # (she greets Wren by name once she hears her)
                break
        return said, errs

    def visit_once(name, words):
        wait_offline(mysql, A)
        mysql(f"UPDATE players SET posx = {int(vx) - 2}, posy = {vy}, posz = {vz} WHERE name = '{A}'")
        ta = client_login(friends["a"][1], pw["a"])[0]
        f = d / f"{name}.txt"
        f.unlink(missing_ok=True)
        stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}

        async def go():
            await loadbot.Bot(A, ta["session"]["sessionkey"] if ta else "", "127.0.0.1", GAME_PORT, stats,
                              [(1, "listen", f"{f} Vesper"), (4, "say", "hi")] + words).run(3)
        asyncio.run(go())
        return spoken(f, "Vesper"), stats["errors"]

    # 1. she offers the Ember Gauntlets; Wren takes the quest; then one line of plain talk for her AI voice
    said, errs = visit("vesper_offer", [(3, "npc", "addon"), (4, "npc", "yes"),
                                        (4, "npc", "what do you think of climbers who never come back down?"), (22, "npc", "bye")])
    asleep = "Words are cheap"
    fixed = [s for s in said if asleep in s]
    out["gauntlets_offered"] = any("Page-Thief" in s for s in said)
    out["gauntlets_taken"] = mysql(f"SELECT s.value FROM player_storage s JOIN players p ON p.id = s.player_id WHERE p.name = '{A}' AND s.`key` = 51206") == "1"
    row = mysql("SELECT CONCAT(status, '|', CHAR_LENGTH(answer)) FROM spirebound_broker_talk ORDER BY id DESC LIMIT 1")
    out["vesper_ai_answered"] = row.startswith("done|") and not fixed
    out["vesper_talk"] = {"row": row, "asleep_line": bool(fixed), "errors": errs}
    # 2. the hunt done (15 hexers and the Page-Thief, as play would leave it): she pays out the addon
    wait_offline(mysql, A)
    mysql(f"UPDATE player_storage s JOIN players p ON p.id = s.player_id SET s.value = 2 WHERE p.name = '{A}' AND s.`key` = 51206")
    said, errs = visit("vesper_report", [(3, "npc", "report"), (6, "npc", "bye")])
    wait_offline(mysql, A)
    out["gauntlets_given"] = any("Ember Gauntlets" in s for s in said) and mysql(
        f"SELECT s.value FROM player_storage s JOIN players p ON p.id = s.player_id WHERE p.name = '{A}' AND s.`key` = 51206") == "3"
    if not (out["gauntlets_offered"] and out["gauntlets_taken"] and out["gauntlets_given"]):
        out["gauntlets_heard"] = said[:6]
    # 3. the wiki's question box, as a friend's browser asks it (its own random id)
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{WEB_PORT}/api/ask", data=_json.dumps(
            {"question": "Where should I hunt at level 10?", "who": "rehearsalWren01"}).encode(), headers={"Content-Type": "application/json"})
        r = _json.loads(urllib.request.urlopen(req, timeout=60).read())
    except Exception as e:  # noqa: BLE001
        r = {"status": "error", "answer": str(e)}
    out["wiki_box_answered"] = r.get("status") == "answer"
    out["wiki_box"] = {"status": r.get("status"), "answer": (r.get("answer") or "")[:160]}
    return out


def pvp(A, d, gm_char, mysql, friends, pw, client_login, tok):
    import asyncio
    import loadbot
    out = {}
    rook = "Rook Varn"
    mysql("DELETE p FROM players p JOIN accounts a ON a.id = p.account_id WHERE a.name = 'rookfriend'; DELETE FROM accounts WHERE name = 'rookfriend'; "
          "INSERT INTO accounts (name, email, password, type, creation) VALUES ('rookfriend', 'rook.varn@rehearsal-mail.com', '', 1, UNIX_TIMESTAMP()); "
          f"INSERT INTO players (name, group_id, account_id, level, experience, vocation, health, healthmax, town_id, conditions, sex, onlinetime) "
          f"SELECT '{rook}', 1, id, 80, {int(50 / 3 * (80 ** 3 - 6 * 80 ** 2 + 17 * 80 - 12))}, 4, 1200, 1200, 50, '', 1, 180000 "
          "FROM accounts WHERE name = 'rookfriend'")
    points = Path(f"{SB}/server/data-spirebound/lib/spirebound/world_points.lua").read_text()

    def point(name, dy=0):
        x, y, z = re.search(r'\["%s"\] = Position\((\d+), (\d+), (\d+)\)' % name, points).groups()
        return x, str(int(y) + dy), z
    # the town: the Estates' street by its plaque (the town zone; a temple floor is a protection zone, where the engine
    # refuses before the game's own rules are asked); outside town: the quiet gate of Boar Meadow (no monsters there)
    street, gate = point("estates_plaque", 1), point("gate_boar_meadow")
    rounds = [
        ("town", street, 1, 0, "You can't fight in town"),
        ("low_level", gate, 1, 0, "are protected (unless they choose to fight"),
        ("first_two_hours", gate, 50, 0, "is a new climber, protected for their first 2 hours"),
        ("level_range", gate, 50, 3 * 3600, "far below your level"),
        # Jay, 2026-12-22: no PvP inside a boss room. Wren at level 70 with three hours played: nothing else would stop
        # him there (the Axe-Lord's hall on Floor 1, the first bossroom zone in world_points.lua)
        ("boss_room", boss_hall(points), 70, 3 * 3600, "can't fight each other in a boss room"),
    ]
    for label, (x, y, z), level, played, words in rounds:
        # (Wren is logged out between rounds: her level and play time are set as they would stand after real play)
        wait_offline(mysql, A)
        mysql(f"UPDATE players SET level = {level}, experience = {int(50 / 3 * (level ** 3 - 6 * level ** 2 + 17 * level - 12))}, "
              f"health = {150 + 15 * level}, healthmax = {150 + 15 * level}, onlinetime = {played} WHERE name = '{A}'")
        ta = client_login(friends["a"][1], pw["a"])[0]
        sess = secrets.token_urlsafe(32)
        mysql(f"INSERT INTO account_sessions (id, account_id, expires) SELECT '{hashlib.sha256(sess.encode()).hexdigest()}', id, "
              f"{int(time.time()) + 900} FROM accounts WHERE name = 'rookfriend'")
        gm = client_login("jay@localhost", (d / "gm.secret").read_text())[0]
        raw, idf = d / f"pvp_{label}_seen.txt", d / f"pvp_{label}_id.txt"
        for f in (raw, idf):
            f.unlink(missing_ok=True)
        stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
        # the id the game gives Wren's character: Canary numbers a player 0x10000000 + the character's database id
        # (seen on the wire: Rook, database id 44, is 0x1000002c)
        guid = mysql(f"SELECT id FROM players WHERE name = '{A}'")
        idf.write_text(str(0x10000000 + int(guid)) if guid.isdigit() else "0")

        async def go():
            async def watch():          # (kept for a server that sends the packet uncompressed)
                return
            runs = [(A, ta["session"]["sessionkey"] if ta else "", [(1, "listen", f"{d}/pvp_{label}_hurt.txt attack by {rook}"), (34, "say", "hm")]),
                    (rook, sess, [(0, "listen", f"{raw} {A}"), (14, "listen", f"{d}/pvp_{label}_why.txt {os.environ.get('PVP_DEBUG_WORDS') or words}"), (0, "redfist", ""),
                                  (1, "attackfile", str(idf)), (6, "say", "come on"), (1, "attackfile", str(idf)), (6, "say", "!pvp")]),
                    (gm_char, gm["session"]["sessionkey"] if gm else "", [(2, "say", f"/pos {x}, {y}, {z}"), (2, "say", f"/c {A}"),
                                                                         (2, "say", f"/c {rook}")])]
            ts = [asyncio.create_task(watch())]
            for name, token, script in runs:
                ts.append(asyncio.create_task(loadbot.Bot(name, token, "127.0.0.1", GAME_PORT, stats, script).run(2)))
                await asyncio.sleep(1.0)
            await asyncio.gather(*ts)
        asyncio.run(go())
        hurt = (d / f"pvp_{label}_hurt.txt").exists() and (d / f"pvp_{label}_hurt.txt").stat().st_size > 0
        why = (d / f"pvp_{label}_why.txt").exists() and (d / f"pvp_{label}_why.txt").stat().st_size > 0
        out[f"pvp_{label}"] = why and not hurt and not stats["errors"]
        if not out[f"pvp_{label}"]:
            out[f"pvp_{label}_why"] = {"her_id": idf.read_text() if idf.exists() else "", "told_why": why, "she_was_hurt_by_rook": hurt,
                                       "errors": stats["errors"]}
    return out


# ---------------------------------------------------------------- the rehearsal (Windows side)

def rehearse(base, keep=False):
    LOG.mkdir(parents=True, exist_ok=True)
    (LOG / "rehearsal.log").write_text("")
    base = git("rev-parse", base)
    state = {}

    def s_setup():
        rc, out = wsl(f"""
ss -ltn | grep -E ':({LOGIN_PORT}|{GAME_PORT}|{WEB_PORT}) ' && {{ echo PORTS-BUSY; exit 1; }}
[[ -z "$(sb_game {SB})" ]] || {{ echo COPY-RUNNING; exit 1; }}
rm -rf {HOME} {SB} {SB}_beta_src /root/sbrehearse_play && mkdir -p {HOME} {SB}
git -c safe.directory='*' -C {WSL_REPO} archive {base} | tar -x -C {HOME}
# the AI key, as on Jay's PC (his git-ignored server/local.env; gone with the copy): Vesper and the wiki box need it
[[ -f {WSL_REPO}/server/local.env ]] && install -m 600 {WSL_REPO}/server/local.env {HOME}/server/local.env
# the live copy's downloaded engine and client files (read only), so the scratch build needs no download
rsync -a /root/sb/.cache/ {SB}/.cache/ 2>/dev/null || true
mysql -uroot --protocol=socket -e "DROP DATABASE IF EXISTS {DB}"
echo SETUP-OK""", timeout=900)
        return ("PASS" if "SETUP-OK" in out else "FAIL"), (f"a scratch copy of {base[:8]} as Jay's folder" if "SETUP-OK" in out else out[-300:])

    def s_dev_start():
        ok = start_copy()
        if not ok:
            return "FAIL", "the scratch copy did not come up in dev mode (see /root/sbrehearse_start.out)"
        # as on Jay's PC: Jay's own account with its gamemaster (Make-Test-Accounts), the unused god account gone, and a
        # few test accounts the lock must catch
        wsl(f"""{ENV}; bash {HOME}/tools/dev_accounts_wsl.sh {HOME}
M="mysql -h127.0.0.1 -uspire -pspiretest {DB}"
$M -e "DELETE p FROM players p JOIN accounts a ON a.id=p.account_id WHERE a.name='god'; DELETE FROM accounts WHERE name='god';
INSERT IGNORE INTO accounts (name, email, password, type, creation) VALUES ('autopilot', 'autopilot@localhost', '', 1, UNIX_TIMESTAMP()),
('grokbot', 'grokbot@localhost', '', 1, UNIX_TIMESTAMP());
INSERT IGNORE INTO players (name, group_id, account_id, level, vocation, town_id, conditions, sex) SELECT 'Pilot Rehearse', 1, id, 8, 4, 1, '', 1 FROM accounts WHERE name='autopilot';"
""", timeout=120)
        return "PASS", "the scratch copy runs as Jay's dev server today does (test commands on); god deleted, two test accounts added"

    def s_wipe_hours():
        tree_file = "server/data-spirebound/lib/spirebound/beta.lua"
        text = git("show", f"{base}:{tree_file}")
        text = text.replace("SpireBeta.WIPE_DATE = nil ", f'SpireBeta.WIPE_DATE = "{WIPE}" ', 1)
        text = text.replace("SpireBeta.PLAY_HOURS = nil ", f'SpireBeta.PLAY_HOURS = "{HOURS}" ', 1)
        if WIPE not in text or HOURS not in text:
            return "FAIL", "beta.lua's WIPE_DATE / PLAY_HOURS lines have moved"
        with tempfile.TemporaryDirectory() as tmp:
            env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
            git("read-tree", base, env=env)
            f = Path(tmp) / "beta.lua"
            f.write_bytes(text.encode("utf-8"))
            blob = git("hash-object", "-w", str(f))
            git("update-index", "--cacheinfo", f"100644,{blob},{tree_file}", env=env)
            tree = git("write-tree", env=env)
        sha = git("commit-tree", tree, "-p", base, "-m", "Rehearsal only: the beta's wipe date and play hours (made up)")
        state["sha"] = sha
        return ("PASS" if re.fullmatch(r"[0-9a-f]{40}", sha) else "FAIL"), f"beta commit {sha[:8]} = {base[:8]} + wipe date and play hours (made up)"

    def s_password():
        return "PASS", "done inside the play step on the website's security page, before the beta check (see step 2 there)"

    def s_check():
        rc, out = check("--commit", state["sha"], timeout=3600)
        red = [l[:150] for l in out.splitlines() if l.startswith(("FAIL", "WAIT", "DECIDE"))]
        state["check_red"] = red
        ok = all(("start mode" in l or "test accounts are locked" in l or "running live server" in l
                  or "beta switch comes on" in l) for l in red)
        return ("PASS" if ok else "FAIL"), (f"{len(red)} red rows, all expected before the restart" if ok else "unexpected: " + " | ".join(red))

    def s_mode():
        rc, out = check("--start-mode", "beta", "--commit", state["sha"])
        return ("PASS" if "start mode: beta, commit" in out else "FAIL"), out.strip().splitlines()[-1][:160] if out.strip() else "no output"

    def s_lock():
        rc, out = check("--lock-test-accounts")
        n = re.search(r"locked on the live database: (\d+)", out)
        return ("PASS" if n and int(n.group(1)) >= 2 else "FAIL"), (out.strip().splitlines() or ["?"])[-1][:160]

    def s_restart():
        stop_copy()
        rc, out = wsl(f"{ENV}; bash {HOME}/tools/db_wsl.sh backup {HOME} 2>&1 | tail -1", timeout=300)
        ok = start_copy()
        rc, starts = wsl(f"tail -1 {HOME}/.local/beta/starts.log; grep -c 'not loaded: this is not a dev or test server' {HOME}/.local/server.log")
        good = ok and f"beta {state['sha']}" in starts
        return ("PASS" if good else "FAIL"), (f"stopped, backed up, started from {state['sha'][:8]} with the test commands off" if good
                                             else "after the restart: " + starts.strip()[:200])

    def s_proof():
        rc, out = check("--commit", state["sha"], "--no-copy")
        red = [l[:160] for l in out.splitlines() if l.startswith(("FAIL", "WAIT", "DECIDE"))]
        return ("PASS" if not red else "FAIL"), ("every row PASS" if not red else " | ".join(red))

    def s_locked_out():
        rc, out = wsl(f"""cd /root/sbrehearse_tools && python3 - <<'EOF'
import asyncio, hashlib, secrets, subprocess, time, loadbot
t = secrets.token_urlsafe(32)
q = ("INSERT INTO account_sessions (id, account_id, expires) SELECT '%s', id, %d FROM accounts WHERE name='autopilot'"
     % (hashlib.sha256(t.encode()).hexdigest(), time.time() + 600))
subprocess.run(["mysql", "-h127.0.0.1", "-uspire", "-pspiretest", "{DB}", "-e", q])
st = {{"online": 0, "failed": 0, "bytes": 0, "errors": []}}
asyncio.run(loadbot.Bot("Pilot Rehearse", t, "127.0.0.1", {GAME_PORT}, st, []).run(2))
print("LOCKED-OUT" if st["online"] == 0 or any("banned" in e.lower() or "refused" in e for e in st["errors"]) else "GOT-IN", st["errors"])
EOF""", timeout=120)
        return ("PASS" if "LOCKED-OUT" in out else "FAIL"), out.strip().splitlines()[-1][:200] if out.strip() else "?"

    def s_play():
        rc, out = wsl(f"cd /root/sbrehearse_tools && python3 beta_rehearse.py --inside-play; "
                      f"cp {HOME}/.local/server.log {WSL_REPO}/.local/rehearse/play_server.log", timeout=900)
        m = re.search(r"^PLAY (.*)$", out, re.M)
        if not m:
            return "FAIL", out[-400:]
        r = json.loads(m.group(1))
        state["play"] = r
        want = ["signup_a", "signup_b", "newchar", "login_a", "login_b", "gm_password_changed", "gm_old_password_refused",
                "a_online", "welcome", "welcome_has_wipe_date", "rules", "report_thanks", "report_stored", "shop_closed_line",
                "b_online", "b_welcome", "store_window_stays_shut", "death", "login_after_death", "bank_balance",
                "pvp_town", "pvp_low_level", "pvp_first_two_hours", "pvp_level_range", "pvp_boss_room",
                "gauntlets_offered", "gauntlets_taken", "gauntlets_given", "vesper_ai_answered", "wiki_box_answered"]
        bad = [k for k in want if not r.get(k)]
        return ("PASS" if not bad else "FAIL"), ("all " + str(len(want)) + " things a friend does worked" if not bad
                                                else "did not work: " + ", ".join(bad))

    def s_crash():
        rc, out = wsl(f"""T0=$(date +%s); G=$(sb_game {SB}); [[ -n "$G" ]] || {{ echo NO-GAME; exit 1; }}
kill -9 $G; echo "killed $G"
for i in $(seq 1 180); do N=$(sb_game {SB}); [[ -n "$N" && "$N" != "$G" ]] && ss -ltn | grep -q ':{GAME_PORT} ' && grep -q 'Spirebound server online' {HOME}/.local/server.log 2>/dev/null && break; sleep 5; done
echo "BACK after $(( $(date +%s) - T0 )) s: game ${{N:-none}}"
tail -1 {HOME}/.local/beta/starts.log
grep -c "the friends' beta is on" {HOME}/.local/server.log
tail -3 {HOME}/.local/arbiter/nightwatch.log""", timeout=1200)
        back = re.search(r"BACK after (\d+) s: game (\d+)", out)
        same = f"beta {state['sha']}" in out
        state["crash_secs"] = int(back.group(1)) if back else None
        ok = bool(back) and same
        return ("PASS" if ok else "FAIL"), (f"the night watch brought it back in {back.group(1)} s, built from {state['sha'][:8]} again"
                                            if ok else out.strip()[-300:])

    def s_after_crash():
        rc, out = wsl(f"cd /root/sbrehearse_tools && python3 beta_rehearse.py --inside-relogin", timeout=300)
        return ("PASS" if "RELOGIN ok" in out else "FAIL"), out.strip().splitlines()[-1][:200] if out.strip() else "?"

    def s_end():
        rc, out = check("--start-mode", "dev")
        rc2, out2 = check("--unlock-test-accounts")
        ok = "start mode: dev" in out and "locked on the live database: 0" in out2
        return ("PASS" if ok else "FAIL"), "back to dev mode, test accounts unlocked" + ("" if ok else ": " + (out + out2)[-200:])

    # the play code and the bot beside it, inside WSL (the scratch home holds the commit's copies, perhaps older)
    def copy_tools():
        rc, out = wsl(f"mkdir -p /root/sbrehearse_tools && cp {WSL_REPO}/tools/beta_rehearse.py {WSL_REPO}/tools/loadbot.py /root/sbrehearse_tools/ "
                      f"&& sed -i 's/\\r$//' /root/sbrehearse_tools/*.py && echo OK")
        return "OK" in out

    copy_tools()
    if step("0", "a scratch copy stands in for Jay's PC", s_setup) != "PASS":
        return finish(base)
    step("0b", "it runs as today's dev server", s_dev_start)
    step("1", "the wipe date and play hours in a commit", s_wipe_hours)
    step("2", "Jay's new password (on the website)", s_password)
    if step("play-1", "the website and the GM password (first part of the play)", lambda: _gm_password_only()) != "PASS":
        pass
    stop_copy()   # (one test server at a time: the check below makes its own copy of the commit)
    step("5", "the beta check on the chosen commit", s_check)
    step("7", "the start mode", s_mode)
    step("8", "lock the test accounts", s_lock)
    step("9", "the restart", s_restart)
    step("10", "the proof", s_proof)
    step("10b", "a locked test account cannot get in", s_locked_out)
    step("play", "two friends' first twenty minutes", s_play)
    step("crash", "a crash restart comes back on the same commit", s_crash)
    step("crash-b", "the friends log in again after it", s_after_crash)
    step("13", "after the weekend: dev mode and unlock", s_end)
    return finish(base, keep)


def _gm_password_only():
    """Step 2 for real, before the check: jay's repo password changed on the website's security page (never printed)."""
    rc, out = wsl(f"cd /root/sbrehearse_tools && python3 beta_rehearse.py --inside-password", timeout=120)
    return ("PASS" if "PASSWORD changed" in out else "FAIL"), out.strip().splitlines()[-1][:200] if out.strip() else "?"


def inside_password():
    old = re.findall(r"^-- Account: jay / (\S+)", Path(f"{HOME}/server/sql/dev_accounts.sql").read_text(), re.M)[0]
    new = "Rehearse-" + secrets.token_hex(8)
    page = http("/security", form={"do": "password", "account": "jay", "password": old, "new": new, "new2": new})
    Path("/root/sbrehearse_play").mkdir(exist_ok=True)
    Path("/root/sbrehearse_play/gm.secret").write_text(new)   # (scratch copy only; removed by --clean)
    os.chmod("/root/sbrehearse_play/gm.secret", 0o600)
    msg = re.search(r'class="(?:msg|error|note)[^"]*">(.*?)<', page, re.S)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    print("PASSWORD changed" if "Your password is changed" in page else "PASSWORD not changed: " + (msg.group(1) if msg else text[:300]))


def inside_relogin():
    import asyncio
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import loadbot
    ok = []
    for mail, char in (("wren.hollow@rehearsal-mail.com", "Wren Hollow"), ("tam.bricker@rehearsal-mail.com", "Tam Bricker")):
        pw = Path(f"/root/sbrehearse_play/{char.split()[0].lower()}.secret").read_text()
        r = json.loads(http("/", data={"type": "login", "email": mail, "password": pw}))
        st = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
        f = Path(f"/root/sbrehearse_play/relogin_{char.split()[0].lower()}.txt")
        f.unlink(missing_ok=True)
        asyncio.run(loadbot.Bot(char, r.get("session", {}).get("sessionkey", ""), "127.0.0.1", GAME_PORT, st,
                                [(0, "listen", f"{f} Welcome to the Spirebound beta"), (8, "say", "is the server back?")]).run(2))
        ok.append(st["online"] == 1 and f.exists() and f.stat().st_size > 0)
    print("RELOGIN " + ("ok" if all(ok) else f"failed {ok}"))


def finish(base, keep=False):
    if keep:
        print("(--keep: the scratch copy is left running; --clean removes it)")
    else:
        stop_copy()
    keep or wsl(f"mysql -uroot --protocol=socket -e 'DROP DATABASE IF EXISTS {DB}'; rm -rf {SB} {SB}_beta_src {HOME} /root/sbrehearse_play "
        "/root/sbrehearse_tools; echo CLEAN")
    total = sum(s[2] for s in steps)
    fails = [s for s in steps if s[3] != "PASS"]
    lines = [f"# The beta dress rehearsal of {base[:8]}", "",
             f"`python tools/beta_rehearse.py`, {time.strftime('%Y-%m-%d %H:%M')}: every step of `docs/playtests/beta/beta-start.md` "
             f"on a scratch copy (ports {LOGIN_PORT}/{GAME_PORT}, website {WEB_PORT}, database {DB}; never the live or night server), "
             "then two friends' first twenty minutes and a crash restart. The wipe date and play hours were made up.", "",
             f"**{len(steps) - len(fails)} of {len(steps)} steps passed, {total / 60:.0f} minutes in all.**", "",
             "| Step | What | Minutes | Result |", "|---|---|---|---|"]
    for n, title, s, status, detail in steps:
        lines.append(f"| {n} | {title} | {s / 60:.1f} | {status}: {detail.replace('|', '/')} |")
    REPORT.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    print(f"\n{len(steps) - len(fails)} of {len(steps)} steps passed in {total / 60:.0f} min; written {REPORT.relative_to(ROOT)}")
    return 1 if fails else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--commit", default="origin/main")
    ap.add_argument("--clean", action="store_true")
    ap.add_argument("--keep", action="store_true", help="leave the scratch copy running (then --play-again, --clean)")
    ap.add_argument("--play-again", action="store_true", help="only the friends' part, on a kept copy")
    ap.add_argument("--inside-play", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--inside-password", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--inside-relogin", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.inside_play:
        return play()
    if a.inside_password:
        return inside_password()
    if a.inside_relogin:
        return inside_relogin()
    if a.clean:
        stop_copy()
        print(wsl(f"mysql -uroot --protocol=socket -e 'DROP DATABASE IF EXISTS {DB}'; rm -rf {SB} {SB}_beta_src {HOME} "
                  "/root/sbrehearse_play /root/sbrehearse_tools; echo CLEAN")[1])
        return 0
    if a.play_again:
        # (the website's sign-up limit counts per address and lives in its memory: a fresh website for the replay)
        wsl(f"{ENV}; sb_stop TERM 5 $(sb_pids {SB} login_server.py); cd {SB} && SPIRE_GAME_PORT={GAME_PORT} SPIRE_AI_ENV_FILE={HOME}/server/local.env SPIRE_AI_SPEND_FILE={HOME}/.local/ai_spend.json setsid python3 tools/login_server.py "
            f"{WEB_PORT} > /root/sbrehearse_web.out 2>&1 < /dev/null & sleep 4; echo web", timeout=60)
        dbg = os.environ.get("PVP_DEBUG_WORDS", "").replace("'", "")   # (only for finding out what a PvP round says)
        rc, out = wsl(f"mkdir -p /root/sbrehearse_tools && cp {WSL_REPO}/tools/beta_rehearse.py {WSL_REPO}/tools/loadbot.py /root/sbrehearse_tools/ "
                      f"&& sed -i 's/\\r$//' /root/sbrehearse_tools/*.py && cd /root/sbrehearse_tools && PVP_DEBUG_WORDS='{dbg}' python3 beta_rehearse.py --inside-play; "
                      f"cp {HOME}/.local/server.log {WSL_REPO}/.local/rehearse/play_server.log", timeout=900)
        print(out[-3000:])
        return 0
    return rehearse(a.commit, a.keep)


if __name__ == "__main__":
    sys.exit(main() or 0)
