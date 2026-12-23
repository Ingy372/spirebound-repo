#!/usr/bin/env bash
# PL12: goes back to the release that ran before the last update (or one named with --to). Run as root:
#   bash tools/host/rollback.sh [--to <release folder name>] [--with-database]
# --with-database also puts the database back as it was just before that update (its backup); without it, the
# characters keep everything they did since (the usual choice: only the game's files go back).
set -euo pipefail
TO=""; DATA=0
while [[ $# -gt 0 ]]; do
  case "$1" in --to) TO="$2"; shift 2 ;; --with-database) DATA=1; shift ;; *) echo "unknown option: $1"; exit 2 ;; esac
done
[[ $EUID -eq 0 ]] || { echo "Run as root."; exit 1; }
set -a; source /etc/spirebound/env; set +a
BASE="$SPIRE_BASE"
TO="${TO:-$(cat "$BASE/previous" 2>/dev/null)}"
[[ -n "$TO" && -d "$BASE/releases/$TO" ]] || { echo "No release to go back to (${TO:-none})."; exit 1; }
NOW=$(basename "$(readlink -f "$BASE/current")")
echo "== going back from $NOW to $TO"
systemctl stop spirebound-game
ln -sfn "$BASE/releases/$TO" "$BASE/current"
if [[ $DATA == 1 ]]; then
  F=$(cat "$BASE/previous_backup")
  echo "== putting the database back from $(basename "$F")"
  env -u MYSQL_HOST -u MYSQL_TCP_PORT bash "$BASE/current/tools/db_wsl.sh" restore "$BASE/current" "$F" | tail -1
fi
echo "$NOW" > "$BASE/previous"
systemctl reset-failed spirebound-game 2>/dev/null || true    # a planned start is not a crash: it must not use up the crash limit
systemctl restart spirebound-game spirebound-web spirebound-watch
for _ in $(seq 1 300); do
  if (exec 3<>/dev/tcp/127.0.0.1/$SPIRE_GAME_PORT) 2>/dev/null; then echo "$TO" > "$BASE/last_good"; echo "back on $TO"; exit 0; fi
  sleep 1
done
echo "FAILED: $TO did not come up either (journalctl -u spirebound-game, $BASE/logs/server.log)"; exit 1
