#!/usr/bin/env bash
# Boot test (ROADMAP: must pass after every task).
# Builds .build/server, makes sure the database exists, starts Canary,
# waits for "server online!", runs in-game tests if any, stops it, and
# fails on any [error] line that is not on the allow-list below.
#
# Usage: tools/test_boot.sh [--offline] [seconds-to-wait, default 90]
# Needs: python3, a running MariaDB/MySQL reachable with MYSQL_* settings
#        (env or server/local.env). On a fresh Linux box run with
#        SPIRE_SETUP_DB=1 as root to create the database and user.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OFFLINE=""
if [[ "${1:-}" == "--offline" ]]; then OFFLINE="--offline"; shift; fi
WAIT="${1:-90}"

[[ -f "$ROOT/server/local.env" ]] && set -a && source "$ROOT/server/local.env" && set +a
# The boot test has its own database: its in-game tests write world state (floors opened, accounts reset), and on
# 2026-11-23 a test that failed half-way left Floors 1-2 "opened" in the database Jay plays on. Never Jay's world.
: "${MYSQL_HOST:=127.0.0.1}" "${MYSQL_USER:=spire}" "${MYSQL_PASS:=spiretest}"
MYSQL_DATABASE="${SPIRE_TEST_DATABASE:-spirebound_test}"
export MYSQL_HOST MYSQL_USER MYSQL_PASS MYSQL_DATABASE

python3 "$ROOT/tools/check_names.py" | tail -1
python3 "$ROOT/tools/check_names.py" >/dev/null || { echo "FAIL: banned names"; exit 1; }

python3 "$ROOT/tools/gen_site.py" --check || { echo "FAIL: website build"; exit 1; }
python3 "$ROOT/tools/login_server.py" --selftest || { echo "FAIL: login service safety checks"; exit 1; }
python3 "$ROOT/tools/name_rules.py" --selftest || { echo "FAIL: name checker"; exit 1; }
python3 "$ROOT/tools/gen_name_lists.py" --check || { echo "FAIL: the server's name lists (run python tools/gen_name_lists.py)"; exit 1; }
python3 "$ROOT/tools/gen_season.py" --check || { echo "FAIL: the season calendar (run python tools/gen_season.py)"; exit 1; }
python3 "$ROOT/tools/arbiter/arbiter.py" --selftest || { echo "FAIL: the Arbiter's helper"; exit 1; }
python3 "$ROOT/tools/sorted_copy.py" --selftest || { echo "FAIL: the boot test's alphabetical copy"; exit 1; }
python3 "$ROOT/tools/arbiter/nightwatch.py" --selftest || { echo "FAIL: the Arbiter's night watch"; exit 1; }
python3 "$ROOT/tools/gen_rewards.py" --selftest >/dev/null || { echo "FAIL: the gold-fountain guard no longer sees an opened floor's shops (CR6)"; exit 1; }
python3 "$ROOT/tools/account_security.py" --selftest || { echo "FAIL: account security"; exit 1; }
python3 "$ROOT/tools/player_rules.py" --selftest || { echo "FAIL: rulebook (run python tools/player_rules.py --write-md)"; exit 1; }
python3 "$ROOT/tools/site_snapshot.py" --selftest || { echo "FAIL: website snapshot"; exit 1; }
python3 "$ROOT/tools/make_friend_client.py" --selftest || { echo "FAIL: friend installers"; exit 1; }
python3 "$ROOT/tools/make_item_icons.py" --check >/dev/null || { echo "FAIL: the item icon install list (python tools/make_item_icons.py --check)"; exit 1; }
python3 "$ROOT/tools/check_commands.py" || { echo "FAIL: a player command has no button (R19)"; exit 1; }
python3 "$ROOT/tools/check_client_words.py" || { echo "FAIL: the client still shows a Tibia blessing name on death (FB13)"; exit 1; }
python3 "$ROOT/tools/gen_client_names.py" --check || { echo "FAIL: a custom item would show Tibia's name in the client (python tools/gen_client_names.py)"; exit 1; }
python3 "$ROOT/tools/check_materials.py" || { echo "FAIL: a material does not say where it drops"; exit 1; }
python3 "$ROOT/tools/check_dev_gates.py" || { echo "FAIL: a test-only script loads on a public server (review A6-2)"; exit 1; }
python3 "$ROOT/tools/npc_words_check.py" || { echo "FAIL: an NPC does not hear a word it highlights"; exit 1; }
python3 "$ROOT/tools/check_npc_text.py" || { echo "FAIL: an NPC line would vanish in the client"; exit 1; }
python3 "$ROOT/tools/check_stated_numbers.py" >/dev/null || { echo "FAIL: a text states a level the game does not use (python tools/check_stated_numbers.py)"; exit 1; }
python3 "$ROOT/tools/nightrun/coverage.py" --selftest || { echo "FAIL: a system or NPC has no line in tools/nightrun/coverage.json"; exit 1; }
python3 "$ROOT/tools/nightrun/night.py" selftest >/dev/null || { echo "FAIL: the night testers cannot play something the game now has: a yard gate, an NPC question or a system (python tools/nightrun/night.py selftest)"; exit 1; }
# R4: a normal start must never touch the GM test account (only the dev-only step does)
if grep -q "dev_accounts.sql" "$ROOT/tools/run_server_wsl.sh" "$ROOT/windows/Start-Spirebound.ps1"; then
  echo "FAIL: a normal start re-creates the test accounts"; exit 1; fi
