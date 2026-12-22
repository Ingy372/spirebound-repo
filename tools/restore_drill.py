#!/usr/bin/env python3
"""BT5: the restore drill and the season wipe rehearsal, on scratch databases and a TEST copy of the server only.

    python3 tools/restore_drill.py [backup.zip]      (inside WSL, as root, from a test copy whose .build/server is
                                                      built and listens on its own ports; never the live server)

What it does, each step timed:
  1. restores the newest backup in the repo's backups/ (or the one given) into the scratch database
     spirebound_drill_a, the way tools/db_wsl.sh restores (unzip, load the dump);
  2. boots the test copy on it; the backup's own character with the most depot items logs in and out over the real
     protocol, and a test character (Loadbot 991) takes a gold house, drops a rope in it, puts gold in the bank;
     the server shuts down (it saves players and houses);
  3. backs that database up the way tools/db_wsl.sh does (mysqldump --single-transaction --routines, zipped; into a
     scratch folder, never backups/, whose rotation deletes old files) and restores it into spirebound_drill_b;
  4. boots on the restored copy: the house is still owned, the rope still lies in it, the bank still holds the gold,
     and the real character's backpack, depot and bank are as the backup had them;
  5. rehearses the season wipe (server/data-spirebound/season_wipe.sql) on spirebound_drill_b and lists, table by
     table, what it removed and what it kept; then boots on the wiped copy and logs a new character in on a kept
     account.
Nothing touches the game's own database (`spirebound`) or the backups folder (read only).
"""
from __future__ import annotations

import asyncio
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import loadbot  # noqa: E402
from loadtest import B, Server, env, make_bots, sql  # noqa: E402

REPO = Path(os.environ.get("SPIRE_REPO", "/mnt/c/Users/Muth3/Desktop/spirebound-repo"))   # where the backups are
DB_A, DB_B = "spirebound_drill_a", "spirebound_drill_b"
BOT = "Loadbot 991"
HOUSE, GOLD = 30, 12345
WIPE_SQL = ROOT / "server" / "data-spirebound" / "season_wipe.sql"
TIMES: list[tuple[str, float]] = []
ROOT_MYSQL = ["mysql", "--protocol=socket", "-uroot"]   # as tools/db_wsl.sh: the database's own root, by its socket
ROOT_ENV = {k: v for k, v in os.environ.items() if not k.startswith("MYSQL")}   # (MYSQL_HOST would force a network login)


def root_sql(text, db=None):
    r = subprocess.run(ROOT_MYSQL + ["-N"] + ([db] if db else []), input=text, capture_output=True, text=True, env=ROOT_ENV)
    if r.returncode:
        raise SystemExit("database error: " + r.stderr[:400])
    return r.stdout


def guard(db):
    if db == "spirebound" or not db.startswith("spirebound_drill"):
        raise SystemExit(f"refusing: {db} is not a drill database")


class step:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        self.t = time.time()
        print(f"--- {self.name}", flush=True)

    def __exit__(self, *a):
        TIMES.append((self.name, time.time() - self.t))
        print(f"    ({time.time() - self.t:.1f} s)", flush=True)


def restore(zip_path, db):
    guard(db)
    root_sql(f"DROP DATABASE IF EXISTS `{db}`; CREATE DATABASE `{db}`; "
             f"GRANT ALL PRIVILEGES ON `{db}`.* TO 'spire'@'localhost'; GRANT ALL PRIVILEGES ON `{db}`.* TO 'spire'@'127.0.0.1';")
    with tempfile.TemporaryDirectory() as tmp:
        zipfile.ZipFile(zip_path).extractall(tmp)
        dump = next(Path(tmp).glob("*.sql"))
        text = dump.read_text(errors="replace")
        if re.search(r"^\s*(USE|CREATE DATABASE)\b", text, re.M | re.I):
            raise SystemExit("refusing: the dump names a database of its own")
        with open(dump, "rb") as f:
            r = subprocess.run(ROOT_MYSQL + [db], stdin=f, capture_output=True, env=ROOT_ENV)
        if r.returncode:
            raise SystemExit("restore failed: " + r.stderr.decode()[:400])


def backup(db, out_dir):
    """The same dump as tools/db_wsl.sh backup, into a scratch folder."""
    guard(db)
    f = Path(out_dir) / f"{db}_{time.strftime('%Y-%m-%d_%H-%M-%S')}.sql"
    with open(f, "wb") as fh:
        subprocess.run(["mysqldump", "--protocol=socket", "-uroot", "--single-transaction", "--routines", db], stdout=fh, check=True, env=ROOT_ENV)
    with zipfile.ZipFile(str(f) + ".zip", "w", zipfile.ZIP_DEFLATED) as z:
        z.write(f, f.name)
    f.unlink()
    return Path(str(f) + ".zip")


