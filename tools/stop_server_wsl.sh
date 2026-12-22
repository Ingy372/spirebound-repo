#!/usr/bin/env bash
# Saves and stops the live Spirebound server in WSL (windows\Restart-Server.ps1, Stop-Spirebound.bat, Season-Reset).
# ONLY the copy in /root/sb: its game server (found by its program's folder and checked against its game port), its
# website, the Arbiter and the night watch, all found by the folder they run from. The night server and every test copy
# keep running (they used to stop too: "pkill -x canary" matched them all). Waits up to 30 s for the save.
#   bash tools/stop_server_wsl.sh [dir] [game port]     (defaults /root/sb 7172; another dir only for the scratch test)
SB="${1:-${SPIRE_LIVE_DIR:-/root/sb}}"
GAME_PORT="${2:-${SPIRE_LIVE_GAME_PORT:-7172}}"
# sb_procs.sh beside this file (none when it is piped in as "tr -d '\r' < stop_server_wsl.sh | bash"), else the live
# copy's, else the Windows folder's; Windows line endings are stripped as it is read
for f in "$(dirname "${BASH_SOURCE[0]:-/nonexistent/x}")/sb_procs.sh" "$SB/tools/sb_procs.sh" /mnt/c/Users/Muth3/Desktop/spirebound-repo/tools/sb_procs.sh; do
  [[ -f "$f" ]] && { source <(tr -d '\r' < "$f"); break; }
done
type sb_stop >/dev/null 2>&1 || { echo "FAIL: tools/sb_procs.sh not found: nothing stopped"; exit 1; }
# first the night watch: a stop on purpose is not a crash (roadmap AI2k)
sb_stop TERM 5 $(sb_pids "$SB" tools/arbiter/nightwatch.py)
GAME=$(sb_game "$SB")
ON_PORT=$(sb_port "$GAME_PORT")
if [[ -n "$ON_PORT" && " $GAME " != *" $ON_PORT "* ]]; then
  echo "note: port $GAME_PORT is held by pid $ON_PORT, which is not the server in $SB: left alone"
fi
echo "stopping the server in $SB: game ${GAME:-none}"
sb_stop INT 30 $GAME
sb_stop TERM 5 $(sb_pids "$SB" run_server_wsl.sh)
sb_stop TERM 5 $(sb_pids "$SB" login_server.py) $(sb_pids "$SB" tools/arbiter/arbiter.py)
exit 0
