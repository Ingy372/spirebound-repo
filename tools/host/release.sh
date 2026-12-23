#!/usr/bin/env bash
# PL12: makes one release of the game: the chosen commit in $SPIRE_BASE/releases/<time>-<commit>, built and set up
# for this machine's ports and database. Used by install.sh and update.sh; prints the release's folder on its last line.
#   bash tools/host/release.sh <git repository URL or folder> <ref>      (as root, after install.sh step 2)
set -euo pipefail
FROM="$1"; REF="$2"
set -a; source /etc/spirebound/env; set +a
BASE="$SPIRE_BASE"; MIRROR="$BASE/cache/repo.git"
log() { echo "$*" >&2; }
git config --global --add safe.directory '*' 2>/dev/null || true
[[ -d "$FROM" ]] && FROM="file://$(cd "$FROM" && pwd)"               # a folder: shallow fetches need file://
[[ -d "$MIRROR" ]] || git init -q --bare "$MIRROR"
# only the one commit is fetched (the history is 1.6 GB); older releases stay in their own folders for rollbacks
if ! git -C "$MIRROR" fetch -q --depth 1 "$FROM" "$REF" >&2; then
  [[ "$REF" =~ ^[0-9a-f]{4,39}$ ]] && log "a commit is fetched by its full 40-character id (git log --format=%H), not a short one like $REF"
  log "could not fetch $REF from $FROM"; exit 1
fi
SHA=$(git -C "$MIRROR" rev-parse --verify "FETCH_HEAD^{commit}")
REL="$BASE/releases/$(date +%Y%m%d-%H%M%S)-${SHA:0:8}"
mkdir -p "$REL"
git -C "$MIRROR" archive "$SHA" | tar -x -C "$REL"
echo "$SHA" > "$REL/COMMIT"
log "building $SHA in $REL"
mkdir -p "$REL/.cache"
cp -n "$BASE"/cache/canary-* "$REL/.cache/" 2>/dev/null || true
(cd "$REL" && { python3 tools/build_server.py --offline || python3 tools/build_server.py; } >&2)
cp -n "$REL"/.cache/canary-* "$BASE/cache/" 2>/dev/null || true      # the next release needs no download
CFG="$REL/.build/server/config.lua"
sed -i -E \
  -e "s/^ip = .*/ip = \"$SPIRE_PUBLIC_IP\"/" \
  -e "s/^loginProtocolPort = .*/loginProtocolPort = $SPIRE_LOGIN_PORT/" \
  -e "s/^gameProtocolPort = .*/gameProtocolPort = $SPIRE_GAME_PORT/" \
  -e "s/^statusProtocolPort = .*/statusProtocolPort = $SPIRE_LOGIN_PORT/" \
  -e "s/^mysqlPort = .*/mysqlPort = $MYSQL_TCP_PORT/" "$CFG"
for k in ip loginProtocolPort gameProtocolPort mysqlPort; do grep -q "^$k = " "$CFG" || { log "config.lua has no $k line"; exit 1; }; done
rm -rf "$REL/backups"; ln -s "$BASE/backups" "$REL/backups"         # one backups folder for every release
mkdir -p "$REL/.local"
chown -R spire:spire "$REL"
echo "$REL"