def tables(db):
    names = root_sql(f"SELECT table_name FROM information_schema.tables WHERE table_schema = '{db}' AND table_type = 'BASE TABLE' ORDER BY 1").split()
    out = {}
    for t in names:
        out[t] = int(root_sql(f"SELECT COUNT(*) FROM `{t}`", db).strip())
    return out


def kv_groups(db):
    rows = root_sql("SELECT SUBSTRING_INDEX(key_name, '.', 1), COUNT(*) FROM kv_store GROUP BY 1 ORDER BY 1", db)
    return {a: int(b) for a, b in (line.split("\t") for line in rows.splitlines() if line)}


def character(db, pid):
    """The parts of a character a restore must bring back: bank, backpack and worn items, depot, inbox, stash."""
    def digest(q):
        return hashlib.md5(root_sql(q, db).encode()).hexdigest()[:10]
    bal, lvl, exp = root_sql(f"SELECT balance, level, experience FROM players WHERE id = {pid}", db).split()
    return {
        "bank": int(bal), "level": int(lvl), "experience": int(exp),
        "items": int(root_sql(f"SELECT COUNT(*) FROM player_items WHERE player_id = {pid}", db)),
        "items_digest": digest(f"SELECT pid, sid, itemtype, count, HEX(attributes) FROM player_items WHERE player_id = {pid} ORDER BY sid"),
        "depot": int(root_sql(f"SELECT COUNT(*) FROM player_depotitems WHERE player_id = {pid}", db)),
        "depot_digest": digest(f"SELECT pid, sid, itemtype, count, HEX(attributes) FROM player_depotitems WHERE player_id = {pid} ORDER BY sid"),
        "inbox": int(root_sql(f"SELECT COUNT(*) FROM player_inboxitems WHERE player_id = {pid}", db)),
        "stash": int(root_sql(f"SELECT COUNT(*) FROM player_stash WHERE player_id = {pid}", db)),
        "_types": sorted(root_sql(f"SELECT itemtype FROM player_items WHERE player_id = {pid}", db).split()),
    }


def changes(a, b):
    """What differs between two character() records, with the item types gained and lost."""
    out = {k: (a[k], b[k]) for k in a if not k.startswith("_") and a[k] != b[k]}
    if a["_types"] != b["_types"]:
        from collections import Counter
        ca, cb = Counter(a["_types"]), Counter(b["_types"])
        out["items gained"] = sorted((cb - ca).elements())
        out["items lost"] = sorted((ca - cb).elements())
    return out


def session_for(e, db, account_id):
    token = hashlib.sha256(os.urandom(16)).hexdigest()
    hexid = "0x" + hashlib.sha256(token.encode()).hexdigest().encode().hex()
    sql(e, db, f"DELETE FROM account_sessions WHERE account_id = {account_id};\n"
               f"INSERT INTO account_sessions (id, account_id, expires) VALUES ({hexid}, {account_id}, {int(time.time()) + 86400});\n")
    return token


def point_at(db):
    guard(db)
    cfg = B / "config.lua"
    text = cfg.read_text()
    if re.search(r"^gameProtocolPort\s*=\s*7172\b", text, re.M) or str(B).startswith("/mnt/"):
        raise SystemExit("refusing: this is not a test copy on its own ports")
    cfg.write_text(re.sub(r'^mysqlDatabase\s*=.*$', f'mysqlDatabase = "{db}"', text, flags=re.M))


def port():
    return int(re.search(r"^gameProtocolPort\s*=\s*(\d+)", (B / "config.lua").read_text(), re.M).group(1))


# the boot test's own allow-list (tools/test_boot.sh), and the bosstiary's echo of the boosted boss it lists
_m = re.search(r"^ALLOW='([^']*)'", (ROOT / "tools" / "test_boot.sh").read_text(), re.M)
ALLOW = (_m.group(1) if _m else "key.pem not found") + "|parseSendBosstiarySlots\\] The boosted boss name is empty"


def rv(srv, what, name):
    for _t, line in srv.lines:
        m = re.search(r"\[LOADTEST\] rv %s %s (.*)" % (what, re.escape(name)), line)
        if m:
            return {k: (int(v) if re.fullmatch(r"-?\d+", v) else v) for k, v in re.findall(r"(\w+)=(\S+)", m.group(1))}
    return None


