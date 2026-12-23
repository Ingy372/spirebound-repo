#!/usr/bin/env bash
# PL12: takes a fresh Ubuntu machine (a rented host, or a fresh WSL distribution for the test) to a running Spirebound.
# Run as root:
#   bash tools/host/install.sh --from <git repository: a URL or a folder> [--ref main]
#        [--base /opt/spirebound] [--login-port 7171] [--game-port 7172] [--web-port 8080] [--db-port 3306]
#        [--public-ip <address players use>] [--cache <folder with Canary's downloads>] [--no-firewall]
# What it does (each step can be run again safely):
#   1. installs the packages (MariaDB, Python, git, unzip, rsync, curl, ufw);
#   2. makes the "spire" user and the database (a password made here, kept in /etc/spirebound/env, readable by root and spire);
#   3. puts the chosen commit in $BASE/releases/<time>-<commit> and builds the server there (tools/build_server.py);
#   4. points $BASE/current at it;
#   5. installs three services: spirebound-game (the server; systemd starts it again after a crash, at most three
#      times an hour), spirebound-web (the login service and website) and spirebound-watch (the night watch: backup
#      before a restart, notes, Discord when set up);
#   6. opens the firewall for SSH and the three ports (unless --no-firewall).
# Updates and the way back: tools/host/update.sh and tools/host/rollback.sh. Plain steps: tools/host/README.md.
set -euo pipefail
FROM=""; REF="main"; BASE=/opt/spirebound; LOGIN=7171; GAME=7172; WEB=8080; DBPORT=3306; PUBLIC=""; CACHE=""; FIREWALL=1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --from) FROM="$2"; shift 2 ;; --ref) REF="$2"; shift 2 ;; --base) BASE="$2"; shift 2 ;;
    --login-port) LOGIN="$2"; shift 2 ;; --game-port) GAME="$2"; shift 2 ;; --web-port) WEB="$2"; shift 2 ;;
    --db-port) DBPORT="$2"; shift 2 ;; --public-ip) PUBLIC="$2"; shift 2 ;; --cache) CACHE="$2"; shift 2 ;;
    --no-firewall) FIREWALL=0; shift ;;
    *) echo "unknown option: $1"; exit 2 ;;
  esac
done
[[ $EUID -eq 0 ]] || { echo "Run as root."; exit 1; }
[[ -n "$FROM" ]] || { echo "Say where the game comes from: --from <git repository URL or folder>"; exit 2; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
say() { echo "== $*"; }
# the database's root may only come in through the local socket: never let the game's MYSQL_HOST/port send it over TCP
rootsql() { env -u MYSQL_HOST -u MYSQL_TCP_PORT -u MYSQL_PWD mysql -uroot "$@"; }

say "1. packages"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq mariadb-server mariadb-client python3 git unzip rsync curl ca-certificates ufw procps iproute2 >/dev/null

say "2. the spire user, settings and the database"
id spire >/dev/null 2>&1 || useradd --system --create-home --home-dir "$BASE/home" --shell /usr/sbin/nologin spire
mkdir -p /etc/spirebound "$BASE"/{releases,backups,logs,cache}
ENVF=/etc/spirebound/env
# a second run keeps the database password and takes the ports and address given this time
PW=$( [[ -f $ENVF ]] && sed -n 's/^MYSQL_PASS=//p' $ENVF || true )
[[ -n "$PW" ]] || PW=$(head -c 32 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24)
cat > $ENVF <<EOF
# Spirebound on this machine (tools/host/install.sh). Readable by root and the spire user only.
MYSQL_HOST=127.0.0.1
MYSQL_TCP_PORT=$DBPORT
MYSQL_USER=spire
MYSQL_PASS=$PW
MYSQL_DATABASE=spirebound
SPIRE_LOGIN_PORT=$LOGIN
SPIRE_GAME_PORT=$GAME
SPIRE_WEB_PORT=$WEB
SPIRE_PUBLIC_IP=${PUBLIC:-127.0.0.1}
SPIRE_BASE=$BASE
SPIRE_DEV=0
EOF
chown root:spire $ENVF; chmod 640 $ENVF
set -a; source $ENVF; set +a
cat > /etc/mysql/mariadb.conf.d/60-spirebound.cnf <<EOF
# Spirebound (tools/host/install.sh): the database listens on this machine only
[mysqld]
bind-address = 127.0.0.1
port = $MYSQL_TCP_PORT
EOF
if command -v systemctl >/dev/null && [[ -d /run/systemd/system ]]; then systemctl restart mariadb; else service mariadb restart; fi
for _ in $(seq 1 30); do env -u MYSQL_HOST -u MYSQL_TCP_PORT mysqladmin ping >/dev/null 2>&1 && break; sleep 1; done
rootsql <<EOF
CREATE DATABASE IF NOT EXISTS \`$MYSQL_DATABASE\`;
CREATE USER IF NOT EXISTS '$MYSQL_USER'@'localhost' IDENTIFIED BY '$MYSQL_PASS';
CREATE USER IF NOT EXISTS '$MYSQL_USER'@'127.0.0.1' IDENTIFIED BY '$MYSQL_PASS';
ALTER USER '$MYSQL_USER'@'localhost' IDENTIFIED BY '$MYSQL_PASS';
ALTER USER '$MYSQL_USER'@'127.0.0.1' IDENTIFIED BY '$MYSQL_PASS';
GRANT ALL ON \`$MYSQL_DATABASE\`.* TO '$MYSQL_USER'@'localhost';
GRANT ALL ON \`$MYSQL_DATABASE\`.* TO '$MYSQL_USER'@'127.0.0.1';
FLUSH PRIVILEGES;
EOF
[[ -n "$CACHE" && -d "$CACHE" ]] && cp -n "$CACHE"/canary-* "$BASE/cache/" 2>/dev/null || true

say "3. the release: $REF from $FROM"
echo "$FROM" > /etc/spirebound/source            # where update.sh fetches from
REL=$(bash "$HERE/release.sh" "$FROM" "$REF")
echo "built $REL"

say "4. current -> $(basename "$REL")"
ln -sfn "$REL" "$BASE/current"
echo "$(basename "$REL")" > "$BASE/last_good"
B="$BASE/current/.build/server"
if ! rootsql -N "$MYSQL_DATABASE" -e "SHOW TABLES LIKE 'server_config'" | grep -q server_config; then
  rootsql "$MYSQL_DATABASE" < "$B/schema.sql"; echo "database tables made"
fi

say "5. services"
bash "$HERE/services.sh"

if [[ $FIREWALL == 1 ]]; then
  say "6. firewall: SSH, $LOGIN, $GAME, $WEB"
  ufw allow OpenSSH >/dev/null; ufw allow "$LOGIN"/tcp >/dev/null; ufw allow "$GAME"/tcp >/dev/null; ufw allow "$WEB"/tcp >/dev/null
  ufw --force enable >/dev/null && ufw status | head -8
else
  say "6. firewall left alone (--no-firewall)"
fi
say "done: bash $HERE/status.sh shows whether it is up"
