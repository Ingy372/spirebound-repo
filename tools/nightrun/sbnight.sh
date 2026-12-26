#!/usr/bin/env bash
# The night run's own server (design 10): /root/sbnight, its own ports and database, apart from Jay's live server
# (/root/sb, 7171/7172/8080, database spirebound) and the boot-test copies (/root/sbtest*). Run inside WSL as root.
#
#   bash tools/nightrun/sbnight.sh start     copy today's code, build, start the server and its login service
#   bash tools/nightrun/sbnight.sh stop      stop both
#   bash tools/nightrun/sbnight.sh status    "online" or "offline"
#   bash tools/nightrun/sbnight.sh wipe      empty the night database (a fresh climb), then start
#
# Ports: game 7572, login/status 7571, login service (HTTP) 8580. Database: spirebound_night.
# SPIRE_DEV=0: the test-only commands (/pilot ...) are not even loaded, so a tester cannot use a shortcut.
# SPIRE_SHOP_TEST=1 (SH8): the Spire Shop is on here, with test coins for the test accounts (dev_shoptest.lua), so the
# testers can shop (tools/nightrun/shopper.py). It is off on every other server until launch.
# The Arbiter's AI helper (tools/arbiter/arbiter.py) is never started here: no AI model runs during a night run.
set -euo pipefail
W="${SPIRE_WIN_REPO:-/mnt/c/Users/Muth3/Desktop/spirebound-repo}"
# NR9 (design 14.4): a night run builds from ONE recorded commit, exported to .local/nightrun/frozen/<commit> (a copy,
# never a link); NIGHT_SRC points there. Without it, today's working folder is copied (proofs, checks by day).
SRC="${NIGHT_SRC:-$W}"
T=/root/sbnight
DB=spirebound_night
LOGDIR="$W/.local/nightrun"
mkdir -p "$LOGDIR"
export MYSQL_HOST=127.0.0.1 MYSQL_USER=spire MYSQL_PASS=spiretest MYSQL_DATABASE=$DB SPIRE_DEV=0 SPIRE_DMGSTAT=1 SPIRE_SHOP_TEST=1 SPIRE_NO_WEEKEND=1

stop() {
  pkill -f "$T/.build/server/canary" 2>/dev/null || true
  pkill -f "night_login.py 8580" 2>/dev/null || true
  for _ in $(seq 1 30); do pgrep -f "$T/.build/server/canary" >/dev/null || break; sleep 1; done
  pkill -9 -f "$T/.build/server/canary" 2>/dev/null || true
}

status() {
  if pgrep -f "$T/.build/server/canary" >/dev/null && ss -ltn | grep -q ':7572 ' && ss -ltn | grep -q ':8580 '; then
    echo online; else echo offline; fi
}

start() {
  stop
  mkdir -p "$T"
  rsync -a --delete --exclude .git --exclude .claude --exclude .build --exclude .cache --exclude .local --exclude backups \
    --exclude screenshots --exclude 'server/local.env' "$SRC/" "$T/" --exclude '.build/'
  mkdir -p "$T/.cache"; rsync -a /root/sb/.cache/ "$T/.cache/" 2>/dev/null || true
  cd "$T"
  find tools -name '*.sh' -o -name '*.py' | xargs sed -i 's/\r$//'
  service mariadb start >/dev/null 2>&1 || true
  for _ in $(seq 1 20); do mysqladmin ping >/dev/null 2>&1 && break; sleep 1; done
  mysql -uroot -hlocalhost --protocol=socket -e "CREATE DATABASE IF NOT EXISTS \`$DB\`; GRANT ALL ON \`$DB\`.* TO 'spire'@'localhost'; GRANT ALL ON \`$DB\`.* TO 'spire'@'127.0.0.1'; FLUSH PRIVILEGES;"
  python3 tools/build_server.py --offline > "$LOGDIR/build.log" 2>&1 || python3 tools/build_server.py >> "$LOGDIR/build.log" 2>&1
  B="$T/.build/server"
  sed -i -E 's/^loginProtocolPort = 7171/loginProtocolPort = 7571/; s/^statusProtocolPort = 7171/statusProtocolPort = 7571/; s/^gameProtocolPort = 7172/gameProtocolPort = 7572/' "$B/config.lua"
  grep -q '^gameProtocolPort = 7572' "$B/config.lua" || { echo "FAIL: could not move the night server's ports"; exit 1; }
  grep -q "mysqlDatabase = \"$DB\"" "$B/config.lua" || sed -i -E "s/^mysqlDatabase = \".*\"/mysqlDatabase = \"$DB\"/" "$B/config.lua"
  grep -q "mysqlDatabase = \"$DB\"" "$B/config.lua" || { echo "FAIL: the night server is not on its own database"; exit 1; }
  MY=(mysql -h127.0.0.1 -uspire -pspiretest "$DB")
  if ! "${MY[@]}" -N -e "SHOW TABLES LIKE 'server_config'" 2>/dev/null | grep -q server_config; then "${MY[@]}" < "$B/schema.sql"; fi
  "${MY[@]}" < "$T/server/sql/dev_accounts.sql"     # the autopilot test accounts (their e-mails mark them as test characters)
  cp "$T/tools/login_server.py" "$T/tools/night_login.py"   # its own name: Jay's server start stops every login_server.py
  cd "$T/tools"
  SPIRE_GAME_PORT=7572 setsid python3 night_login.py 8580 > "$LOGDIR/login.log" 2>&1 < /dev/null &
  cd "$B"
  # the log is kept across restarts (2026-12-09: a restart wiped the night's errors before 06:05): appended, each start
  # marked, and only this start's lines are read for "server online!"
  touch "$LOGDIR/server.log"
  N=$(wc -l < "$LOGDIR/server.log")
  echo "---- night server start $(date '+%Y-%m-%d %H:%M:%S') ----" >> "$LOGDIR/server.log"
  # its own process name: the live server's stop script stops every process called "canary" (pkill -x canary), which
  # shut the night server down in the middle of a measured run when live was restarted (2026-12-11); as tools/loadtest.py
  cp "$B/canary" "$B/canary-night"
  setsid "$B/canary-night" >> "$LOGDIR/server.log" 2>&1 < /dev/null &
  for _ in $(seq 1 180); do tail -n +$((N + 1)) "$LOGDIR/server.log" | grep -q "server online!" && break; sleep 1; done
  status
}

case "${1:-status}" in
  start) start ;;
  stop) stop; echo stopped ;;
  status) status ;;
  wipe) stop; mysql -uroot -hlocalhost --protocol=socket -e "DROP DATABASE IF EXISTS \`$DB\`"; start ;;
  *) echo "usage: sbnight.sh start|stop|status|wipe"; exit 2 ;;
esac