async def play(db, bots):
    """bots: list of (name, token, script). Boots on db, plays each in turn, shuts the server down (it saves)."""
    point_at(db)
    plan_file = ROOT / ".build" / "loadtest_plan.txt"
    plan_file.write_text("")
    srv = Server(env(), plan_file)
    t = time.time()
    if not srv.wait_online():
        srv.stop()
        raise SystemExit(f"server did not start on {db} (see .build/loadtest.log)")
    boot = time.time() - t
    stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}
    try:
        for name, token, script in bots:
            await loadbot.Bot(name, token, "127.0.0.1", port(), stats, script).run(4)
            await asyncio.sleep(2)
    finally:
        t = time.time()
        srv.stop()
        stop = time.time() - t
    srv.poll_log()
    logged = srv.log.read_text(errors="replace")
    print(f"    boot {boot:.0f} s, shut down {stop:.0f} s; logins {stats['online']}, failed {stats['failed']} {stats['errors'][:3]}")
    errors = [ln for ln in logged.splitlines() if re.search(r"\[(error|critical)\]", ln) and not re.search(ALLOW, ln)]
    return srv, stats, logged, errors, boot, stop


def main():
    zip_path = Path(sys.argv[1]) if len(sys.argv) > 1 else max((REPO / "backups").glob("spirebound_*.sql.zip"), key=lambda p: p.stat().st_mtime)
    e = env()
    results = []
    own_db = re.search(r'^mysqlDatabase\s*=\s*"([^"]*)"', (B / "config.lua").read_text(), re.M).group(1)
    try:
        return drill(zip_path, e, results)
    finally:   # the test copy back on its own test database
        cfg = B / "config.lua"
        cfg.write_text(re.sub(r'^mysqlDatabase\s*=.*$', f'mysqlDatabase = "{own_db}"', cfg.read_text(), flags=re.M))


