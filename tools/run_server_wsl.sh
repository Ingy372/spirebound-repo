#!/usr/bin/env bash
# Runs the Spirebound game server and the local login service inside WSL (Ubuntu) for Jay's PC.
# Used by windows\Start-Spirebound.bat. Copies the repo from Windows into /root/sb, builds the server,
# makes sure the database and the test accounts exist, then runs in the foreground
# (closing the window or Stop-Spirebound stops everything).
set -euo pipefail
WIN_REPO="${1:-/mnt/c/Users/Muth3/Desktop/spirebound-repo}"
# The beta dress rehearsal (tools/beta_rehearse.py) runs this same script on a scratch copy: SPIRE_SB (its folder, a
# /root/sbrehearse* one only), SPIRE_GIT_REPO (the repository the beta commit is read from), SPIRE_PORTS ("login game")
# and SPIRE_WEB_PORT. Unset, as at every real start, it is the live copy /root/sb on 7171/7172 and 8080.
SB="${SPIRE_SB:-/root/sb}"
[[ "$SB" == /root/sb || "$SB" == /root/sbrehearse* ]] || { echo "REFUSED: SPIRE_SB must be /root/sb or a /root/sbrehearse copy"; exit 1; }
GIT_REPO="${SPIRE_GIT_REPO:-$WIN_REPO}"
WEB_PORT="${SPIRE_WEB_PORT:-8080}"
export SPIRE_LIVE_DIR="$SB"   # the night watch below watches this copy only
mkdir -p "$SB"
# The friends' beta (BT1): `python tools/beta_check.py --start-mode beta --commit <sha>` writes "beta <sha>" into
# .local/beta/start-mode. Every start from then on (Restart-Server, Start-Spirebound, the night watch's restart after a
# crash) copies exactly that commit, not the working folder other sessions keep editing, and runs with the test commands
# off and the beta switch on, until `--start-mode dev`. A beta start with SPIRE_DEV=1 is refused.
MODE=""; BETA_SHA=""
[[ -f "$WIN_REPO/.local/beta/start-mode" ]] && read -r MODE BETA_SHA < <(tr -d '\r' < "$WIN_REPO/.local/beta/start-mode") || true
SRC="$WIN_REPO"
if [[ "$MODE" == "beta" ]]; then
  [[ "$BETA_SHA" =~ ^[0-9a-f]{7,40}$ ]] || { echo "REFUSED: the beta start mode names no commit (python tools/beta_check.py --start-mode beta --commit <sha>)"; exit 1; }
  SRC="${SB}_beta_src"
  rm -rf "$SRC.new" && mkdir -p "$SRC.new"
  git -c safe.directory='*' -C "$GIT_REPO" archive "$BETA_SHA" | tar -x -C "$SRC.new" || { echo "REFUSED: could not copy the beta commit $BETA_SHA"; exit 1; }
  rm -rf "$SRC" && mv "$SRC.new" "$SRC"
  echo "Beta start: the server is built from commit $BETA_SHA, not from the working folder."
elif [[ -f "$WIN_REPO/.local/beta/dev-from-commit" ]]; then
  # A dev start from the last commit (2026-12-23): with many sessions editing the working folder, a restart kept
  # waiting hours for it to be clean. While .local/beta/dev-from-commit exists, a dev start copies the last commit
  # (HEAD), never half-finished edits. Test commands stay on. Delete the file to build from the working folder again.
  HEAD_SHA="$(git -c safe.directory='*' -C "$GIT_REPO" rev-parse HEAD 2>/dev/null | tr -d '\r')"
  [[ "$HEAD_SHA" =~ ^[0-9a-f]{40}$ ]] || { echo "REFUSED: could not read the last commit"; exit 1; }
  SRC="${SB}_head_src"
  rm -rf "$SRC.new" && mkdir -p "$SRC.new"
  git -c safe.directory='*' -C "$GIT_REPO" archive "$HEAD_SHA" | tar -x -C "$SRC.new" || { echo "REFUSED: could not copy the last commit $HEAD_SHA"; exit 1; }
  rm -rf "$SRC" && mv "$SRC.new" "$SRC"
  BETA_SHA="$HEAD_SHA"   # only so starts.log records what was built
  echo "Dev start from the last commit ${HEAD_SHA:0:8}, not from the working folder."
