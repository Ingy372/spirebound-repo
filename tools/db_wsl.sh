#!/usr/bin/env bash
# Backup / restore of the Spirebound database that lives in WSL. Used by windows\Backup-Spirebound.bat,
# windows\Restore-Spirebound.bat and Start-Spirebound.bat.
#   db_wsl.sh backup  <windows-repo-path-as-seen-from-WSL> [hourly|nightly]
#     (PL13: no kind = the backup taken at every start and restart, newest 14 kept; "hourly" keeps the newest 24 and is
#     skipped when the live server is not running; "nightly" keeps the newest 30. windows\Install-Backup-Schedule.ps1
#     has Windows take them. Every kind is named spirebound_*.sql.zip, so restore picks the newest of any kind.)
#   db_wsl.sh restore <windows-repo-path-as-seen-from-WSL> [file.zip]
set -euo pipefail
CMD="${1:?backup or restore}"; ROOT="${2:?repo path}"; FILE="${3:-}"
DB="${MYSQL_DATABASE:-spirebound}"
# every command here is the database's root through the local socket: the game's own MYSQL_HOST, port and password
# (set on a rented host, tools/host/) must not send it over the network, where root is refused
unset MYSQL_HOST MYSQL_TCP_PORT MYSQL_PWD
OUT="$ROOT/backups"; mkdir -p "$OUT"
service mariadb start >/dev/null 2>&1 || true
for _ in $(seq 1 20); do mysqladmin ping >/dev/null 2>&1 && break; sleep 1; done
mysql -e "USE \`$DB\`" 2>/dev/null || { echo "There is no Spirebound database yet (start the game once first)."; exit 1; }

KIND="${3:-}"
case "$KIND" in ""|hourly|nightly) ;; *) [[ "$CMD" == backup ]] && { echo "Unknown backup kind: $KIND (hourly or nightly)"; exit 1; } ;; esac

backup() {
  local stamp f prefix keep
  stamp=$(date +%Y-%m-%d_%H-%M-%S)
  if [[ "$CMD" == backup && -n "$KIND" ]]; then prefix="spirebound_${KIND}_"; else prefix="spirebound_"; fi
  case "$prefix" in spirebound_hourly_) keep=24 ;; spirebound_nightly_) keep=30 ;; *) keep=14 ;; esac
  f="$OUT/$prefix$stamp.sql"
  mysqldump --single-transaction --routines "$DB" > "$f"
  [[ $(stat -c %s "$f") -gt 1000 ]] || { rm -f "$f"; echo "The backup did not work."; exit 1; }
  python3 - "$f" <<'PY'
import sys, zipfile, os
f = sys.argv[1]
with zipfile.ZipFile(f + ".zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.write(f, os.path.basename(f))
os.remove(f)
PY
  echo "Backup saved: $f.zip"
  # each kind keeps its own newest copies (the plain ones are spirebound_2..., so hourly ones never push out the rest)
  if [[ "$prefix" == spirebound_ ]]; then
    ls -1t "$OUT"/spirebound_2*.sql.zip | tail -n +$((keep + 1)) | xargs -r rm -f
  else
    ls -1t "$OUT"/"$prefix"*.sql.zip | tail -n +$((keep + 1)) | xargs -r rm -f
  fi
}

if [[ "$CMD" == backup && "$KIND" == hourly ]]; then
  # only while the live server runs (its program in /root/sb): nothing changes when it is off
  LIVE=0
  for p in $(pgrep -x canary); do [[ "$(readlink /proc/$p/exe 2>/dev/null)" == /root/sb/.build/server/canary ]] && LIVE=1; done
  [[ $LIVE == 1 || "${SPIRE_BACKUP_ANYWAY:-0}" == 1 ]] || { echo "The live server is not running: no hourly backup needed."; exit 0; }
fi
if [[ "$CMD" == backup ]]; then backup; exit 0; fi

# refuse only while the LIVE server (its program in /root/sb) runs: the night server and test copies are other databases
source <(tr -d '\r' < "$ROOT/tools/sb_procs.sh")
if [[ "$DB" == spirebound && -n "$(sb_game /root/sb)" ]]; then echo "The server is still running. Run Stop Spirebound first."; exit 1; fi
if [[ -z "$FILE" ]]; then FILE=$(ls -1t "$OUT"/spirebound_*.sql.zip 2>/dev/null | head -n 1 || true); fi
[[ -n "$FILE" && -f "$FILE" ]] || { echo "There are no backups to restore."; exit 1; }
backup   # safety copy of the current state first
TMP=$(mktemp -d)
python3 - "$FILE" "$TMP" <<'PY'
import sys, zipfile
zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])
PY
mysql "$DB" < "$TMP"/*.sql
rm -rf "$TMP"
echo "Restored from $FILE"