def drill(zip_path, e, results):

    def check(name, good, detail):
        results.append((name, good, detail))
        print(f"    {'PASS' if good else 'FAIL'}  {name}: {detail}", flush=True)

    print(f"backup: {zip_path.name} ({zip_path.stat().st_size // 1024} KB)")
    with step("1. restore the backup into a scratch database"):
        restore(zip_path, DB_A)
        orig = tables(DB_A)
        check("every table back", len(orig) > 50 and orig.get("players", 0) > 0, f"{len(orig)} tables, {orig['players']} characters, {orig['accounts']} accounts")
    row = root_sql("SELECT p.id, p.name, p.account_id FROM players p WHERE p.group_id < 4 ORDER BY "
                   "(SELECT COUNT(*) FROM player_depotitems d WHERE d.player_id = p.id) DESC, p.balance DESC LIMIT 1", DB_A).split("\t")
    real_id, real_name, real_acc = int(row[0]), row[1], int(row[2])
    real_before = character(DB_A, real_id)
    print(f"    the backup's character with the most in its depot: {real_name} " + str({k: v for k, v in real_before.items() if not k.startswith("_")}))

    with step("2. boot on the restored copy; a real character and a house-owning test character play"):
        sql(e, DB_A, f"DELETE FROM players WHERE name = '{BOT}';")
        _rows, logins = make_bots(e, DB_A, [(991, "starter_west")], level=20)
        bot_token = logins[0][1]
        real_token = session_for(e, DB_A, real_acc)
        srv, stats, log, errors, boot_a, _ = asyncio.run(play(DB_A, [
            (real_name, real_token, [(3, "say", "hi")]),
            (BOT, bot_token, [(3, "say", f"/hs owngold {HOUSE}"), (1, "say", f"/hs gold {GOLD}"), (1, "say", f"/hs drop {HOUSE}"),
                              (1, "say", "/hs save"), (1, "say", f"/hs house {HOUSE}"), (1, "say", f"/hs tile {HOUSE}")])]))
        check(f"{real_name} logged in on the restored copy", f"{real_name} has logged in" in log, "server log")
        h = rv(srv, "hshouse", BOT) or {}
        tl = rv(srv, "hstile", BOT) or {}
        check(f"test character owns house {HOUSE} with a rope in it and {GOLD} in the bank",
              h.get("owner") == 1 and h.get("bank") == GOLD and tl.get("ropes", 0) >= 1, f"house {h}, tile {tl}")
        real_after_a = character(DB_A, real_id)
        login_change = changes(real_before, real_after_a)
        lost = [k for k in ("bank", "depot", "depot_digest", "level", "experience") if k in login_change] + (["items"] if login_change.get("items lost") else [])
        check(f"{real_name} kept everything through a login and a save (bank, depot, backpack)", not lost,
              f"changed: {login_change or 'nothing'}")
        bot_id = int(root_sql(f"SELECT id FROM players WHERE name = '{BOT}'", DB_A))
        owner_db = root_sql(f"SELECT owner FROM houses WHERE id = {HOUSE}", DB_A).strip()
        tiles_db = root_sql(f"SELECT COUNT(*) FROM tile_store WHERE house_id = {HOUSE}", DB_A).strip()
        check("the house saved to the database", owner_db == str(bot_id) and tiles_db != "0", f"owner {owner_db} (test character {bot_id}), saved tiles {tiles_db}")

    with tempfile.TemporaryDirectory(prefix="bt5_backups_") as scratch:
        with step("3. back up the scratch database (as db_wsl.sh does) and restore it into a second one"):
            t = time.time()
            z = backup(DB_A, scratch)
            took_backup = time.time() - t
            t = time.time()
            restore(z, DB_B)
            took_restore = time.time() - t
            print(f"    backup {took_backup:.1f} s ({z.stat().st_size // 1024} KB), restore {took_restore:.1f} s")
            mid = tables(DB_A)
            again = tables(DB_B)
            diff = {t: (mid[t], again.get(t)) for t in mid if mid[t] != again.get(t)}
            check("every table's rows restored", not diff, f"differences: {diff or 'none'}")

    with step("4. boot on the second copy: the house, the rope, the bank and the real character survived"):
        bot_token = session_for(e, DB_B, int(root_sql(f"SELECT account_id FROM players WHERE name = '{BOT}'", DB_B)))
        real_token = session_for(e, DB_B, real_acc)
        srv, stats, log, errors_b, boot_b, _ = asyncio.run(play(DB_B, [
            (real_name, real_token, [(3, "say", "hi")]),
            (BOT, bot_token, [(3, "say", f"/hs house {HOUSE}"), (1, "say", f"/hs tile {HOUSE}")])]))
        check(f"{real_name} logged in on the restored backup", f"{real_name} has logged in" in log, "server log")
        h = rv(srv, "hshouse", BOT) or {}
        tl = rv(srv, "hstile", BOT) or {}
        check(f"house {HOUSE} still the test character's, the rope still in it, the bank still {GOLD}",
              h.get("owner") == 1 and h.get("bank") == GOLD and tl.get("ropes", 0) >= 1, f"house {h}, tile {tl}")
        real_b = character(DB_B, real_id)
        diff = changes(real_after_a, real_b)
        check(f"{real_name}'s bank, backpack and depot exactly as the drill's backup had them", not diff, f"changed: {diff or 'nothing'}")
        check("no [error] lines on either boot", not errors and not errors_b, "; ".join((errors + errors_b)[:4]) or "none")

    with step("5. rehearse the season wipe on the second copy"):
        before, kv_before = tables(DB_B), kv_groups(DB_B)
        staff = int(root_sql("SELECT COUNT(*) FROM players WHERE group_id >= 4", DB_B))
        accounts = int(root_sql("SELECT COUNT(*) FROM accounts", DB_B))
        t = time.time()
        with open(WIPE_SQL, "rb") as f:
            r = subprocess.run(ROOT_MYSQL + [DB_B], stdin=f, capture_output=True, env=ROOT_ENV)
        took_wipe = time.time() - t
        if r.returncode:
            raise SystemExit("wipe failed: " + r.stderr.decode()[:400])
        after, kv_after = tables(DB_B), kv_groups(DB_B)
        print(f"    wipe took {took_wipe:.1f} s")
        print("    table                        before  after")
        for t in sorted(set(before) | set(after)):
            b, a = before.get(t), after.get(t)
            if b != a or b:
                print(f"    {t:<28} {str(b):>6} {str(a if a is not None else 'gone'):>6}")
        print("    saved data (kv) by kind      before  after")
        for k in sorted(set(kv_before) | set(kv_after)):
            print(f"    {k:<28} {kv_before.get(k, 0):>6} {kv_after.get(k, 0):>6}")
        owned = int(root_sql("SELECT COUNT(*) FROM houses WHERE owner > 0", DB_B))
        check("characters, house owners, house contents, guilds and the market gone",
              after["players"] == staff and owned == 0 and after["tile_store"] == 0 and after["guilds"] == 0
              and after["market_offers"] == 0, f"characters left {after['players']} (staff {staff}), owned houses {owned}, saved house tiles {after['tile_store']}")
        check("every account kept", after["accounts"] == accounts, f"{after['accounts']} of {accounts}")

    with step("6. boot on the wiped copy; a kept account makes a new character and logs in"):
        _rows, logins = make_bots(e, DB_B, [(991, "starter_west")], level=1)
        srv, stats, log, errors_w, boot_w, _ = asyncio.run(play(DB_B, [(BOT, logins[0][1], [(3, "say", f"/hs house {HOUSE}")])]))
        h = rv(srv, "hshouse", BOT) or {}
        check("the new season boots and a kept account plays a new character",
              f"{BOT} has logged in" in log and h.get("owner") == 0 and h.get("bank") == 0, f"house {h}")
        check("no [error] lines on the wiped boot", not errors_w, "; ".join(errors_w[:4]) or "none")

    for db in (DB_A, DB_B):
        guard(db)
        root_sql(f"DROP DATABASE IF EXISTS `{db}`")
    print("\ntimes:")
    for name, s in TIMES:
        print(f"  {s:6.1f} s  {name}")
    ok = all(g for _n, g, _d in results)
    print("restore drill:", "PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
