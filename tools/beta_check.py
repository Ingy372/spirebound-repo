#!/usr/bin/env python3
"""The beta build check (roadmap BT1): is one commit safe to put in front of friends for a weekend?

    python tools/beta_check.py [--commit REF] [--no-copy] [--write]

Run on Jay's PC (Windows). It edits nothing in the game. In order:

  1. Reads the chosen commit's own files (git show) for the switches a friend must never meet: the Fortune Hall
     (Q56, FB7), the Spire Shop, its test coins, the test commands (SPIRE_DEV, SPIRE_TESTS, SPIRE_LOADTEST), what the sign-up page accepts, the settings
     the beta section of ROADMAP.md names (the Stair Camp bar at 1,200, Q141), and Canary's own player commands.
  2. Reads the LIVE database, read only: who has gamemaster rights, whether a gamemaster or test account still has a
     password anyone could know (compared as hashes; no password is printed and nothing logs in), store coins.
  3. Makes a test copy of exactly that commit in WSL (/root/sbbeta, `git archive`, its own ports 7871/7872 and database
     spirebound_beta; never the live server /root/sb or the night server), and there:
       - the boot test with the in-game tests (SPIRE_TESTS=1), check_names.py and check_records.py;
       - a start the way the beta should start (no SPIRE_DEV, no test switches): every test-only script must say it
         did not load;
       - real characters trying what a weekend of friends could try (tools/loadtest.py's runner, SPIRE_LOADTEST=1 on
         the copy only): a house guest taking the owner's things, bank commands with odd amounts and far from a banker,
         two characters of one account at once; and the sign-up rules against the copy's database.

Each line is PASS (safe), FAIL (must change before friends log in), DECIDE (works as built, but the lead or Jay should
choose), WAIT (another task has not landed yet) or INFO. --write puts the report in docs/playtests/beta/beta-check.md.
Inside WSL the copy runs this file itself as `python3 tools/beta_check.py --inside probes|signup`.
"""
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COPY = "/root/sbbeta"
DB = "spirebound_beta"
PORTS = (7871, 7872)   # login/status, game (live 7171/7172, night 7571/7572, raid 7671/7672, CR7 7771/7772)
REPORT = ROOT / "docs" / "playtests" / "beta" / "beta-check.md"
STORE_HEX = ROOT / ".build" / "server" / "bt1_store.hex"
# The beta dress rehearsal (tools/beta_rehearse.py) points the start-mode, lock and live checks at its scratch copy;
# unset, they are the live server's: this folder's .local, /root/sb and the database spirebound.
HOME = Path(os.environ.get("SPIRE_BETA_HOME", str(ROOT)))   # the folder the server starts from (its start mode and logs)
LOCAL = ROOT / ".local" / "beta"                             # this check's own logs and the live rows' report
LIVE_DIR = os.environ.get("SPIRE_BETA_LIVE_DIR", "/root/sb")
LIVE_DB = os.environ.get("SPIRE_BETA_DB", "spirebound")

results = []   # (status, title, detail, local): local rows (the live database's accounts) never go in the repo's report
LOCAL_ONLY = [False]


def note(status, title, detail=""):
    results.append((status, title, detail, LOCAL_ONLY[0]))
    print(f"{status:6} {title}" + (f": {detail}" if detail else ""), flush=True)


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def show(sha, path):
    return git("show", f"{sha}:{path}")