grep -q 'authType = "session"' "$ROOT/server/config-overrides.lua" || { echo "FAIL: the game server must take session tokens, not passwords"; exit 1; }
python3 "$ROOT/tools/gen_i18n.py" >/dev/null && git -C "$ROOT" diff --quiet -- server/data-spirebound/lib/spirebound/i18n_pt.lua server/data-spirebound/lib/spirebound/i18n_es.lua 2>/dev/null || true
python3 "$ROOT/tools/check_i18n.py" || { echo "FAIL: a Portuguese or Spanish line lost its English line or its {keywords} (python tools/check_i18n.py)"; exit 1; }

python3 "$ROOT/tools/build_server.py" $OFFLINE
B="$ROOT/.build/server"
# The engine loads scripts in the order the disk lists them, and our scripts rely on the Windows drive's alphabetical
# order (Jay's PC). A Linux disk (the cloud, GitHub's runners) lists them scrambled, so there the boot test runs from an
# alphabetical copy on a RAM disk (tools/sorted_copy.py; 2026-12-21: 10 in-game tests failed from load order alone).
case "$(stat -f -c %T "$B" 2>/dev/null || echo unknown)" in
  v9fs|9p|drvfs|fuseblk|ntfs*) ;;
  *) if [[ -d /dev/shm && -w /dev/shm ]] && SB=$(python3 "$ROOT/tools/sorted_copy.py" "$B" "${SPIRE_SORTED_DIR:-/dev/shm/spirebound-boot}"); then
       B="$SB"; echo "boot test runs from an alphabetical copy: $B"
     else echo "warning: scripts load in this disk's own order (no alphabetical copy)"; fi ;;
esac

# Cloud/CI convenience: start a local MariaDB if none is answering and we're allowed to
if ! mysqladmin -h"$MYSQL_HOST" ping >/dev/null 2>&1 && [[ "$(id -u)" == "0" ]] && command -v service >/dev/null; then
  service mariadb start >/dev/null 2>&1 || true; sleep 3
fi
if [[ "${SPIRE_SETUP_DB:-0}" == "1" || "$(id -u)" == "0" ]]; then
  mysql -uroot -hlocalhost --protocol=socket -e "CREATE DATABASE IF NOT EXISTS \`$MYSQL_DATABASE\`; CREATE USER IF NOT EXISTS '$MYSQL_USER'@'localhost' IDENTIFIED BY '$MYSQL_PASS'; CREATE USER IF NOT EXISTS '$MYSQL_USER'@'127.0.0.1' IDENTIFIED BY '$MYSQL_PASS'; GRANT ALL ON \`$MYSQL_DATABASE\`.* TO '$MYSQL_USER'@'localhost'; GRANT ALL ON \`$MYSQL_DATABASE\`.* TO '$MYSQL_USER'@'127.0.0.1'; FLUSH PRIVILEGES;" || true
fi
[[ "$MYSQL_DATABASE" == "spirebound" ]] && { echo "FAIL: the boot test must not use the game's database"; exit 1; }
MY=(mysql -h"$MYSQL_HOST" -u"$MYSQL_USER" -p"$MYSQL_PASS" "$MYSQL_DATABASE")
if ! "${MY[@]}" -N -e "SHOW TABLES LIKE 'server_config'" | grep -q server_config; then
  echo "importing schema"; "${MY[@]}" < "$B/schema.sql"
fi
# Local test accounts (roadmap 1.6); safe to repeat
"${MY[@]}" < "$ROOT/server/sql/dev_accounts.sql"
# The test database is shared with tools/loadtest.py, whose cases open floors on purpose (/rv hlprep, privprep). A case
# that stopped half-way left Floor 2 open, and the next boot test then failed tests that expect a fresh, sealed tower
# (seen 2026-12-21: the Floor 2 gate's boulder and a keeper's sealed-tower line). Every boot test starts sealed.
if "${MY[@]}" -N -e "SHOW TABLES LIKE 'kv_store'" | grep -q kv_store; then
  "${MY[@]}" -e "DELETE FROM kv_store WHERE key_name LIKE 'spirebound-floors.%'"