fi
rsync -a --delete --exclude .git --exclude .claude --exclude .build --exclude .cache --exclude .local --exclude backups --exclude screenshots --exclude 'server/local.env' "$SRC/" "$SB/"
# the wiki's pictures are drawn on Windows and never committed: kept from the working folder
[[ "$SRC" != "$WIN_REPO" && -d "$WIN_REPO/website/public/wiki/img" ]] && rsync -a "$WIN_REPO/website/public/wiki/img/" "$SB/website/public/wiki/img/" || true
cd "$SB"
# files written on Windows may have CRLF line endings; the Linux tools need LF
find tools -name '*.sh' -o -name '*.py' | xargs sed -i 's/\r$//'
# WSL's clock drifts while Windows sleeps; copy Windows' time (best effort)
NOW=$(/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -Command "[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()" 2>/dev/null | tr -d '\r' || true)
[[ "$NOW" =~ ^[0-9]+$ ]] && date -u -s "@$NOW" >/dev/null 2>&1 || true
service mariadb start >/dev/null 2>&1 || true
for _ in $(seq 1 20); do mysqladmin ping >/dev/null 2>&1 && break; sleep 1; done
MYSQL_HOST="${MYSQL_HOST:-127.0.0.1}" MYSQL_USER="${MYSQL_USER:-spire}" MYSQL_PASS="${MYSQL_PASS:-spiretest}" MYSQL_DATABASE="${MYSQL_DATABASE:-spirebound}"
export MYSQL_HOST MYSQL_USER MYSQL_PASS MYSQL_DATABASE
# Jay's PC is the dev server: the autopilot's /pilot commands load (review A6-2). A public server runs with SPIRE_DEV=0.
# (the beta start mode, read above)
if [[ "$MODE" == "beta" ]]; then
  if [[ "${SPIRE_DEV:-0}" == "1" ]]; then echo "REFUSED: a beta start must not have SPIRE_DEV=1 (the test commands would load)"; exit 1; fi
  export SPIRE_DEV=0 SPIRE_BETA=1
  echo "Beta start: test commands off (SPIRE_DEV=0), beta switch on (SPIRE_BETA=1)."
fi
export SPIRE_DEV="${SPIRE_DEV:-1}"
if [[ "${SPIRE_BETA:-0}" == "1" && "$SPIRE_DEV" == "1" ]]; then echo "REFUSED: the beta switch is on with SPIRE_DEV=1"; exit 1; fi
# every start writes what it built, so the beta check can tell the running server is the chosen commit
mkdir -p "$WIN_REPO/.local/beta" && echo "$(date '+%F %T') ${MODE:-dev} ${BETA_SHA:-working-folder} SPIRE_DEV=$SPIRE_DEV SPIRE_BETA=${SPIRE_BETA:-0}" >> "$WIN_REPO/.local/beta/starts.log"
mysql -uroot -hlocalhost --protocol=socket -e "CREATE DATABASE IF NOT EXISTS \`$MYSQL_DATABASE\`; CREATE USER IF NOT EXISTS '$MYSQL_USER'@'localhost' IDENTIFIED BY '$MYSQL_PASS'; CREATE USER IF NOT EXISTS '$MYSQL_USER'@'127.0.0.1' IDENTIFIED BY '$MYSQL_PASS'; GRANT ALL ON \`$MYSQL_DATABASE\`.* TO '$MYSQL_USER'@'localhost'; GRANT ALL ON \`$MYSQL_DATABASE\`.* TO '$MYSQL_USER'@'127.0.0.1'; FLUSH PRIVILEGES;"
python3 tools/build_server.py --offline || python3 tools/build_server.py
B="$SB/.build/server"
if [[ -n "${SPIRE_PORTS:-}" ]]; then   # (the rehearsal's own ports; never set at a real start)
  read -r LP GP <<< "$SPIRE_PORTS"
  sed -i -E "s/^loginProtocolPort = [0-9]+/loginProtocolPort = $LP/; s/^statusProtocolPort = [0-9]+/statusProtocolPort = $LP/; s/^gameProtocolPort = [0-9]+/gameProtocolPort = $GP/" "$B/config.lua"
  export SPIRE_GAME_PORT="$GP"
