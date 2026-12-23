#!/usr/bin/env bash
# PL12: the firewall (ufw): everything coming in is closed except SSH and the game's three ports; going out stays open.
# The database is not opened here: it listens on 127.0.0.1 only (install.sh). Run as root; used by install.sh.
set -euo pipefail
set -a; source /etc/spirebound/env; set +a
ufw --force reset >/dev/null
ufw default deny incoming >/dev/null
ufw default allow outgoing >/dev/null
ufw allow 22/tcp >/dev/null                      # SSH by number: a machine without the OpenSSH profile still keeps its way in
for p in "$SPIRE_LOGIN_PORT" "$SPIRE_GAME_PORT" "$SPIRE_WEB_PORT"; do ufw allow "$p"/tcp >/dev/null; done
ufw --force enable >/dev/null
ufw status | sed -n '1,12p'