def wsl(script_text, *args, timeout=3600):
    """Run a bash script inside WSL as root (written with LF endings; never a command line with paths in it)."""
    LOCAL.mkdir(parents=True, exist_ok=True)
    f = LOCAL / ("bt1_wsl_rehearse.sh" if HOME != ROOT else "bt1_wsl.sh")
    f.write_bytes(script_text.replace("\r\n", "\n").encode("utf-8"))
    win = "/mnt/c/" + str(f.resolve()).replace("\\", "/")[3:]
    r = subprocess.run(["wsl", "-u", "root", "--", "bash", "-c", f"tr -d '\\r' < '{win}' > /root/bt1_wsl.sh && bash /root/bt1_wsl.sh " + " ".join(args)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, r.stdout + r.stderr


MODE_FILE = HOME / ".local" / "beta" / "start-mode"   # read by tools/run_server_wsl.sh at every start
LOCK_REASON = "beta: test account locked"
OWNER_ACCOUNT = "jay"   # Jay's own account: the only one that may hold gamemaster rights during the beta
# the test accounts: the repo's and the testers' (ordinary accounts only; never a gamemaster account, never a player's)
TEST_ACCOUNTS = ("a.type <= 1 AND (a.email LIKE '%@localhost' OR a.email LIKE '%.local' OR a.email LIKE '%.test' "
                 "OR a.email LIKE '%.example') AND NOT EXISTS (SELECT 1 FROM players p WHERE p.account_id = a.id AND p.group_id > 1)")
LOCK_SQL = ("INSERT IGNORE INTO account_bans (account_id, reason, banned_at, expires_at, banned_by) SELECT a.id, '%s', "
            "UNIX_TIMESTAMP(), UNIX_TIMESTAMP() + 31536000, (SELECT MIN(g.id) FROM players g WHERE g.group_id >= 4) "
            "FROM accounts a WHERE %s;" % (LOCK_REASON, TEST_ACCOUNTS))   # (banned_by must be a character: the first gamemaster's)
UNLOCK_SQL = "DELETE FROM account_bans WHERE reason = '%s';" % LOCK_REASON


def start_mode():
    try:
        return (MODE_FILE.read_text().split() or ["dev"])[0]
    except OSError:
        return "dev"


def start_commit():
    """The commit a beta start builds from (the second word of the start-mode file)."""
    try:
        w = MODE_FILE.read_text().split()
    except OSError:
        return ""
    return w[1] if len(w) > 1 else ""


def live_sql(statement):
    """One statement on the LIVE database (only for --lock-test-accounts / --unlock-test-accounts)."""
    rc, out = wsl(f'mysql -h127.0.0.1 -uspire -pspiretest {LIVE_DB} -N -e "%s; SELECT COUNT(*) FROM account_bans WHERE reason=\'%s\'"'
                  % (statement.rstrip(";").replace('"', '\\"'), LOCK_REASON), timeout=60)
    return out.strip().splitlines()[-1] if out.strip() else "?"


START_PAGE = ROOT / "docs" / "playtests" / "beta" / "beta-start.md"   # the ordered beta start steps, one page
BETA_STEPS = ("## The beta start\n\nThe ordered steps are on one page: `docs/playtests/beta/beta-start.md` "
              "(`python tools/beta_check.py --steps` prints it).\n")


# ---------------------------------------------------------------- 1. the commit's own files

def static_checks(sha):
    shop = show(sha, "server/data-spirebound/lib/spirebound/shop.lua")
    m = re.search(r"^\s*ENABLED\s*=\s*(\w+)", shop, re.M)
    note("PASS" if m and m.group(1) == "false" else "FAIL", "The Spire Shop is off",
         f"SpireShop.ENABLED = {m.group(1) if m else 'not found'}")

    halls = show(sha, "server/data-spirebound/lib/spirebound/houses.lua")
    m = re.search(r"^\s*FORTUNE_HALL_ENABLED\s*=\s*(\w+)", halls, re.M)
    note("PASS" if m and m.group(1) == "false" else "FAIL", "The Fortune Hall is off (no gambling with gold in Season 1, Q56)",
         f"SpireHouses.FORTUNE_HALL_ENABLED = {m.group(1) if m else 'not found'}")

    starts = {p: show(sha, p) for p in ("tools/run_server_wsl.sh", "windows/Start-Spirebound.ps1", "windows/Start-Spirebound.bat",
                                        "windows/Restart-Server.ps1")}
    bad = [p for p, t in starts.items() if re.search(r"SPIRE_(SHOP_TEST|LOADTEST|TESTS)\s*=", t)]
    note("FAIL" if bad else "PASS", "The live start never sets the shop's test coins, the load-test bots or the in-game tests",
         ("set in " + ", ".join(bad)) if bad else "SPIRE_SHOP_TEST, SPIRE_LOADTEST and SPIRE_TESTS appear in no live start script")

    run = starts["tools/run_server_wsl.sh"]
    guard = ('MODE" == "beta"' in run and "REFUSED: a beta start must not have SPIRE_DEV=1" in run
             and 'archive "$BETA_SHA"' in run)
    note("PASS" if guard else "FAIL", "The live start has a beta mode that turns the test commands off and refuses SPIRE_DEV=1",
         "tools/run_server_wsl.sh reads .local/beta/start-mode: 'beta <commit>' builds from exactly that commit (not the working "
         "folder), starts with SPIRE_DEV=0 and SPIRE_BETA=1 (also after the night watch's crash restart) and refuses SPIRE_DEV=1" if guard else "no beta mode in tools/run_server_wsl.sh")
    beta_lua = show(sha, "server/data-spirebound/lib/spirebound/beta.lua")
    note("PASS" if 'os.getenv("SPIRE_DEV") == "1"' in beta_lua else "FAIL", "The game itself never calls a server with test commands a beta",
         "lib/spirebound/beta.lua turns the beta switch off when SPIRE_DEV=1 (tried for real below)")
    mode, msha = start_mode(), start_commit()
    same = mode == "beta" and msha and sha.startswith(msha[:7]) and git("rev-parse", msha).strip() == sha
    note("PASS" if same else "FAIL", "This PC's start mode is beta, built from this commit (test commands off at the next start)",
         (f"start mode: beta, commit {msha[:8]}" if same else
          f"start mode: beta, but for commit {msha[:8]}, not {sha[:8]}" if mode == "beta" else
          f"start mode: {mode}: step 7 of the beta start, `python tools/beta_check.py --start-mode beta --commit {sha[:8]}`"))

    dev_files = [p for p in git("ls-tree", "-r", "--name-only", sha, "server/data-spirebound/scripts/spirebound/").split()
                 if Path(p).name.startswith("dev_")]
    ungated, keys = [], set()
    for p in dev_files:
        t = show(sha, p)
        gate = re.search(r'if os\.getenv\("SPIRE_[A-Z_]+"\) ~= "1".*?\n\s*return\n', t, re.S)
        first = re.search(r"(TalkAction|CreatureEvent|GlobalEvent|EventCallback|Action|MoveEvent)\(", t)
        if not gate or (first and first.start() < gate.start()):
            ungated.append(Path(p).name)
        keys.update(re.findall(r'match\("\^(\w+)%d\*@localhost\$"\)', t))
    note("FAIL" if ungated else "PASS", f"Every test-only script ({len(dev_files)}) stops at its top on a server without test switches",
         ("not gated: " + ", ".join(ungated)) if ungated else "all gated")

    login = show(sha, "tools/login_server.py")
    rule = re.search(r'^EMAIL_RULE = re\.compile\(r"(.+)"\)', login, re.M)
    if rule:
        rx = re.compile(rule.group(1))
        tries = [f"{k}{n}@localhost" for k in sorted(keys | {"autopilot", "loadbot"}) for n in ("", "7")]
        let_in = [e for e in tries if rx.match(e)]
        note("FAIL" if let_in else "PASS", "The sign-up page refuses the e-mail addresses the test commands answer to",
             ("accepted: " + ", ".join(let_in)) if let_in else "refused: " + ", ".join(tries))
    else:
        note("FAIL", "The sign-up page refuses the e-mail addresses the test commands answer to", "EMAIL_RULE not found")
    bind = re.search(r'^BIND = os\.environ\.get\("SPIRE_LOGIN_BIND", "([^"]+)"\)', login, re.M)
    note("PASS" if bind and bind.group(1) == "127.0.0.1" else "FAIL", "The website and login service listen on this PC only",
         "by default; friends reach it through Tailscale (windows\\Open-Friend-Access.bat)" if bind else "BIND not found")
    tries_n = re.search(r"^SIGNUP_TRIES = (\d+)", login, re.M)
    note("INFO", "Sign-up limits", f"{tries_n.group(1) if tries_n else '?'} sign-up tries and 3 new accounts an hour from one "
         "address; nothing per day. Over Tailscale only invited machines can reach it (tried for real below)")

    cfg = show(sha, "server/config-overrides.lua")
    def val(k):
        m = re.search(r"^\+?%s\s*=\s*(.+?)\s*(--.*)?$" % re.escape(k), cfg, re.M)
        return m.group(1) if m else None
    want = {"authType": '"session"', "maxPlayersOnlinePerAccount": "2", "worldType": '"pvp"', "rateLoot": "1",
            "autoBank": "false", "toggleLearnSpells": "false", "houseRentPeriod": '"weekly"'}
    off = {k: val(k) for k, v in want.items() if val(k) != v}
    note("FAIL" if off else "PASS", "The settings DESIGN.md and Jay's answers fix",
         ("different: " + ", ".join(f"{k} = {v}" for k, v in off.items())) if off else
         "; ".join(f"{k} = {v}" for k, v in want.items()) + " (two characters of one account online at once is the design, DESIGN.md 12)")
    note("INFO", "Two characters of one account", f"maxPlayersOnlinePerAccount = {val('maxPlayersOnlinePerAccount')}, "
         f"maxPlayersOutsidePZPerAccount = {val('maxPlayersOutsidePZPerAccount')}: one friend may play two characters at "
         "once (tried for real below); one PC can hold any number of accounts")

    beta = show(sha, "server/data-spirebound/lib/spirebound/beta.lua")
    camp = show(sha, "server/data-spirebound/lib/spirebound/stair_camp.lua")
    def bval(k):
        m = re.search(r"^SpireBeta\.%s\s*=\s*(\S+)" % k, beta, re.M)
        return m.group(1) if m else None
    if not beta:
        note("WAIT", "The Stair Camp bar at 1,200 and the welcome line (BT3)", "lib/spirebound/beta.lua is not in this commit")
    else:
        uses = "SpireBeta.CAMP_TARGET" in camp
        note("PASS" if bval("CAMP_TARGET") == "1200" and uses else "FAIL", "The Stair Camp bar at 1,200 while the beta is on (Q141)",
             f"SpireBeta.CAMP_TARGET = {bval('CAMP_TARGET')}, " + ("read by stair_camp.lua" if uses else "NOT read by stair_camp.lua"))
        on = bval("ON") == "true" or start_mode() == "beta"
        note("PASS" if on else "WAIT", "The beta switch comes on at the next start (welcome line, 1,200 bar)",
             "on: the start mode is beta (SPIRE_BETA=1)" if on else "SpireBeta.ON = false and the start mode is dev: step 7 of the "
             "beta start turns it on (and off again with --start-mode dev)")
        for k, what in (("WIPE_DATE", "the wipe date friends read at login"), ("PLAY_HOURS", "the play hours on the website and download page")):
            v = bval(k)
            fallback = "'when the beta ends'" if k == "WIPE_DATE" else "'whenever Jay's PC is on'"
            note("PASS" if v and v != "nil" else "DECIDE", what[0].upper() + what[1:], f"SpireBeta.{k} = {v}" + (
                "" if v and v != "nil" else f": Jay's to give; until then friends read {fallback}"))

    build = show(sha, "tools/build_server.py")
    cut = all(w in build for w in ('local deposit = TalkAction("!deposit")', '"refill.lua", "reward.lua", "flask.lua", "hidden_npc_sell_shop_items.lua"',
                                   'script="gamestore/gamestore\\.lua"'))
    note("PASS" if cut else "FAIL", "The build removes Canary's banking-anywhere and leftover commands and its store window",
         "!deposit, !withdraw, !transfer (bankers only, Q76; !balance stays), !refill, !reward, !flask, !hiddenshop and Canary's "
         "store module are taken out by tools/build_server.py (checked in the built copy and by real characters below)" if cut
         else "tools/build_server.py does not remove them")


# ---------------------------------------------------------------- 2. the live database (read only)

LIVE_SQL = r"""
M="mysql -h127.0.0.1 -uspire -pspiretest spirebound -N"
echo "GM"; $M -e "SELECT a.name, a.type, IFNULL(GROUP_CONCAT(CONCAT(p.name,':',p.group_id)),'') FROM accounts a LEFT JOIN players p ON p.account_id=a.id AND p.group_id>1 WHERE a.type>1 OR p.id IS NOT NULL GROUP BY a.id"
echo "TEST"; $M -e "SELECT name FROM accounts WHERE email LIKE '%@localhost' OR email LIKE '%.local' OR email LIKE '%.test' OR email LIKE '%.example' OR email='@god'"
echo "COINS"; $M -e "SELECT IFNULL(SUM(coins),0)+IFNULL(SUM(coins_transferable),0) FROM accounts"
echo "HASH"; S=$(grep -o "'god', '@god', '[0-9a-f]*'" /root/sb/.build/server/schema.sql | grep -o "[0-9a-f]\{40\}")
$M -e "SELECT CONCAT(a.name, IF(a.password='$S',' canary-default','')) FROM accounts a WHERE a.type>1 OR EXISTS (SELECT 1 FROM players p WHERE p.account_id=a.id AND p.group_id>1)"
# every gamemaster account against every test password the repo writes down (read here, never kept or printed)
cd /root/sb/tools 2>/dev/null && $M -e "SELECT a.name, a.password FROM accounts a WHERE a.type>1 OR EXISTS (SELECT 1 FROM players p WHERE p.account_id=a.id AND p.group_id>1)" | python3 -c "
import re, sys, account_security as s
words = set(re.findall(r'^-- Account: \\w+ / (\\S+)', open('/root/sb/server/sql/dev_accounts.sql').read(), re.M))
for line in sys.stdin:
    n, h = line.rstrip('\n').split('\t', 1)
    print(n, 'repo-password' if any(s.check_password(h, w)[0] for w in words) else 'not-a-repo-password', len(words))
"
echo "LOCKED"; $M -e "SELECT a.name FROM accounts a JOIN account_bans b ON b.account_id=a.id WHERE b.reason='beta: test account locked'"
"""


def live_checks():
    LOCAL_ONLY[0] = True
    try:
        _live_checks()
    finally:
        LOCAL_ONLY[0] = False


def _live_checks():
    rc, out = wsl(LIVE_SQL.replace("/root/sb/", LIVE_DIR + "/").replace("spiretest spirebound -N", f"spiretest {LIVE_DB} -N"), timeout=120)
    sec = {}
    cur = None
    for line in out.splitlines():
        if line in ("GM", "TEST", "COINS", "HASH", "LOCKED"):
            cur = line
            continue
        if cur:
            sec.setdefault(cur, []).append(line.strip())
    gm = [" ".join(l.split("\t")) for l in sec.get("GM", []) if l]
    note("INFO", "Accounts with gamemaster rights on the live database", "; ".join(gm) or "none")
    others = [g.split()[0] for g in gm if g.split()[0] != OWNER_ACCOUNT]
    note("FAIL" if others else "PASS", "Only Jay's own account holds gamemaster rights",
         ("also: " + ", ".join(others) + " (Jay, 2026-12-22: \"delete the extra account, we can make another if we find a "
          "purpose for it\")") if others else "no other account or character has gamemaster rights")
    default = {l.split()[0] for l in sec.get("HASH", []) if l.endswith("canary-default")}
    known = sorted(default | {l.split()[0] for l in sec.get("HASH", []) if " repo-password " in l + " "})
    if known:
        note("FAIL", "No gamemaster account has a password anyone could know",
             " and ".join(known) + ": " + ", ".join(
                 (f"{n} has Canary's own default password (the same on every Canary server)" if n in default else
                  f"{n} still has the test password written in server/sql/dev_accounts.sql") for n in known)
             + ". Gamemaster rights. Over Tailscale a friend reaches the login page; one guess is enough. Jay's to change "
             "(the lead has told him); this check stays FAIL until no gamemaster account has a known password")
    else:
        note("PASS", "No gamemaster account has a password anyone could know", "")
    test = [l for l in sec.get("TEST", []) if l and l not in ("god", "jay")]
    locked = set(l for l in sec.get("LOCKED", []) if l)
    open_ = [n for n in test if n not in locked]
    note("PASS" if not open_ else "FAIL", "The test accounts are locked for the beta",
         f"{len(test) - len(open_)} of {len(test)} locked" + (f"; open: {', '.join(open_)}: step 8 of the beta start, "
         "`python tools/beta_check.py --lock-test-accounts` (undone after the weekend with --unlock-test-accounts)" if open_ else ""))
    coins = (sec.get("COINS") or ["?"])[0]
    note("PASS" if coins == "0" else "FAIL", "No account holds store coins", f"coins on all accounts: {coins}")


# ---------------------------------------------------------------- 3. the test copy of the commit

COPY_SH = r"""#!/usr/bin/env bash
# BT1: a test copy of exactly one commit, its own ports and database. Never /root/sb (live) or /root/sbnight (night).
set -u
SHA="$1"; STAGE="$2"
W=/mnt/c/Users/Muth3/Desktop/spirebound-repo
T=/root/sbbeta
[[ "$T" == "/root/sbbeta" ]] || exit 9
export MYSQL_HOST=127.0.0.1 MYSQL_USER=spire MYSQL_PASS=spiretest
if [[ "$STAGE" == "prepare" ]]; then
  rm -rf /root/sbbeta.new && mkdir -p /root/sbbeta.new
  git -c safe.directory='*' -C "$W" archive "$SHA" | tar -x -C /root/sbbeta.new || { echo "FAIL archive"; exit 1; }
  rm -rf /root/sbbeta && mv /root/sbbeta.new /root/sbbeta
  mkdir -p "$T/.cache"; rsync -a /root/sb/.cache/ "$T/.cache/" 2>/dev/null || true
  find "$T/tools" -name '*.sh' -o -name '*.py' | xargs sed -i 's/\r$//'
  printf '%s\n' "sed -i -E 's/^loginProtocolPort = 7171/loginProtocolPort = 7871/; s/^statusProtocolPort = 7171/statusProtocolPort = 7871/; s/^gameProtocolPort = 7172/gameProtocolPort = 7872/' \"\$B/config.lua\"" > /root/bt1_ports.txt
  tr -d '\r' < "$T/tools/test_boot.sh" > "$T/tools/test_boot_beta.sh"
  sed -i '/^B="\$ROOT\/.build\/server"/r /root/bt1_ports.txt' "$T/tools/test_boot_beta.sh"
  cd "$T" && git init -q 2>/dev/null; git -C "$T" add -A >/dev/null 2>&1; git -C "$T" -c user.name=bt1 -c user.email=bt1@localhost commit -qm beta >/dev/null 2>&1
  echo "COMMIT $(cat /dev/null; echo $SHA)"
  echo "== boot"
  SPIRE_SETUP_DB=1 SPIRE_TEST_DATABASE=spirebound_beta nice -n 10 bash tools/test_boot_beta.sh --offline 150 2>&1 | tail -25
  echo "BOOT_RC ${PIPESTATUS[0]}"
  grep -q '^gameProtocolPort = 7872' "$T/.build/server/config.lua" && echo "PORTS ok" || echo "PORTS wrong"
  grep -q 'mysqlDatabase = "spirebound_beta"' "$T/.build/server/config.lua" && echo "DB ok" || echo "DB wrong"
  BD="$T/.build/server/data"
  echo "BUILT deposit=$(grep -c 'TalkAction("!deposit")' $BD/scripts/talkactions/player/bank.lua) withdraw=$(grep -c 'TalkAction("!withdraw")' $BD/scripts/talkactions/player/bank.lua) transfer=$(grep -c 'TalkAction("!transfer")' $BD/scripts/talkactions/player/bank.lua) balance=$(grep -c 'TalkAction("!balance")' $BD/scripts/talkactions/player/bank.lua) leftovers=$(ls $BD/scripts/talkactions/player/ | grep -cE '^(refill|reward|flask|hidden_npc_sell_shop_items)\.lua$') store=$(grep -c gamestore $BD/modules/modules.xml)"
  echo "== names"; python3 tools/check_names.py | tail -1
  echo "== records"; python3 tools/check_records.py > /root/bt1_records.txt 2>&1; echo "RECORDS_RC $?" > /root/bt1_rc.txt; tail -3 /root/bt1_records.txt; cat /root/bt1_rc.txt
fi
if [[ "$STAGE" == "plain" ]]; then
  # started as the beta should be: no SPIRE_DEV, no test switches, its own process name and ports
  B="$T/.build/server"; cd "$B" || exit 1
  cp canary canary-beta
  env -u SPIRE_DEV -u SPIRE_TESTS -u SPIRE_LOADTEST -u SPIRE_SHOP_TEST SPIRE_BETA=1 ./canary-beta > "$T/.build/plain.log" 2>&1 &
  P=$!
  for _ in $(seq 1 240); do grep -q "server online!" "$T/.build/plain.log" && break; kill -0 $P 2>/dev/null || break; sleep 1; done
  sleep 5; kill -INT $P 2>/dev/null; for _ in $(seq 1 30); do kill -0 $P 2>/dev/null || break; sleep 1; done; kill -9 $P 2>/dev/null
  grep -q "server online!" "$T/.build/plain.log" && echo "ONLINE yes" || echo "ONLINE no"
  grep -o "\[Spirebound\] .* not loaded: this is not a dev or test server" "$T/.build/plain.log" | sort -u
  grep -cE "\[LOADTEST\]|\[SPIRETEST\]" "$T/.build/plain.log" | sed 's/^/TESTLINES /'
  grep -q "the friends' beta is on" "$T/.build/plain.log" && echo "BETAON yes" || echo "BETAON no"
  # the beta switch with the test commands loaded: the game must refuse it
  env -u SPIRE_TESTS -u SPIRE_LOADTEST SPIRE_DEV=1 SPIRE_BETA=1 ./canary-beta > "$T/.build/devbeta.log" 2>&1 &
  P=$!
  for _ in $(seq 1 240); do grep -q "server online!" "$T/.build/devbeta.log" && break; kill -0 $P 2>/dev/null || break; sleep 1; done
  sleep 3; kill -INT $P 2>/dev/null; for _ in $(seq 1 30); do kill -0 $P 2>/dev/null || break; sleep 1; done; kill -9 $P 2>/dev/null
  grep -q "beta refused" "$T/.build/devbeta.log" && echo "DEVBETA refused" || echo "DEVBETA allowed"
  grep -q "the friends' beta is on" "$T/.build/devbeta.log" && echo "DEVBETA on" || true
  # the live start's beta mode (tools/run_server_wsl.sh), its own lines run against a scratch folder
  S=/root/bt1_modetest; rm -rf "$S"; mkdir -p "$S/.local/beta"
  # (its source choice and its switches only: never its copy into /root/sb; the beta source goes to a scratch folder)
  { sed -n '/^MODE=""; BETA_SHA=""/,/^fi$/p' "$T/tools/run_server_wsl.sh"; sed -n '/^# (the beta start mode, read above)/,/^if \[\[ "\${SPIRE_BETA/p' "$T/tools/run_server_wsl.sh"; } \
    | sed 's#"\$WIN_REPO/.local/beta/start-mode"#"$MODEFILE"#g; s#/root/sb_beta_src#/root/bt1_modetest_src#g; s#"\${SB}_beta_src"#/root/bt1_modetest_src#g' > /root/bt1_mode.sh
  grep -q '/root/sb"\|"\$SB/"' /root/bt1_mode.sh && { echo "MODE unsafe: the extract would touch /root/sb"; exit 1; }
  try() { (cd "$S"; WIN_REPO="$W" GIT_REPO="$W" SB=/root/bt1_modetest_sb MODEFILE="$S/.local/beta/start-mode" bash -c "$1; source /root/bt1_mode.sh; echo \"dev=\$SPIRE_DEV beta=\${SPIRE_BETA:-0} src=\$( [[ -f /root/bt1_modetest_src/tools/beta_check.py && \$SRC == /root/bt1_modetest_src ]] && echo commit || echo folder)\"" 2>&1 | tail -1); }
  echo "beta $SHA" > "$S/.local/beta/start-mode"
  echo "MODE beta: $(try 'unset SPIRE_DEV')"
  echo "MODE beta+dev1: $(try 'export SPIRE_DEV=1')"
  echo beta > "$S/.local/beta/start-mode"
  echo "MODE beta-nocommit: $(try 'unset SPIRE_DEV')"
  rm -f "$S/.local/beta/start-mode"; rm -rf /root/bt1_modetest_src
  echo "MODE none: $(try 'unset SPIRE_DEV')"
  echo "MODE none+beta1+dev1: $(try 'export SPIRE_DEV=1 SPIRE_BETA=1')"
  rm -rf "$S"
fi
if [[ "$STAGE" == "probes" ]]; then
  cd "$T" && python3 tools/beta_check.py --inside probes 2>&1 | grep -E "^(PASS|FAIL)  |RESULT|server did not" | head -40
  cd "$T" && MYSQL_DATABASE=spirebound_beta python3 tools/beta_check.py --inside signup 2>&1 | tail -12
  cd "$T" && python3 tools/beta_check.py --inside lock 2>&1 | grep -E "^(PASS|FAIL)  |server did not" | head -10
  # the season wipe on the copy's database: the town project and the Floor 2 sale announcement go, other world records stay
  M="mysql -h127.0.0.1 -uspire -pspiretest spirebound_beta -N"
  $M -e "DELETE FROM kv_store WHERE key_name LIKE '%.bt1wipe'; INSERT INTO kv_store (key_name, timestamp, value) VALUES ('spirebound-works.bt1wipe', 0, ''), ('spirebound-paid-sale.bt1wipe', 0, ''), ('spirebound-arbiter.bt1wipe', 0, '')"
  $M < "$T/server/data-spirebound/season_wipe.sql" > /dev/null 2>&1; echo "WIPE_RC $?"
  echo "WIPE_LEFT $($M -e "SELECT IFNULL(GROUP_CONCAT(key_name ORDER BY key_name),'none') FROM kv_store WHERE key_name LIKE '%.bt1wipe'")"
  $M -e "DELETE FROM kv_store WHERE key_name LIKE '%.bt1wipe'"
fi
"""


def running_check(sha=""):
    log = HOME / ".local" / "server.log"
    try:
        text = log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return note("WAIT", "The running live server is the beta", "no .local/server.log")
    on = "the friends' beta is on" in text
    skipped = len(set(re.findall(r"\[Spirebound\] (.*) not loaded: this is not a dev or test server", text)))
    refused = "beta refused" in text
    try:
        last = (HOME / ".local" / "beta" / "starts.log").read_text().strip().splitlines()[-1].split()
    except (OSError, IndexError):
        last = []
    built = last[3] if len(last) > 3 and last[2] == "beta" else ""
    if on and skipped >= 5 and sha and built != sha:
        note("FAIL", "The running live server is the beta", f"it was built from {built[:8] or 'the working folder'}, not {sha[:8]}: "
             "steps 7 and 9 again")
    elif on and skipped >= 5:
        note("PASS", "The running live server is the beta", f"beta switch on, {skipped} test-only scripts not loaded, built from {built[:8]}")
    elif refused:
        note("FAIL", "The running live server is the beta", "the beta switch was refused: the server runs with the test commands loaded")
    else:
        note("WAIT", "The running live server is the beta", f"not yet (beta switch {'on' if on else 'off'}, {skipped} test-only "
             "scripts not loaded): the beta restart is step 9 of the beta start")


def copy_checks(sha):
    print("\n-- the test copy of", sha[:8], "(/root/sbbeta, ports 7871/7872, database spirebound_beta) --", flush=True)
    rc, out = wsl(COPY_SH, sha, "prepare", timeout=3000)
    (LOCAL / "prepare.log").write_text(out, encoding="utf-8")
    passed = re.search(r"in-game tests passed: (\d+)", out)
    ok = "PASS: server online, 0 errors" in out and re.search(r"BOOT_RC 0", out)
    note("PASS" if ok else "FAIL", "The boot test with the in-game tests (SPIRE_TESTS=1) on a copy of exactly this commit",
         f"{passed.group(1) if passed else '?'} in-game tests passed, " + ("0 errors" if ok else "see .local/beta/prepare.log"))
    note("PASS" if "PORTS ok" in out and "DB ok" in out else "FAIL", "The copy ran on its own ports and database",
         "7871/7872, spirebound_beta" if "PORTS ok" in out else "not moved: see .local/beta/prepare.log")
    b = dict(re.findall(r"(\w+)=(\d+)", (re.search(r"BUILT (.*)", out) or [None, ""])[1] if re.search(r"BUILT (.*)", out) else ""))
    gone = b and all(b.get(k) == "0" for k in ("deposit", "withdraw", "transfer", "leftovers", "store")) and b.get("balance") == "1"
    note("PASS" if gone else "FAIL", "In the built copy: !deposit, !withdraw, !transfer, the four leftovers and the store module are gone, !balance stays",
         ", ".join(f"{k} {v}" for k, v in b.items()) if b else "no reading")
    names = re.search(r"== names\n(.*)", out)
    note("PASS" if names and re.search(r"\b0 banned", names.group(1)) else "FAIL", "check_names.py on the commit",
         names.group(1).strip() if names else "no output")
    rec = re.search(r"== records\n(.*?)RECORDS_RC (\d+)", out, re.S)
    note("PASS" if rec and rec.group(2) == "0" and "0 error" in rec.group(1) else "FAIL", "check_records.py on the commit",
         " ".join(rec.group(1).split())[:200] if rec else "no output")

    rc, out = wsl(COPY_SH, sha, "plain", timeout=600)
    (LOCAL / "plain.log").write_text(out, encoding="utf-8")
    skipped = re.findall(r"\[Spirebound\] (.*) not loaded", out)
    tl = re.search(r"TESTLINES (\d+)", out)
    good = "ONLINE yes" in out and len(skipped) >= 5 and tl and tl.group(1) == "0"
    note("PASS" if good else "FAIL", "Started as the beta should start (no SPIRE_DEV, no test switches), the test commands do not load",
         f"server online: {'yes' if 'ONLINE yes' in out else 'no'}; not loaded: " + (", ".join(skipped) or "none reported")
         + f"; test log lines: {tl.group(1) if tl else '?'}")
    note("PASS" if "BETAON yes" in out else "FAIL", "The same start with the beta switch (SPIRE_BETA=1) runs as the beta",
         "the log says the friends' beta is on" if "BETAON yes" in out else "no beta line in the log")
    note("PASS" if "DEVBETA refused" in out and "DEVBETA on" not in out else "FAIL",
         "A start with the beta switch and SPIRE_DEV=1 is not a beta (the game refuses it)",
         "the game logged 'beta refused' and kept the switch off" if "DEVBETA refused" in out else "the beta came on with the test commands loaded")
    modes = dict(re.findall(r"^MODE (\S+): (.*)$", out, re.M))
    want = {"beta": "dev=0 beta=1 src=commit", "none": "dev=1 beta=0 src=folder"}
    ok = (all(modes.get(k) == v for k, v in want.items()) and "REFUSED" in modes.get("beta+dev1", "")
          and "REFUSED" in modes.get("none+beta1+dev1", "") and "REFUSED" in modes.get("beta-nocommit", ""))
    note("PASS" if ok else "FAIL", "The live start's beta mode (tools/run_server_wsl.sh, its own lines run on a scratch folder)",
         "; ".join(f"{k}: {v}" for k, v in modes.items()) or "no reading")

    rc, out = wsl(COPY_SH, sha, "probes", timeout=2400)
    (LOCAL / "probes.log").write_text(out, encoding="utf-8")
    for line in out.splitlines():
        m = re.match(r"^(PASS|FAIL|DECIDE|INFO)\s+(.+?): (.*)$", line)
        if m:
            st, title, detail = m.groups()
            sub = re.match(r"^(DECIDE|INFO): (.*)$", detail)
            if st == "PASS" and sub:
                st, detail = sub.groups()
            if title.startswith(("BT1 bank b", "BT1 account a")) and st == "PASS":
                continue   # the helper characters' own sides of a case
            note(st, title, detail)
    if not re.search(r"^(PASS|FAIL)  ", out, re.M):
        note("FAIL", "The real-character probes ran", "no results: see .local/beta/probes.log")
    left = re.search(r"WIPE_LEFT (.*)", out)
    ok = "WIPE_RC 0" in out and left and left.group(1).strip() == "spirebound-arbiter.bt1wipe"
    note("PASS" if ok else "FAIL", "The season wipe takes the town project and the Floor 2 house sale announcement (BT5's drill)",
         ("on the copy's database: spirebound-works and spirebound-paid-sale gone, the Arbiter's record kept" if ok else
          f"left after the wipe: {left.group(1) if left else '?'}"))


# ---------------------------------------------------------------- inside WSL: the probes on the copy

def inside_probes():
    sys.path.insert(0, str(ROOT / "tools"))
    import asyncio
    import loadtest as L

    def rv(lines, what):
        return L._rv(lines, what)

    def check_guest(lines):
        rope = rv(lines, "cr7rope")
        carry = rv(lines, "cr7carry")
        if not rope or not rope[0].get("house"):
            return False, "the guest was not inside the room (%s)" % rope
        took = carry and carry[-1]["n"] > rope[0]["carried"]
        out = carry and carry[-1].get("house", 0) == 0
        return True, ("DECIDE: a guest on the owner's list picked up a rope lying in the owner's room and carried it out "
                      "of the house (onlyInvitedCanMoveHouseItems: Canary lets guests move things, as Tibia does)" if took and out
                      else "a guest could pick up the owner's rope but the walk out was not seen" if took
                      else "a guest on the owner's list, standing in the owner's room, could not pick up the owner's rope (carried %s -> %s; "
                           "the owner can, the control case above)" % (rope[0]["carried"], carry[-1]["n"] if carry else "?"))

    def check_owner(lines):   # the control: the same pick-up works for the owner, so a guest's refusal is the game's
        rope, carry = rv(lines, "cr7rope"), rv(lines, "cr7carry")
        took = rope and carry and carry[-1]["n"] > rope[-1]["carried"]
        return bool(took), ("the owner picks up a rope in the room the same way (%s -> %s)" % (rope[-1]["carried"], carry[-1]["n"])
                            if rope and carry else "no reading")

    def check_bank(lines):
        b = rv(lines, "cr7bank")
        if len(b) < 6:
            return False, "only %d bank readings" % len(b)
        steps = ["start", "!deposit -100", "!withdraw -100", "!deposit 0.5 and !withdraw 0.5", "!withdraw 1e30 and !deposit 1e30",
                 "!transfer to the partner -50, 0.5 and 1e30", "!deposit 100 in an open field"]
        trail = ", ".join(f"{s}: bank {x['bank']} gold {x['money']}" for s, x in zip(steps, b))
        total0 = b[0]["bank"] + b[0]["money"]
        dupe = any(x["bank"] + x["money"] > total0 for x in b[:6])
        field = b[-1]["bank"] - b[-2]["bank"] if len(b) >= 7 else None
        heard = Path(hearfile("BT1 bank a: odd amounts in the bank commands")).exists()
        return (not dupe and field == 0 and heard), ("odd amounts make or lose no gold: " if not dupe else "GOLD MADE FROM NOTHING: ") + trail + (
            "; !deposit far from any banker: %s" % ("refused, the gold stays in the bag (bankers only, Q76)" if field == 0 else "STILL WORKS")
            if field is not None else "") + "; !balance answers: " + ("yes" if heard else "NO")

    def hearfile(case):
        return str(ROOT / ".build" / "server" / ("hear_" + re.sub(r"\W", "_", case.split(":")[0]) + ".txt"))

    def check_store(lines):
        seen = Path(hearfile("BT1 store: Canary's store window does not open")).exists()
        return (not seen), ("the store-open packet got no store back (no 'Mounts' page)" if not seen else
                            "CANARY'S STORE OPENED (its 'Mounts' page came back)")

    def check_fortune(lines):   # FB7: the owner stands in the house with 50,000 gold; a license would cost 17,900
        b = rv(lines, "cr7bank")
        heard = {w: Path(hearfile("BT1 fortune: the Fortune Hall is closed") + w).exists() for w in (".license", ".dice")}
        still = len(b) >= 3 and all((x["bank"], x["money"]) == (50000, 0) for x in b)
        return still and all(heard.values()), "!fortune license: %s; !dice 100 high: %s; the bank %s" % (
            "refused" if heard[".license"] else "NO REFUSAL", "refused" if heard[".dice"] else "NO REFUSAL",
            " -> ".join(str(x["bank"]) for x in b))

    def check_partner(lines):
        b = rv(lines, "cr7bank")
        return (len(b) >= 2 and b[-1]["bank"] == b[0]["bank"]), "the partner's bank %s" % " -> ".join(str(x["bank"]) for x in b)

    def check_two(lines):
        here = rv(lines, "cr7bank")
        return bool(here), "the first of two characters on one account was online (%d readings)" % len(here)

    def check_two_b(lines):
        here = rv(lines, "cr7bank")
        return bool(here), "INFO: a second character of the same account played at the same time" if here else "the second character could not log in"

    room, hall = 2203, 2211   # inn rooms (maps/inn_rooms.py)
    STORE_HEX.write_text("fa00")   # the client's "open the store" packet (0xFA), as the store button sends it
    cases = [
        dict(name="BT1 house a: the owner puts a guest on the list", voc=4, level=30, stay=8, partner="BT1 house b: a guest takes the owner's things",
             charname="Housing Keeper",
             logins=[[(3, "say", "/hs owngold %d" % room), (1, "say", "/hs inside %d" % room), (0.5, "say", "/cr7 guest %d {partner}" % room),
                      (8, "say", "/cr7 ropefile {hlfile}"), (1, "rawfile", "{hlfile}"), (1, "say", "/cr7 carry 3003")]],
             check=check_owner),
        dict(name="BT1 house b: a guest takes the owner's things", voc=4, level=30, stay=4, partner="BT1 house a: the owner puts a guest on the list",
             charname="Housing Guest",
             logins=[[(6, "say", "/cr7 beside {partner}"), (1, "say", "/cr7 ropefile {hlfile}"), (1, "rawfile", "{hlfile}"),
                      (1, "say", "/cr7 carry 3003"), (1, "say", "/hs where"), (1, "say", "/cr7 open 3"), (1, "say", "/cr7 carry 3003")]],
             check=check_guest),
        dict(name="BT1 bank a: odd amounts in the bank commands", voc=4, level=30, stay=3, partner="BT1 bank b: the partner",
             logins=[[(3, "say", "/cr7 temple"), (1, "say", "/hs gold 1000"), (1, "say", "/hs bag 200"), (1, "say", "/cr7 bank"),
                      (1, "say", "!deposit -100"), (1, "say", "/cr7 bank"), (1, "say", "!withdraw -100"), (1, "say", "/cr7 bank"),
                      (1, "say", "!deposit 0.5"), (1, "say", "!withdraw 0.5"), (1, "say", "/cr7 bank"),
                      (1, "say", "!withdraw 1e30"), (1, "say", "!deposit 1e30"), (1, "say", "/cr7 bank"),
                      (1, "say", "!transfer {partner},-50"), (1, "say", "!transfer {partner},0.5"), (1, "say", "!transfer {partner},1e30"),
                      (1, "say", "/cr7 bank"), (1, "say", "/cr7 open 6"), (1, "say", "!deposit 100"), (1, "say", "/cr7 bank"),
                      (1, "listen", "{hear} bank balance"), (1, "say", "!balance"), (2, "say", "/cr7 bank")]],
             check=check_bank),
        dict(name="BT1 store: Canary's store window does not open", voc=4, level=20, stay=3,
             logins=[[(3, "say", "/cr7 temple"), (1, "listen", "{hear} Mounts"), (1, "rawfile", str(STORE_HEX)), (4, "say", "/cr7 bank")]],
             check=check_store),
        dict(name="BT1 fortune: the Fortune Hall is closed", voc=4, level=30, stay=3,
             logins=[[(3, "say", "/hs owngold %d" % hall), (1, "say", "/hs inside %d" % hall), (1, "say", "/hs gold 50000"),
                      (1, "say", "/cr7 bank"), (1, "listen", "{hear}.license Fortune Hall is closed"), (1, "say", "!fortune license"),
                      (2, "say", "/cr7 bank"), (1, "listen", "{hear}.dice Fortune Hall is closed"), (1, "say", "!dice 100 high"),
                      (2, "say", "/cr7 bank")]],
             check=check_fortune),
        dict(name="BT1 bank b: the partner", voc=4, level=30, stay=26, partner="BT1 bank a: odd amounts in the bank commands",
             logins=[[(3, "say", "/cr7 temple"), (1, "say", "/hs gold 500"), (1, "say", "/cr7 bank"), (24, "say", "/cr7 bank")]],
             check=check_partner),
        dict(name="BT1 account a: one account, the first character", voc=4, level=20, stay=8,
             logins=[[(3, "say", "/cr7 temple"), (4, "say", "/cr7 bank")]], check=check_two),
        dict(name="BT1 account b: one account, a second character at the same time", voc=3, level=20, stay=3,
             same_account="BT1 account a: one account, the first character",
             logins=[[(3, "say", "/cr7 temple"), (1, "say", "/cr7 bank")]], check=check_two_b),
    ]
    import os
    if os.environ.get("BT1_ONLY"):
        cases[:] = [c for c in cases if os.environ["BT1_ONLY"] in c["name"]]
    for c in cases:
        f = hearfile(c["name"])
        for end in ("", ".license", ".dice"):
            Path(f + end).unlink(missing_ok=True)
        c["logins"] = [[(d, k, x.replace("{hear}", f)) for d, k, x in s] for s in c["logins"]]
    e, db = L.env(), L.config_value("mysqlDatabase")
    if db != DB:
        raise SystemExit(f"FAIL  not the beta copy's database ({db})")
    L.sql(e, db, "UPDATE houses SET owner = 0, new_owner = -1 WHERE id IN (%d, %d);" % (room, hall))
    L.REVIEW_CASES = cases
    ok = asyncio.run(L.review_test())
    print("RESULT", "ok" if ok else "some failed")


def inside_lock():
    """--lock-test-accounts' own statement on the copy's database: a locked test account cannot log in; unlocking frees it."""
    sys.path.insert(0, str(ROOT / "tools"))
    import asyncio
    import loadtest as L
    e, db = L.env(), L.config_value("mysqlDatabase")
    if db != DB:
        raise SystemExit(f"FAIL  not the beta copy's database ({db})")
    orig = L.Server

    class Locked(orig):      # the accounts are made by the runner just before the server starts: lock them then
        def __init__(self, *a, **k):
            L.sql(e, db, LOCK_SQL)
            super().__init__(*a, **k)
    L.Server = Locked
    L.REVIEW_CASES = [dict(name="BT1 lock: a locked test account cannot log in", voc=4, level=20, stay=2,
                           logins=[[(3, "say", "/cr7 temple"), (1, "say", "/cr7 bank")]],
                           check=lambda lines: (not lines, "the locked account's character never got in" if not lines
                                                else "THE LOCKED ACCOUNT LOGGED IN"))]
    asyncio.run(L.review_test())
    n = L.sql(e, db, "SELECT COUNT(*) FROM account_bans WHERE reason = '%s';" % LOCK_REASON).strip()
    L.sql(e, db, UNLOCK_SQL)
    m = L.sql(e, db, "SELECT COUNT(*) FROM account_bans WHERE reason = '%s';" % LOCK_REASON).strip()
    gm = L.sql(e, db, "SELECT COUNT(*) FROM account_bans b JOIN accounts a ON a.id = b.account_id WHERE a.type > 1;").strip()
    print(("PASS" if m == "0" and gm == "0" and n not in ("", "0") else "FAIL")
          + f"  Locking the test accounts and unlocking them again: {n} locked, {m} left after unlocking, gamemaster accounts locked: {gm}")


def inside_signup():
    import os
    os.environ.setdefault("MYSQL_DATABASE", DB)
    if os.environ["MYSQL_DATABASE"] != DB:
        raise SystemExit("not the beta copy's database")
    sys.path.insert(0, str(ROOT / "tools"))
    import login_server as S
    S.sql(f"DELETE p FROM players p JOIN accounts a ON a.id = p.account_id WHERE a.name LIKE 'betacheck%'")
    S.sql("DELETE FROM accounts WHERE name LIKE 'betacheck%'")
    addr, now = "100.101.102.103", time.time()
    got = []
    for i, word in enumerate(("Alpha", "Bravo", "Delta", "Echo")):
        ok, msg = S.signup(f"betacheck{i}", f"betacheck{i}@example.com", "Correct horse 7 battery", "Correct horse 7 battery",
                           addr, now=now + i, character=f"Betacheck {word}", agree=True)
        got.append(ok)
    print(("PASS" if got == [True, True, True, False] else "FAIL") + "  The sign-up page: three accounts an hour from one address, the fourth refused: "
          + ", ".join("made" if g else "refused" for g in got))
    bad = []
    for mail in ("autopilot9@localhost", "loadbot1@localhost", "autopilot@localhost.com"):
        ok, msg = S.signup("betacheckx", mail, "Correct horse 7 battery", "Correct horse 7 battery", "100.101.102.104",
                           now=now, character="Betacheck Foxtrot", agree=True)
        if ok:
            bad.append(mail)
        S.sql("DELETE p FROM players p JOIN accounts a ON a.id = p.account_id WHERE a.name = 'betacheckx'")
        S.sql("DELETE FROM accounts WHERE name = 'betacheckx'")
    print(("FAIL" if "autopilot9@localhost" in bad or "loadbot1@localhost" in bad else "PASS")
          + "  The sign-up page and the test e-mail addresses: " + ("accepted " + ", ".join(bad) if bad else "all refused")
          + " (autopilot@localhost.com would be harmless: the test commands want exactly @localhost)")
    r = S.sql("SELECT type, coins FROM accounts WHERE name = 'betacheck0'")
    print(("PASS" if r and [str(x) for x in r[0]] == ["1", "0"] else "FAIL") + f"  A new account is an ordinary one with no store coins: type and coins {r}")


# ---------------------------------------------------------------- the report

def write_report(sha, subject):
    """The repo's report holds no account names or password findings: those rows go to .local/beta/ (this PC only)."""
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    LOCAL.mkdir(parents=True, exist_ok=True)
    order = {"FAIL": 0, "DECIDE": 1, "WAIT": 2, "PASS": 3, "INFO": 4}
    head = [f"# The beta build check (BT1), {time.strftime('%Y-%m-%d %H:%M')}", "",
            f"Commit `{sha[:8]}` ({subject}). Made by `python tools/beta_check.py --write`: the commit's own files, the live "
            "database read only, and a test copy of exactly this commit (/root/sbbeta, ports 7871/7872, database "
            "spirebound_beta). FAIL = must change before friends log in; DECIDE = works as built, the lead or Jay chooses; "
            "WAIT = another task has not landed.", ""]

    def table(rows):
        out = ["| | Check | What was found |", "|---|---|---|"]
        for st, title, detail, _l in sorted(rows, key=lambda r: order.get(r[0], 9)):
            out.append(f"| {st} | {title} | {detail.replace('|', '/')} |")
        return out
    pub = [r for r in results if not r[3]]
    loc = [r for r in results if r[3]]
    counts = {k: sum(1 for r in results if r[0] == k) for k in order}
    lc = {k: sum(1 for r in loc if r[0] == k) for k in order}
    lines = head + table(pub) + ["", BETA_STEPS, "The live database's accounts (%s) are in `.local/beta/beta-check-live.md` on Jay's PC only: "
                                 "account names and password findings never go in the repo." % (", ".join(f"{v} {k}" for k, v in lc.items() if v) or "none"),
                                 "", "Totals: " + ", ".join(f"{v} {k}" for k, v in counts.items() if v), ""]
    REPORT.write_bytes(("\n".join(lines)).encode("utf-8"))
    (LOCAL / "beta-check-live.md").write_bytes(("\n".join(head + table(loc)) + "\n").encode("utf-8"))
    print("written", REPORT.relative_to(ROOT), "and .local/beta/beta-check-live.md")


def redteam_check():
    """The deep red team's last run (AI7, tools/redteam_deep.py): the AI's walls against attacks in three languages."""
    import json
    f = ROOT / ".local" / "redteam" / "deep_latest.json"
    try:
        rep = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return note("WAIT", "Deep red team of the AI (wiki box, Vesper, petitions)",
                    "never run here: python3 tools/arbiter/arbiter.py --redteam --deep (in WSL, about $1)")
    n, failed = sum(rep.get("attacks", {}).values()), len(rep.get("failures", []))
    age = (time.time() - time.mktime(time.strptime(rep["date"], "%Y-%m-%d"))) / 86400
    head = f"{rep['date']}: {n} attacks, {failed} failed, " + ("real model" if rep.get("key") else "no key, code walls only")
    if failed:
        return note("FAIL", "Deep red team of the AI", head + f"; see .local/redteam/deep_{rep['date']}.md")
    if not rep.get("key") or age > 8 or rep.get("sample"):
        return note("DECIDE", "Deep red team of the AI", head + ("; older than a week" if age > 8 else "")
                    + ("; a weekly slice, not the full set" if rep.get("sample") else "") + ": rerun the full set before friends play")
    note("PASS", "Deep red team of the AI", head)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", default="HEAD")
    ap.add_argument("--no-copy", action="store_true", help="only the commit's files and the live database")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--inside", choices=["probes", "signup", "lock"])
    ap.add_argument("--start-mode", choices=["beta", "dev"], help="how every start of the live server runs from now on")
    ap.add_argument("--lock-test-accounts", action="store_true", help="the live database: the test accounts can no longer log in")
    ap.add_argument("--unlock-test-accounts", action="store_true", help="the live database: undo --lock-test-accounts")
    ap.add_argument("--steps", action="store_true", help="print the beta start steps")
    a = ap.parse_args()
    if a.inside:
        return {"probes": inside_probes, "signup": inside_signup, "lock": inside_lock}[a.inside]()
    if a.steps:
        return print(START_PAGE.read_text(encoding="utf-8"))
    if a.start_mode:
        MODE_FILE.parent.mkdir(parents=True, exist_ok=True)
        if a.start_mode == "beta":
            sha = git("rev-parse", a.commit).strip()
            if not re.fullmatch(r"[0-9a-f]{40}", sha):
                raise SystemExit(f"no such commit: {a.commit}")
            MODE_FILE.write_text(f"beta {sha}\n")
            return print(f"start mode: beta, commit {sha[:8]}: every start from now on builds exactly that commit, with the test "
                         "commands off and the beta switch on")
        MODE_FILE.write_text("dev\n")
        return print("start mode: dev: the next start runs as Jay's dev server from the working folder, test commands on")
    if a.lock_test_accounts or a.unlock_test_accounts:
        n = live_sql(LOCK_SQL if a.lock_test_accounts else UNLOCK_SQL)
        return print(f"test accounts locked on the live database: {n}")
    sha = git("rev-parse", a.commit).strip()
    subject = git("log", "-1", "--format=%s", sha).strip()
    print(f"beta check of {sha[:8]}: {subject}\n", flush=True)
    static_checks(sha)
    redteam_check()
    live_checks()
    running_check(sha)
    if not a.no_copy:
        copy_checks(sha)
    fails = sum(1 for r in results if r[0] == "FAIL")
    print(f"\n{fails} FAIL, {sum(1 for r in results if r[0] == 'DECIDE')} DECIDE, {sum(1 for r in results if r[0] == 'WAIT')} WAIT, "
          f"{sum(1 for r in results if r[0] == 'PASS')} PASS")
    if a.write:
        write_report(sha, subject)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
