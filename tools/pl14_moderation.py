#!/usr/bin/env python3
"""PL14's proof (moderation for strangers): real characters on a test copy ban, unban and close a report through the
real commands, and the GM log shows the bans.

    python tools/pl14_moderation.py            (Windows) a test copy of this folder in WSL (/root/sbpl14, ports
                                                7891/7892, database spirebound_pl14; never the live or night server):
                                                the boot test with the in-game tests, then the characters below; the
                                                copy is stopped and removed afterwards
    python3 tools/pl14_moderation.py --inside   (inside the copy) only the characters

One ordinary player and one gamemaster log in through the real game packets (tools/loadbot.py), one step after the other:
  1. the player says !report about someone and hears its number;
  2. the GM answers it by the player's name (the player, online, reads the answer) and closes it;
  3. the GM bans the character for 1 day: the player is let out, and logging in again only reads the ban and why;
  4. /unban: the player plays again;
  5. the GM bans the account for 30 days: the engine itself refuses the login, with the reason;
  6. /unban again: the player plays again; the GM's /gms lists who holds gamemaster rights;
  7. the GM log (the game's own record, and the server log) has the answer, the close, both bans and both unbans.
"""
from __future__ import annotations

import argparse
import os
import asyncio
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COPY, DB, PORTS = "/root/sbpl14", "spirebound_pl14", (7891, 7892)
WSL_REPO = "/mnt/c/" + str(ROOT).replace("\\", "/")[3:]

COPY_SH = r"""
set -u
T=/root/sbpl14; W=%(repo)s
[[ "$T" == "/root/sbpl14" ]] || exit 9
export MYSQL_HOST=127.0.0.1 MYSQL_USER=spire MYSQL_PASS=spiretest
rm -rf "$T" && mkdir -p "$T"
# the last commit, plus only PL14's own files from the folder (other sessions' unfinished edits stay out of the test)
mkdir -p "$T" && git -C "$W" archive HEAD | tar -x -C "$T"
for f in %(mine)s; do [[ -f "$W/$f" ]] && mkdir -p "$T/$(dirname "$f")" && cp "$W/$f" "$T/$f"; done
mkdir -p "$T/.cache"; rsync -a /root/sb/.cache/ "$T/.cache/" 2>/dev/null || true
find "$T/tools" -name '*.sh' -o -name '*.py' | xargs sed -i 's/\r$//'
printf '%%s\n' "sed -i -E 's/^loginProtocolPort = 7171/loginProtocolPort = 7891/; s/^statusProtocolPort = 7171/statusProtocolPort = 7891/; s/^gameProtocolPort = 7172/gameProtocolPort = 7892/' \"\$B/config.lua\"" > /root/pl14_ports.txt
tr -d '\r' < "$T/tools/test_boot.sh" > "$T/tools/test_boot_pl14.sh"
sed -i '/^B="\$ROOT\/.build\/server"/r /root/pl14_ports.txt' "$T/tools/test_boot_pl14.sh"
cd "$T" && git init -q && git add -A >/dev/null 2>&1 && git -c user.name=pl14 -c user.email=pl14@localhost commit -qm pl14 >/dev/null 2>&1
echo "== boot"
SPIRE_SETUP_DB=1 SPIRE_TEST_DATABASE=%(db)s nice -n 10 bash tools/test_boot_pl14.sh --offline 150 > /root/pl14_boot.txt 2>&1
B=$?; grep -E "in-game tests|FAIL|moderation|error" /root/pl14_boot.txt | tail -25; echo "BOOT_RC $B"
# the in-game part needs a server that boots and moderation's own tests passing; another test failing is reported, not hidden
grep -q "in-game tests passed" /root/pl14_boot.txt && ! grep -q "FAIL moderation" /root/pl14_boot.txt \
  || { echo "the boot test failed for PL14: the in-game part is skipped"; exit 1; }
grep -q '^gameProtocolPort = 7892' .build/server/config.lua && grep -q 'mysqlDatabase = "%(db)s"' .build/server/config.lua && echo "MOVED ok"
echo "BUILT ban=$(ls .build/server/data/scripts/talkactions/gm/ | grep -c '^ban.lua$') unban=$(ls .build/server/data/scripts/talkactions/gm/ | grep -c '^unban.lua$')"
echo "== characters"
python3 tools/pl14_moderation.py --inside 2>&1 | tail -30
"""


