#!/usr/bin/env bash
# PL12: moves the server to another commit, with a way back. Run as root:
#   bash tools/host/update.sh --ref <commit, branch or tag> [--from <git repository>] [--wait 300]
# 1. builds the new release beside the running one (players keep playing meanwhile);
# 2. takes a database backup (kept as the way back for the data);
# 3. stops the server (it saves), points current at the new release, starts it again;
# 4. waits for the game port: if it does not answer in time, goes straight back (rollback.sh) and says so.
set -euo pipefail
REF=""; FROM=""; WAIT=300
while [[ $# -gt 0 ]]; do
  case "$1" in --ref) REF="$2"; shift 2 ;; --from) FROM="$2"; shift 2 ;; --wait) WAIT="$2"; shift 2 ;; *) echo "unknown option: $1"; exit 2 ;; esac
done
[[ $EUID -eq 0 && -n "$REF" ]] || { echo "Run as root with --ref <commit or branch>."; exit 2; }
set -a; source /etc/spirebound/env; set +a
BASE="$SPIRE_BASE"; HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FROM="${FROM:-$(cat /etc/spirebound/source)}"
OLD=$(basename "$(readlink -f "$BASE/current")")
echo "== 1. building $REF (the server keeps running on $OLD)"
REL=$(bash "$HERE/release.sh" "$FROM" "$REF")
echo "== 2. database backup"
env -u MYSQL_HOST -u MYSQL_TCP_PORT bash "$BASE/current/tools/db_wsl.sh" backup "$BASE/current" | tail -1
ls -1t "$BASE"/backups/spirebound_2*.sql.zip | head -1 > "$BASE/previous_backup"
echo "$OLD" > "$BASE/previous"
echo "== 3. switching to $(basename "$REL")"
systemctl stop spirebound-game
ln -sfn "$REL" "$BASE/current"
systemctl reset-failed spirebound-game 2>/dev/null || true    # a planned start is not a crash: it must not use up the crash limit
systemctl restart spirebound-game spirebound-web spirebound-watch
echo "== 4. waiting up to $WAIT s for the game port"
for _ in $(seq 1 "$WAIT"); do
  if (exec 3<>/dev/tcp/127.0.0.1/$SPIRE_GAME_PORT) 2>/dev/null; then
    basename "$REL" > "$BASE/last_good"
    echo "updated: $(basename "$REL") is running (back with: bash $HERE/rollback.sh)"
    exit 0
  fi
  sleep 1
done
echo "FAILED: the new release did not come up in $WAIT s: going back to $OLD"
bash "$HERE/rollback.sh"
exit 1
