#!/usr/bin/env bash
# Sourced by tools/stop_server_wsl.sh and tools/run_server_wsl.sh: finds the processes of ONE server copy by the folder
# they run from, never by process name (2026-12-22: "pkill -x canary" in the live stop also stopped the night server and
# every session's test copy, all of which are called canary or run login_server.py).
#   sb_pids <dir> <pattern>   pids whose working folder is <dir> or inside it and whose command line matches <pattern>
#   sb_game <dir>             pids of the game server built in <dir> (its program is <dir>/.build/server/canary)
#   sb_port <port>            the pid listening on a TCP port (empty if none)
sb_pids() {
  local dir="$1" pat="$2" p cwd
  for p in $(pgrep -f -- "$pat"); do
    [[ "$p" == "$$" || "$p" == "$BASHPID" ]] && continue
    cwd=$(readlink "/proc/$p/cwd" 2>/dev/null) || continue
    if [[ "$cwd" == "$dir" || "$cwd" == "$dir/"* ]]; then echo "$p"; fi
  done
}
sb_game() {
  local dir="$1" p
  for p in $(pgrep -f -- "canary"); do
    [[ "$(readlink "/proc/$p/exe" 2>/dev/null)" == "$dir/.build/server/canary" ]] && echo "$p"
  done
}
sb_port() {
  ss -ltnpH "sport = :$1" 2>/dev/null | grep -o 'pid=[0-9]*' | head -1 | cut -d= -f2
}
# stop the given pids: a signal, then up to <wait> seconds, then kill -9 what is left
sb_stop() {
  local sig="$1" wait="$2"; shift 2
  [[ $# -eq 0 ]] && return 0
  kill "-$sig" "$@" 2>/dev/null || true
  for _ in $(seq 1 "$wait"); do
    local alive=0 p
    for p in "$@"; do kill -0 "$p" 2>/dev/null && alive=1; done
    [[ $alive == 0 ]] && return 0
    sleep 1
  done
  kill -9 "$@" 2>/dev/null || true
}