fi
ACC=$("${MY[@]}" -N -e "SELECT COUNT(*) FROM accounts WHERE name='jay'")
CHARS=$("${MY[@]}" -N -e "SELECT COUNT(*) FROM players p JOIN accounts a ON a.id=p.account_id WHERE a.name='jay' AND p.name IN ('Jay','Climber')")
if [[ "$ACC" != "1" || "$CHARS" != "2" ]]; then echo "FAIL: dev accounts (accounts=$ACC characters=$CHARS)"; exit 1; fi
echo "dev account jay: 1 account, 2 characters"

# a command of ours that Canary also has: Canary's answers and ours never does (!bless, found by the guided test 2026-12-28)
words() { grep -rhoE '^[^-]*TalkAction\("[^"]+"' "$1" --include='*.lua' | sed -E 's/.*TalkAction\("//; s/"$//' | sort -u; }
CLASH="$(comm -12 <(words "$B/data/scripts") <(words "$B/data-spirebound/scripts") | tr '\n' ' ')"
[[ -z "$CLASH" ]] || { echo "FAIL: commands both Canary and ours answer (empty Canary's in server/core-overrides): $CLASH"; exit 1; }
LOG="$ROOT/.build/boot.log"
cd "$B"
SPIRE_TESTS=1 ./canary > "$LOG" 2>&1 &
PID=$!
ok=0
for _ in $(seq 1 "$WAIT"); do
  if grep -q "server online!" "$LOG"; then ok=1; break; fi
  if ! kill -0 $PID 2>/dev/null; then break; fi
  sleep 1
done
# let startup scripts and in-game tests finish (R18: a fixed 5 s was too short on slow GitHub runners)
CRASHED=""
for _ in $(seq 1 60); do
  grep -q '\[SPIRETEST\] done' "$LOG" && break
  if ! kill -0 $PID 2>/dev/null; then CRASHED=1; break; fi
  sleep 1
done
sleep 2
kill -0 $PID 2>/dev/null || CRASHED=1
if [[ -n "$CRASHED" ]]; then
  CODE=0; wait $PID 2>/dev/null || CODE=$?
  echo "FAIL: the server stopped by itself (exit code $CODE) before the test run ended. Last lines of .build/boot.log:"
  tail -40 "$LOG"; exit 1
fi
kill -INT $PID 2>/dev/null || true
for _ in $(seq 1 20); do kill -0 $PID 2>/dev/null || break; sleep 1; done
kill -9 $PID 2>/dev/null || true

# Allowed noise: missing RSA key file on test boxes (a key is generated for real installs),
# running as root in the cloud box, Lua API doc generation (no source tree in release builds).
# Boosted creature/boss (a Tibia daily bonus) need Tibia bestiary data, which Spirebound monsters do not use.
# registerWheelSpellTable: the Wheel of Destiny is off, but the engine still looks for Tibia's spells, which we replaced.
ALLOW='key.pem not found|executed as root|Lua API documentation|loadBoostedCreature|loadBoostedBoss|registerWheelSpellTable'
ERRS=$(grep -E '\[(error|critical)\]' "$LOG" | grep -v -E "$ALLOW" || true)
WARNS=$(grep -E '\[warning\]' "$LOG" | grep -v -E "$ALLOW" || true)
TESTFAIL=$(grep -E '\[SPIRETEST\] FAIL' "$LOG" || true)
TESTPASS=$(grep -c -E '\[SPIRETEST\] PASS' "$LOG" || true)

echo "---- boot test ----"
[[ -n "$WARNS" ]] && { echo "warnings:"; echo "$WARNS" | sort | uniq -c | head -20; }
echo "in-game tests passed: $TESTPASS"
if [[ $ok -ne 1 ]]; then echo "FAIL: server never printed 'server online!' (log: .build/boot.log)"; tail -20 "$LOG"; exit 1; fi
if [[ -n "$ERRS" ]]; then echo "FAIL: errors in boot log:"; echo "$ERRS" | head -20; exit 1; fi
if ! grep -q '\[SPIRETEST\] done' "$LOG"; then echo "FAIL: in-game test runner never finished"; exit 1; fi
if [[ -n "$TESTFAIL" ]]; then echo "FAIL: in-game tests:"; echo "$TESTFAIL"; exit 1; fi
echo "PASS: server online, 0 errors"