fi
MY=(mysql -h"$MYSQL_HOST" -u"$MYSQL_USER" -p"$MYSQL_PASS" "$MYSQL_DATABASE")
if ! "${MY[@]}" -N -e "SHOW TABLES LIKE 'server_config'" | grep -q server_config; then "${MY[@]}" < "$B/schema.sql"; fi
# The test accounts are NOT re-created here any more (roadmap R4): run windows\Make-Test-Accounts.bat when needed.
# First start on a fresh database only: make them once so the PC has a way in.
if [[ "$("${MY[@]}" -N -e "SELECT COUNT(*) FROM accounts")" == "0" ]]; then bash tools/dev_accounts_wsl.sh "$SB"; fi
# The player wiki (roadmap W1b(c)): rebuilt from this copy's game files at every start, so it always matches the game.
# Item and creature pictures come from the client files on Windows (drawn by `python tools/gen_wiki.py` there, kept in
# the git-ignored website/public/wiki/img/ and copied here by the rsync above). A failed build keeps the last wiki.
SPIRE_WIN_REPO="$WIN_REPO" python3 tools/gen_wiki.py >/dev/null 2>&1 && echo "Wiki rebuilt from the game's files." \
  || echo "Wiki rebuild failed: the last built wiki is served (run python tools/gen_wiki.py --check to see why)."
# (only this copy's own website and Arbiter: never another copy's, found by the folder they run from; tools/sb_procs.sh)
source "$SB/tools/sb_procs.sh"
sb_stop TERM 5 $(sb_pids "$SB" login_server.py)
# "Ask the Arbiter" on the wiki (tools/ask_arbiter.py) and the Arbiter's helper read these from the repository itself,
# not from this copy: the AI key (this copy leaves server/local.env out), Jay's wording (server/ask_arbiter_voice.txt,
# so an edit takes effect at the next question without a restart) and one day's AI spending shared by both (one cap).
export SPIRE_AI_ENV_FILE="$WIN_REPO/server/local.env"
export SPIRE_ASK_VOICE="$WIN_REPO/server/ask_arbiter_voice.txt"
export SPIRE_VESPER_VOICE="$WIN_REPO/server/vesper_voice.txt"
export SPIRE_AI_SPEND_FILE="$WIN_REPO/.local/ai_spend.json"
python3 tools/login_server.py "$WEB_PORT" &
LOGIN_PID=$!
# The Arbiter's helper (the AI game master's thinking part, tools/arbiter/arbiter.py). It reads the AI key from
# SPIRE_AI_KEY or Jay's git-ignored server/local.env; without one it only writes daily reports into .local/arbiter.
sb_stop TERM 5 $(sb_pids "$SB" tools/arbiter/arbiter.py)
python3 -c "import anthropic" 2>/dev/null || python3 -m pip install -q --break-system-packages --ignore-installed anthropic >/dev/null 2>&1 || true
python3 tools/arbiter/arbiter.py --env-file "$WIN_REPO/server/local.env" --out-dir "$WIN_REPO/.local/arbiter" >/dev/null 2>&1 &
ARBITER_PID=$!
# The Arbiter's night watch (tools/arbiter/nightwatch.py, roadmap AI2k): restarts a crashed server (backup first), stops
# after three crashes in an hour, and leaves notes at the top of the Arbiter's report. Started only if not running: a
# restart it makes itself runs this script again, and it must survive that. tools/stop_server_wsl.sh stops it first.
if [[ -z "$(sb_pids "$SB" tools/arbiter/nightwatch.py)" ]]; then
  SPIRE_WIN_REPO="$WIN_REPO" setsid python3 "$WIN_REPO/tools/arbiter/nightwatch.py" >/dev/null 2>&1 < /dev/null &
fi
trap 'kill $LOGIN_PID $ARBITER_PID 2>/dev/null || true' EXIT
cd "$B"
echo "Starting the Spirebound server (wait for 'Spirebound server online!')..."
mkdir -p "$WIN_REPO/.local"
./canary 2>&1 | tee "$WIN_REPO/.local/server.log"
