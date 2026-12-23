#!/usr/bin/env bash
# PL12: is Spirebound up on this machine? Services, ports, the release in use. Exit 0 when the game answers.
set -uo pipefail
set -a; source /etc/spirebound/env; set +a
for s in mariadb spirebound-game spirebound-web spirebound-watch; do printf '%-18s %s\n' "$s" "$(systemctl is-active $s)"; done
up() { (exec 3<>/dev/tcp/127.0.0.1/$1) 2>/dev/null && echo up || echo down; }
echo "ports: login $SPIRE_LOGIN_PORT $(up $SPIRE_LOGIN_PORT), game $SPIRE_GAME_PORT $(up $SPIRE_GAME_PORT), web $SPIRE_WEB_PORT $(up $SPIRE_WEB_PORT)"
cur=$(readlink -f "$SPIRE_BASE/current"); echo "release: $(basename "$cur") (commit $(cat "$cur/COMMIT" 2>/dev/null | cut -c1-12)); last good: $(cat "$SPIRE_BASE/last_good" 2>/dev/null)"
[[ "$(up $SPIRE_GAME_PORT)" == up ]]