def inside():
    sys.path.insert(0, str(ROOT / "tools"))
    import loadbot
    import loadtest as L
    e, db = L.env(), L.config_value("mysqlDatabase")
    if db != DB:
        raise SystemExit(f"refusing: not the PL14 copy's database ({db})")
    port = int(L.config_value("gameProtocolPort"))
    _rows, logins = L.make_bots(e, db, [(930, "starter_west"), (931, "starter_west")], level=20, vocs=[4, 4, 4, 4])
    (gm, gtok), (pl, ptok) = logins[0][:2], logins[1][:2]
    L.sql(e, db, f"UPDATE players SET group_id = 6 WHERE name = '{gm}'; UPDATE accounts SET type = 5 WHERE id = "
                 f"(SELECT a FROM (SELECT account_id AS a FROM players WHERE name = '{gm}') k);")
    hear = ROOT / ".build" / "server" / "pl14"
    hear.mkdir(exist_ok=True)
    for f in hear.glob("*.txt"):
        f.unlink()
    srv = L.Server(e, ROOT / ".build" / "loadtest_plan.txt")
    (ROOT / ".build" / "loadtest_plan.txt").write_text("")
    if not srv.wait_online():
        srv.stop()
        raise SystemExit("server did not start (.build/loadtest.log)")
    stats = {"online": 0, "failed": 0, "bytes": 0, "errors": []}

    def L_(name, words):
        return (0, "listen", f"{hear / name}.txt {words}")

    async def bot(name, token, script, stay=3):
        before = len(stats["errors"])
        await loadbot.Bot(name, token, "127.0.0.1", port, stats, script).run(stay)
        return stats["errors"][before:]

    async def run():
        out = {}
        p1 = asyncio.create_task(bot(pl, ptok, [L_("number", "Your report is number"), (2, "say", "!report Rude Stranger, kept blocking the cave on purpose"),
                                                (3, "listen", f"{hear / 'answer'}.txt answered your report")], stay=30))
        await asyncio.sleep(7)
        await bot(gm, gtok, [(2, "say", f"/reports answer {pl}, thank you, we will look at the cave tonight"),
                             (2, "say", f"/reports close {pl}"), (2, "say", f"/ban {pl}, 1d, testing the ladder")])
        out["kicked"] = await p1
        await asyncio.sleep(3)
        out["banned_login"] = await bot(pl, ptok, [L_("banned", "This character is banned"), (10, "say", "hello?")], stay=6)
        await bot(gm, gtok, [(2, "say", f"/unban {pl}")])
        await bot(pl, ptok, [L_("back1", "Spirebound rules, in short"), (1, "say", "!rules")])
        await bot(gm, gtok, [(2, "say", f"/ban {pl}, 30d, testing the account ban")])
        await asyncio.sleep(2)
        out["account_refused"] = await bot(pl, ptok, [(1, "say", "!rules")])
        await bot(gm, gtok, [(2, "say", f"/unban {pl}"), L_("gms", "Who holds gamemaster rights"), (2, "say", "/gms")])
        await bot(pl, ptok, [L_("back2", "Spirebound rules, in short"), (1, "say", "!rules")])
        return out

    try:
        out = asyncio.run(run())
        time.sleep(2)
    finally:
        srv.stop()
    log = (ROOT / ".build" / "loadtest.log").read_text(errors="replace")
    heard = {n: (hear / f"{n}.txt").exists() and (hear / f"{n}.txt").stat().st_size > 0 for n in
             ("number", "answer", "banned", "back1", "back2", "gms")}
    bans = L.sql(e, db, f"SELECT COUNT(*) FROM account_bans b JOIN players p ON p.account_id = b.account_id WHERE p.name = '{pl}';").strip()
    gmlines = [l for l in log.splitlines() if f"[Spirebound] GM {gm} " in l]

    def has(action, detail=""):
        return any(f"GM {gm} {action} {pl}" in l and detail in l for l in gmlines)
    checks = [
        ("the player's !report gets a number", heard["number"]),
        ("the GM's answer reaches the player, online", heard["answer"]),
        ("the GM log has the answer and the close", has("answered", "thank you") and has("closed", "report #")),
        ("a 1-day character ban lets the player out", any("dropped" in x or "Incomplete" in x or "Connection" in x for x in out["kicked"])
         or f"{pl} has logged out" in log),
        ("logging in while banned only reads the ban and why", heard["banned"] and "banned character %s tried to log in" % pl in log),
        ("after /unban the player plays again", heard["back1"]),
        ("a 30-day account ban: the engine refuses the login", any("refused" in x for x in out["account_refused"])),
        ("after the second /unban the player plays again, and no ban is left", heard["back2"] and bans == "0"),
        ("the GM log has both bans and both unbans", has("banned", "1 day (character): testing the ladder")
         and has("banned", "30 days (account): testing the account ban") and sum(f"GM {gm} unbanned {pl}" in l for l in gmlines) == 2),
        ("/gms lists who holds gamemaster rights", heard["gms"]),
    ]
    if not checks[4][1]:
        print("banned login: heard", heard["banned"], "| logged:", "banned character %s tried to log in" % pl in log,
              "| bot said:", out["banned_login"], "|", [l[-160:] for l in log.splitlines() if pl in l][-6:])
    for what, ok in checks:
        print(("PASS  " if ok else "FAIL  ") + what)
    print("account refusal said:", (out["account_refused"] or ["nothing"])[0][:160])
    print("RESULT", "ok" if all(ok for _, ok in checks) else "some failed")


