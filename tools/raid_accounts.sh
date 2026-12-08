#!/usr/bin/env bash
# Add the raid Pilots' test accounts (server/sql/dev_accounts.sql, the block between "RAID PILOTS BEGIN" and "END") to a
# server's database without touching anything else in it: safe on Jay's own server, where running the whole file would
# reset the jay characters' positions. Run inside WSL as root:   bash tools/raid_accounts.sh [database]   (default: spirebound)
# The accounts are LOCAL test accounts with the project's public test password (the same as autopilot..autopilot3); their
# e-mails have no real domain, so the sign-up page can never make them, and Floors.TEST_EMAILS keeps them from opening
# a floor or claiming a first clear. Ten Pilots then fit online at once (two per account, the server's limit).
set -euo pipefail
DB="${1:-spirebound}"
HERE="${SPIRE_REPO:-$(cd "$(dirname "$0")/.." && pwd)}"   # SPIRE_REPO: the repo when this runs from a copy
SQL=$(tr -d '\r' < "$HERE/server/sql/dev_accounts.sql" | sed -n '/^-- RAID PILOTS BEGIN/,/^-- RAID PILOTS END/p')
[ -n "$SQL" ] || { echo "raid_accounts: the RAID PILOTS block is missing from dev_accounts.sql"; exit 1; }
echo "$SQL" | mysql -h127.0.0.1 -uspire -pspiretest "$DB"
mysql -h127.0.0.1 -uspire -pspiretest "$DB" -N -e "SELECT a.name, p.name FROM players p JOIN accounts a ON a.id = p.account_id WHERE a.email REGEXP '^autopilot[0-9]*@localhost$' ORDER BY a.name, p.name" 2>/dev/null
