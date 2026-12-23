#!/usr/bin/env bash
# A raid test server (FW4 rerun, 2026-12-22): /root/sbraid with its own ports and database, apart from Jay's live
# server (/root/sb, 7171/7172/8080, database spirebound), the night server (/root/sbnight, 7571/7572/8580) and the
# boot-test copies (/root/sbtest*). For the ten-Pilot boss raids and party walks of tools/raid_play.py and
# tools/claude_play.py when live or the night server is busy. Run inside WSL as root:
#
#   bash tools/raid_server.sh start     copy today's working folder, build, start the server and its login service
#   bash tools/raid_server.sh stop      stop both
#   bash tools/raid_server.sh status    "online" or "offline"
#   bash tools/raid_server.sh wipe      empty the raid database, then start
#
# Ports: game 7672, login/status 7671, login service (HTTP) 8680. Database: spirebound_raid. SPIRE_DEV=1: the
# /pilot test commands load (the raid sets levels, gear and potions with them). The client side is
# SPIRE_CLIENT_SET=raid (.local/client_raid, made by `python tools/raid_play.py client`).
set -euo pipefail
W="${SPIRE_WIN_REPO:-/mnt/c/Users/Muth3/Desktop/spirebound-repo}"
T=/root/sbraid
DB=spirebound_raid
# SPIRE_RAID_LOGDIR: a start from a clean copy of the last commit (SPIRE_WIN_REPO pointing at it, so other sessions'
# half-done edits stay out) still keeps its logs where raid_play reads them
LOGDIR="${SPIRE_RAID_LOGDIR:-$W/.local/raid}"
mkdir -p "$LOGDIR"
export MYSQL_HOST=127.0.0.1 MYSQL_USER=spire MYSQL_PASS=spiretest MYSQL_DATABASE=$DB SPIRE_DEV=1 SPIRE_BOSSLOG=1

stop() {
  pkill -f "$T/.build/server/canary-raid" 2>/dev/null || true
  pkill -f "raid_login.py 8680" 2>/dev/null || true
  for _ in $(seq 1 30); do pgrep -f "$T/.build/server/canary-raid" >/dev/null || break; sleep 1; done
  pkill -9 -f "$T/.build/server/canary-raid" 2>/dev/null || true
}

status() {
  if pgrep -f "$T/.build/server/canary-raid" >/dev/null && ss -ltn | grep -q ':7672 ' && ss -ltn | grep -q ':8680 '; then
    echo online; else echo offline; fi
}

start() {
  stop
  mkdir -p "$T"
  rsync -a --delete --exclude .git --exclude .claude --exclude .build --exclude .cache --exclude .local --exclude backups \
    --exclude screenshots --exclude 'server/local.env' "$W/" "$T/" --exclude '.build/'
  mkdir -p "$T/.cache"; rsync -a /root/sb/.cache/ "$T/.cache/" 2>/dev/null || true
  cd "$T"
  find tools -name '*.sh' -o -name '*.py' | xargs sed -i 's/\r$//'
  service mariadb start >/dev/null 2>&1 || true
  for _ in $(seq 1 20); do mysqladmin ping >/dev/null 2>&1 && break; sleep 1; done
  mysql -uroot -hlocalhost --protocol=socket -e "CREATE DATABASE IF NOT EXISTS \`$DB\`; GRANT ALL ON \`$DB\`.* TO 'spire'@'localhost'; GRANT ALL ON \`$DB\`.* TO 'spire'@'127.0.0.1'; FLUSH PRIVILEGES;"
  python3 tools/build_server.py --offline > "$LOGDIR/build.log" 2>&1 || python3 tools/build_server.py >> "$LOGDIR/build.log" 2>&1
  B="$T/.build/server"
  sed -i -E 's/^loginProtocolPort = 7171/loginProtocolPort = 7671/; s/^statusProtocolPort = 7171/statusProtocolPort = 7671/; s/^gameProtocolPort = 7172/gameProtocolPort = 7672/' "$B/config.lua"
  grep -q '^gameProtocolPort = 7672' "$B/config.lua" || { echo "FAIL: could not move the raid server's ports"; exit 1; }
  grep -q "mysqlDatabase = \"$DB\"" "$B/config.lua" || sed -i -E "s/^mysqlDatabase = \".*\"/mysqlDatabase = \"$DB\"/" "$B/config.lua"
  grep -q "mysqlDatabase = \"$DB\"" "$B/config.lua" || { echo "FAIL: the raid server is not on its own database"; exit 1; }
  # (2026-12-23) the engine's daily save shuts the server down at 06:05; the live and night servers start again by their
  # own scripts, the raid server did not and a fight was lost: a test server stays up through the save
  sed -i -E 's/^globalServerSaveShutdown = true/globalServerSaveShutdown = false/' "$B/config.lua"
  MY=(mysql -h127.0.0.1 -uspire -pspiretest "$DB")
  if ! "${MY[@]}" -N -e "SHOW TABLES LIKE 'server_config'" 2>/dev/null | grep -q server_config; then "${MY[@]}" < "$B/schema.sql"; fi
  "${MY[@]}" < "$T/server/sql/dev_accounts.sql"     # the autopilot and raid Pilot test accounts
  cp "$T/tools/login_server.py" "$T/tools/raid_login.py"   # its own name: Jay's server start stops every login_server.py
  cd "$T/tools"
  SPIRE_GAME_PORT=7672 setsid python3 raid_login.py 8680 > "$LOGDIR/login.log" 2>&1 < /dev/null &
  cd "$B"
  touch "$LOGDIR/server.log"
  N=$(wc -l < "$LOGDIR/server.log")
  echo "---- raid server start $(date '+%Y-%m-%d %H:%M:%S') ----" >> "$LOGDIR/server.log"
  # its own process name: the live server's stop script stops every process called "canary"
  cp "$B/canary" "$B/canary-raid"
  setsid "$B/canary-raid" >> "$LOGDIR/server.log" 2>&1 < /dev/null &
  for _ in $(seq 1 240); do tail -n +$((N + 1)) "$LOGDIR/server.log" | grep -q "server online!" && break; sleep 1; done
  status
}

case "${1:-status}" in
  start) start ;;
  stop) stop; echo stopped ;;
  status) status ;;
  wipe) stop; mysql -uroot -hlocalhost --protocol=socket -e "DROP DATABASE IF EXISTS \`$DB\`"; start ;;
  *) echo "usage: raid_server.sh start|stop|status|wipe"; exit 2 ;;
esac