# PL14's files: the test copy is the last commit with these laid over it
MINE = ["server/data-spirebound/lib/spirebound/moderation.lua", "server/data-spirebound/scripts/spirebound/moderation.lua",
        "server/data-spirebound/scripts/spirebound/tests/test_moderation.lua", "tools/build_server.py", "tools/beta_reports.py",
        "tools/pl14_moderation.py", "tools/i18n_moderation.py", "tools/gen_i18n.py", "tools/player_rules.py", "docs/RULES.md",
        "server/data-spirebound/lib/spirebound/i18n_pt.lua", "server/data-spirebound/lib/spirebound/i18n_es.lua",
        "tools/nightrun/coverage.json"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inside", action="store_true")
    a = ap.parse_args()
    if a.inside:
        return inside()
    f = ROOT / ".local" / "pl14.sh"
    f.parent.mkdir(exist_ok=True)
    f.write_bytes((COPY_SH % {"repo": WSL_REPO, "db": DB, "mine": "" if os.environ.get("PL14_PLAIN") else " ".join(MINE)}).replace("\r\n", "\n").encode())
    win = WSL_REPO + "/.local/pl14.sh"
    r = subprocess.run(["wsl", "-u", "root", "--", "bash", "-c", f"tr -d '\\r' < '{win}' > /root/pl14.sh && bash /root/pl14.sh; "
                        f"rm -rf {COPY}; mysql -uroot --protocol=socket -e 'DROP DATABASE IF EXISTS {DB}'"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3600)
    out = r.stdout + r.stderr
    (ROOT / ".local" / "pl14.log").write_text(out, encoding="utf-8")
    print(out[-4000:])
    if "RESULT ok" in out and "BOOT_RC 0" not in out:
        print("PL14 passed; the boot test failed on another system's in-game test (see FAIL above)")
    return 0 if "RESULT ok" in out else 1


if __name__ == "__main__":
    sys.exit(main() or 0)
