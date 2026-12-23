#!/usr/bin/env bash
# PL12: installs (or refreshes) the three services and starts them. Run as root; used by install.sh.
#   spirebound-game   the server, as the spire user; saves on stop (SIGINT); started again after a crash, at most 3 times an hour
#   spirebound-web    the login service and website (tools/login_server.py) on SPIRE_WEB_PORT
#   spirebound-watch  the night watch (tools/arbiter/nightwatch.py): a backup before it restarts a crashed server, its notes
set -euo pipefail
set -a; source /etc/spirebound/env; set +a
BASE="$SPIRE_BASE"
cat > /etc/systemd/system/spirebound-game.service <<UNIT
[Unit]
Description=Spirebound game server
After=network-online.target mariadb.service
Requires=mariadb.service
StartLimitIntervalSec=3600
StartLimitBurst=3

[Service]
User=spire
EnvironmentFile=/etc/spirebound/env
WorkingDirectory=$BASE/current/.build/server
ExecStart=$BASE/current/.build/server/canary
Restart=on-failure
RestartSec=5
KillSignal=SIGINT
TimeoutStopSec=90
LimitNOFILE=65535
StandardOutput=append:$BASE/logs/server.log
StandardError=append:$BASE/logs/server.log

[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/spirebound-web.service <<UNIT
[Unit]
Description=Spirebound login service and website
After=network-online.target mariadb.service

[Service]
User=spire
EnvironmentFile=/etc/spirebound/env
Environment=SPIRE_LOGIN_BIND=0.0.0.0
WorkingDirectory=$BASE/current
ExecStart=/usr/bin/env SPIRE_GAME_HOST=\${SPIRE_PUBLIC_IP} /usr/bin/python3 tools/login_server.py \${SPIRE_WEB_PORT}
Restart=always
RestartSec=5
StandardOutput=append:$BASE/logs/web.log
StandardError=append:$BASE/logs/web.log

[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/spirebound-watch.service <<UNIT
[Unit]
Description=Spirebound night watch (backup before a restart, notes)
After=spirebound-game.service

[Service]
EnvironmentFile=/etc/spirebound/env
Environment=SPIRE_WIN_REPO=$BASE/current
Environment=SPIRE_LIVE_DIR=$BASE
WorkingDirectory=$BASE/current
ExecStart=/usr/bin/python3 $BASE/current/tools/arbiter/nightwatch.py --start-cmd "systemctl start spirebound-game" --log $BASE/logs/server.log --out $BASE/logs/arbiter
Restart=always
RestartSec=10
StandardOutput=append:$BASE/logs/watch.log
StandardError=append:$BASE/logs/watch.log

[Install]
WantedBy=multi-user.target
UNIT
mkdir -p "$BASE/logs/arbiter"; chown -R spire:spire "$BASE/logs"
systemctl daemon-reload
systemctl enable -q mariadb spirebound-game spirebound-web spirebound-watch
systemctl restart spirebound-game spirebound-web spirebound-watch
echo "services started: spirebound-game, spirebound-web, spirebound-watch"
