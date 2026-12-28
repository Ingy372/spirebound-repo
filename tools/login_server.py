#!/usr/bin/env python3
"""Tiny local login service for Spirebound (development only).

OTClient 4.2 logs in to clients >= 12.81 over HTTP (not the old port-7171 protocol): it POSTs
{"email","password"} and expects the account's character list back as JSON. Canary does not ship
that web part (the real game uses MyAAC/PHP), so on a dev PC this script plays that role.

It checks the account in the same database the game server uses (password = SHA1, like Canary),
and answers with the characters of that account. The session key it hands out is a fresh random token
(roadmap R4): only its SHA-256 goes into the database (account_sessions), and the game server
(authType = "session") lets the client in with it for 24 hours. The password is never sent back.

It also serves a small sign-up page at /signup so friends can make their own account, the rules at /rules, a page to
make another character at /newchar, account security at /security (two-step login, new password), the wiki's
"Ask the Arbiter" box at /api/ask (tools/ask_arbiter.py), Vesper's talk (tools/broker_talk.py, a thread that answers the
game's spirebound_broker_talk table), and the website itself at / (tools/gen_site.py's pages, rebuilt every 5 minutes
from the game's records by tools/site_snapshot.py into .local/site). Every new account and character name goes
through tools/name_rules.py, and players must agree to the rules.

Usage:  python3 tools/login_server.py [port]        (default 8080)
Settings come from the MYSQL_* environment variables (same as the server build).
"""
import hashlib, hmac, html, json, os, re, secrets, subprocess, sys, threading, time
from urllib.parse import parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_site  # noqa: E402  the website's frame, shared by the sign-up pages
import site_snapshot  # noqa: E402  the website's live pages (Hall of Fame, characters, online...)
import account_security as sec  # noqa: E402  password storage, password rules, two-step codes
import name_rules  # noqa: E402  the name checker (rude words, names from other games, staff titles, our NPCs)
import player_rules  # noqa: E402  the rulebook new players agree to
import ask_arbiter  # noqa: E402  "Ask the Arbiter", the wiki's AI helper (POST /api/ask)
import broker_talk  # noqa: E402  Vesper's talk through the same AI helper (roadmap AI3)
import account_mail  # noqa: E402  PL10: the e-mail check and the lost-password link (a pretend sender until Jay picks one)

PORT = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 8080
DB = dict(host=os.environ.get("MYSQL_HOST", "127.0.0.1"), user=os.environ.get("MYSQL_USER", "spire"),
          pw=os.environ.get("MYSQL_PASS", "spiretest"), db=os.environ.get("MYSQL_DATABASE", "spirebound"))
# Which network address to listen on. The default serves this PC (the Windows client reaches WSL through it).
# Before anyone outside this PC connects, put this service behind HTTPS (see REVIEW.md 7.1).
# Only this PC by default (REVIEW 7.1). Set SPIRE_LOGIN_BIND only once the friend tunnel (roadmap 9.1) exists.
BIND = os.environ.get("SPIRE_LOGIN_BIND", "127.0.0.1")
SESSION_HOURS = 24
MAX_CHARACTERS = 10        # characters per account (Claude's call; extra characters are welcome, Jay 2026-11-25)
ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / ".local" / "site"           # the live website (has player names: never committed)
PUBLIC_DIR = ROOT / "website" / "public"      # the plain website, used until the first live build
SITE_REFRESH = 300                            # seconds between website rebuilds
# website pages, plus the wiki (tools/gen_wiki.py: wiki/, wiki/img/, wiki/data/): fixed folder names only, no ".."
PAGE_NAME = re.compile(r"^/((?:img/|wiki/|wiki/img/|wiki/data/)?[a-z0-9_-]{1,60}\.(html|css|gif|png|webp|js|json))\Z")
TYPES = {"html": "text/html; charset=utf-8", "css": "text/css", "gif": "image/gif", "png": "image/png", "webp": "image/webp",
         "js": "text/javascript; charset=utf-8", "json": "application/json; charset=utf-8"}
MAX_BODY = 4096            # bytes: a login request is tiny; anything bigger is refused
MAX_FAILS = 8              # wrong passwords allowed per address ...
FAIL_WINDOW = 5 * 60       # ... within this many seconds, then that address must wait
# Account names / e-mails may only contain these characters (nothing that means something to the database)
NAME_OK = re.compile(r"^[A-Za-z0-9@._+\- ]{1,100}\Z")
GAME_HOST = os.environ.get("SPIRE_GAME_HOST", "127.0.0.1")
GAME_PORT = int(os.environ.get("SPIRE_GAME_PORT", "7172"))
WORLD_NAME = os.environ.get("SPIRE_SERVER_NAME", "Spirebound")  # must equal serverName in config.lua
VOCATIONS = {0: "None", 1: "Arcanist", 2: "Mystic", 3: "Ranger", 4: "Vanguard",
             5: "High Arcanist", 6: "Elder Mystic", 7: "Far Warden", 8: "Blade Warden"}


def sql(query):
    # The password goes in the environment, not on the command line (where other programs could read it)
    out = subprocess.run(["mysql", f"-h{DB['host']}", f"-u{DB['user']}", DB["db"], "-N", "-B", "-e", query],
                         capture_output=True, text=True, timeout=10, env={**os.environ, "MYSQL_PWD": DB["pw"]})
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip())
    return [line.split("\t") for line in out.stdout.splitlines() if line]


def valid_name(s):
    """Only plain account names / e-mails are ever put into a database query."""
    return isinstance(s, str) and NAME_OK.match(s) is not None


def hexlit(s):
    """The text as a database hex literal (0x...): no quote or backslash can ever break out of it."""
    return "0x" + s.encode("utf-8").hex()


_fails = {}
_fails_lock = threading.Lock()


def too_many_fails(addr, now=None):
    now = now or time.time()
    with _fails_lock:
        recent = [t for t in _fails.get(addr, []) if now - t < FAIL_WINDOW]
        _fails[addr] = recent
        return len(recent) >= MAX_FAILS


def note_fail(addr, now=None):
    now = now or time.time()
    with _fails_lock:
        _fails.setdefault(addr, []).append(now)
        prune_counters(_fails, FAIL_WINDOW, now)


PRUNE_AT = 5000            # addresses remembered before old ones are forgotten (CR5: the lists grew for ever)


def prune_counters(table, window, now):
    """Forget addresses whose last entry is older than the window, once the table is large."""
    if len(table) > PRUNE_AT:
        for a in [a for a, ts in table.items() if not ts or now - ts[-1] >= window]:
            table.pop(a, None)


# CR5 (open item O5): behind an HTTPS proxy on the rented host every request comes from the proxy's own address, so
# one person's wrong passwords would lock everybody out. With SPIRE_TRUST_PROXY=1 (set only when the service sits
# behind our own proxy) the player's address is read from the proxy's X-Forwarded-For line, and only from a proxy on
# this machine; anyone else sending that line is ignored.
TRUST_PROXY = os.environ.get("SPIRE_TRUST_PROXY") == "1"


def client_addr(peer, forwarded, trust=None):
    trust = TRUST_PROXY if trust is None else trust
    if trust and peer in ("127.0.0.1", "::1") and forwarded:
        last = forwarded.split(",")[-1].strip()
        if re.fullmatch(r"[0-9a-fA-F:.]{2,45}", last):
            return last
    return peer


def new_session(acc, now=None):
    """A random session token for the account; only its SHA-256 is stored. Old, expired tokens are cleared."""
    now = int(now or time.time())
    token = secrets.token_urlsafe(32)
    sql(f"DELETE FROM account_sessions WHERE account_id={int(acc)} AND expires < {now}")
    sql(f"INSERT INTO account_sessions (id, account_id, expires) VALUES "
        f"({hexlit(hashlib.sha256(token.encode()).hexdigest())}, {int(acc)}, {now + SESSION_HOURS * 3600})")
    return token


def game_host_for(host_header):
    """The game address to hand a client: the one it reached us on, if that is a Tailscale address (100.64.0.0/10, the
    friend-access network; roadmap 9.1), else this PC. Anything else falls back to GAME_HOST."""
    host = (host_header or "").rsplit(":", 1)[0].strip("[]")
    parts = host.split(".")
    if len(parts) == 4 and all(p.isdigit() and int(p) < 256 for p in parts) and parts[0] == "100" and 64 <= int(parts[1]) <= 127:
        return host
    return GAME_HOST


def check_account(account, password):
    """The account id if the password is right, else None. An old SHA1 password is upgraded to the strong format."""
    if not valid_name(account) or not password or len(password) > 200:
        return None
    rows = sql(f"SELECT id, password FROM accounts WHERE (email={hexlit(account)} OR name={hexlit(account)}) LIMIT 1")
    if not rows:
        sec.hash_password(password)                  # same time either way: no hint whether the account exists
        return None
    ok, upgrade = sec.check_password(rows[0][1], password)
    if not ok:
        return None
    if upgrade:
        sql(f"UPDATE accounts SET password={hexlit(sec.hash_password(password))} WHERE id={int(rows[0][0])}")
    return int(rows[0][0])


TWO_FACTOR_TABLE = ("CREATE TABLE IF NOT EXISTS spirebound_twofactor (account_id INT UNSIGNED NOT NULL PRIMARY KEY, "
                    "secret VARCHAR(64) NOT NULL, last_step BIGINT NOT NULL DEFAULT 0, backup TEXT NOT NULL, created BIGINT NOT NULL)")
_table_ready = []


def two_factor(acc):
    """(secret, last used step, [hashed backup codes]) if the account has two-step login on, else None."""
    if not _table_ready:
        sql(TWO_FACTOR_TABLE)
        _table_ready.append(True)
    rows = sql(f"SELECT secret, last_step, backup FROM spirebound_twofactor WHERE account_id={int(acc)}")
    if not rows:
        return None
    return rows[0][0], int(rows[0][1]), [b for b in rows[0][2].split(",") if b]


def check_second_step(acc, code, now=None):
    """True if the account has no two-step login, or the code (or an unused backup code) is right. Uses it up."""
    tf = two_factor(acc)
    if tf is None:
        return True
    secret, last, backups = tf
    step = sec.check_code(secret, code, now=now, last_step=last)
    if step >= 0:
        sql(f"UPDATE spirebound_twofactor SET last_step={step} WHERE account_id={int(acc)}")
        return True
    h = sec.hash_backup(code or "")
    if code and h in backups:
        backups.remove(h)
        sql(f"UPDATE spirebound_twofactor SET backup={hexlit(','.join(backups))} WHERE account_id={int(acc)}")
        return True
    return False


def login(email, password, game_host=None, token=""):
    game_host = game_host or GAME_HOST
    acc = check_account(email, password)
    if acc is None:
        return None
    if two_factor(acc) is not None:
        if not token:
            return {"errorCode": 6, "errorMessage": "Enter the 6-digit code from your authenticator app."}
        if not check_second_step(acc, token):
            return {"errorCode": 6, "errorMessage": "That code is not right. Codes change every 30 seconds.", "wrongCode": True}
    chars = sql("SELECT name, level, vocation, looktype, lookhead, lookbody, looklegs, lookfeet, lookaddons, sex "
                f"FROM players WHERE account_id={int(acc)} AND deletion=0 ORDER BY name")
    return {
        "session": {"sessionkey": new_session(acc), "lastlogintime": 0, "ispremium": True,
                    "premiumuntil": int(time.time()) + 3650 * 86400, "status": "active",
                    "returnernotification": False, "showrewardnews": False, "isreturner": False,
                    "fpstracking": False, "optiontracking": False, "emailcoderequest": False},
        "playdata": {
            "worlds": [{"id": 0, "name": WORLD_NAME, "externaladdress": game_host, "externalport": GAME_PORT,
                        "externaladdressprotected": game_host, "externalportprotected": GAME_PORT,
                        "externaladdressunprotected": game_host, "externalportunprotected": GAME_PORT,
                        "previewstate": 0, "location": "BRA", "anticheatprotection": False, "pvptype": "pvp",
                        "istournamentworld": False, "restrictedstore": False, "currenttournamentphase": 2}],
            "characters": [{"worldid": 0, "name": c[0], "ismale": c[9] == "1", "tutorial": False, "level": int(c[1]),
                            "vocation": VOCATIONS.get(int(c[2]), "None"), "outfitid": int(c[3]), "headcolor": int(c[4]),
                            "torsocolor": int(c[5]), "legscolor": int(c[6]), "detailcolor": int(c[7]),
                            "addonsflags": int(c[8]), "ishidden": False, "ismaincharacter": False,
                            "dailyrewardstate": 0} for c in chars]}}


NAME_RULE = re.compile(r"^[A-Za-z0-9]{3,20}\Z")
EMAIL_RULE = re.compile(r"^[A-Za-z0-9._+\-]{1,60}@[A-Za-z0-9.\-]{1,60}\.[A-Za-z]{2,10}\Z")
_signups = {}
# CR5 exploit review: only successful sign-ups were counted, so one address could try names and e-mails without end
# and learn from "already taken" which e-mail addresses have an account here. Every attempt counts now.
SIGNUP_TRIES = 20          # sign-up attempts per address per hour, right or wrong
_signup_tries = {}


# A character name: 1-3 capitalised words of letters, 3-20 characters in all (e.g. "Mira", "Tom Reed")
CHAR_RULE = re.compile(r"^[A-Z][a-z]+( [A-Z][a-z]+){0,2}\Z")
# A fresh character, the same as the dev account's "Climber": level 1, no vocation yet (picked at the Registrar),
# in Hearthgate (town 1). Outfit 128 = male citizen, 136 = female citizen.
NEW_CHAR = ("INSERT INTO players (name, group_id, account_id, level, vocation, health, healthmax, experience, lookbody, "
            "lookfeet, lookhead, looklegs, looktype, mana, manamax, town_id, conditions, cap, sex) VALUES "
            "({name}, 1, {acc}, 1, 0, 150, 150, 0, 68, 76, 78, 58, {look}, 55, 55, 1, '', 400, {sex})")


def signup(name, email, password, password2, addr, now=None, character="", sex="1", agree=False):
    """Make a new account with its first character (a new account had no way to make one: the client has no
    create-character button). Returns (ok, message)."""
    now = now or time.time()
    tries = [t for t in _signup_tries.get(addr, []) if now - t < 3600]
    if len(tries) >= SIGNUP_TRIES:
        return False, "Too many sign-up attempts from here. Please wait an hour."
    _signup_tries[addr] = tries + [now]
    prune_counters(_signup_tries, 3600, now)
    recent = [t for t in _signups.get(addr, []) if now - t < 3600]
    if len(recent) >= 3:
        return False, "You have made three accounts in the last hour. Please wait."
    if not NAME_RULE.match(name or ""):
        return False, "The account name must be 3 to 20 letters or digits."
    ok, why = name_rules.check_account(name)
    if not ok:
        return False, why
    if not EMAIL_RULE.match(email or ""):
        return False, "Please give a real e-mail address."
    problem = sec.password_problem(password or "", name, email, character)
    if problem:
        return False, problem
    if password != password2:
        return False, "The two passwords are not the same."
    character = " ".join((character or "").split())
    if not (3 <= len(character) <= 20 and CHAR_RULE.match(character)):
        return False, "The character name must be 3 to 20 letters, each word starting with a capital (e.g. Mira or Tom Reed)."
    ok, why = name_rules.check_character(character)
    if not ok:
        return False, why
    if sex not in ("0", "1"):
        return False, "Please pick male or female."
    if not agree:
        return False, "Please read the rules, the terms of service and the privacy page, and tick the box to agree to them."
    if sql(f"SELECT id FROM accounts WHERE name={hexlit(name)} OR email={hexlit(email)} LIMIT 1"):
        return False, "That account name or e-mail is already taken."
    if sql(f"SELECT id FROM players WHERE name={hexlit(character)} LIMIT 1") or name_held(character):
        return False, "That character name is already taken."
    sql("INSERT INTO accounts (name, email, password, type, creation) VALUES "
        f"({hexlit(name)}, {hexlit(email)}, {hexlit(sec.hash_password(password))}, 1, {int(now)})")
    acc = sql(f"SELECT id FROM accounts WHERE name={hexlit(name)} LIMIT 1")
    sql(NEW_CHAR.format(name=hexlit(character), acc=int(acc[0][0]) if acc else 0, look=128 if sex == "1" else 136, sex=int(sex)))
    _signups.setdefault(addr, []).append(now)
    note = ""
    if acc:
        try:
            send_check_mail(int(acc[0][0]), name, email, now)
            note = (f" We sent a mail to {email} to check the address; open its link within {VERIFY_HOURS} hours. "
                    "A checked address is how you get back in if you ever lose your password.")
            if account_mail.is_pretend():
                note += " (" + PRETEND_NOTE + ")"
        except Exception as e:  # the account stands even if the mail could not go out
            print("signup mail error:", type(e).__name__, flush=True)
    return True, f"Account {name} is ready with your character {character}. Log in with it in the game client.{note}"


_newchars = {}

# Spire Shop services (roadmap SH3; the game side is server/data-spirebound/scripts/spirebound/services.lua): extra
# character slots bought on the account (up to four), and names given up by a name change, held for their account
# for 30 days. The game makes both tables; until it has, there are no extra slots and no held names.
MAX_EXTRA_SLOTS = 4


def character_limit(acc):
    """How many characters this account may hold: MAX_CHARACTERS plus its extra slots."""
    try:
        rows = sql(f"SELECT char_slots FROM spirebound_account_extras WHERE account_id={int(acc)}")
    except RuntimeError:
        rows = []
    extra = int(rows[0][0]) if rows else 0
    return MAX_CHARACTERS + max(0, min(MAX_EXTRA_SLOTS, extra))


def name_held(name, acc=None, now=None):
    """Is this name still held for another account after its owner changed name (30 days)?"""
    now = int(now or time.time())
    try:
        rows = sql(f"SELECT account_id FROM spirebound_name_holds WHERE name={hexlit(name)} AND `until` > {now}")
    except RuntimeError:
        rows = []
    return bool(rows) and (acc is None or int(rows[0][0]) != int(acc))


def new_character(account, password, character, sex, addr, agree=False, now=None, code=""):
    """Make another character on an existing account (roadmap 7.1). Returns (ok, message)."""
    now = now or time.time()
    if too_many_fails(addr, now):
        return False, "Too many wrong passwords. Wait a few minutes and try again."
    recent = [t for t in _newchars.get(addr, []) if now - t < 3600]
    if len(recent) >= 5:
        return False, "You have made five characters in the last hour. Please wait."
    acc = check_account(account, password)
    if acc is None:
        note_fail(addr, now)
        return False, "Account name or password is not correct."
    if not check_second_step(acc, code):
        note_fail(addr, now)
        return False, "This account has two-step login: enter the code from your authenticator app (or a backup code)."
    character = " ".join((character or "").split())
    if not (3 <= len(character) <= 20 and CHAR_RULE.match(character)):
        return False, "The character name must be 3 to 20 letters, each word starting with a capital (e.g. Mira or Tom Reed)."
    ok, why = name_rules.check_character(character)
    if not ok:
        return False, why
    if sex not in ("0", "1"):
        return False, "Please pick male or female."
    if not agree:
        return False, "Please read the rules and tick the box to agree to them."
    have = sql(f"SELECT COUNT(*) FROM players WHERE account_id={acc} AND deletion=0")
    limit = character_limit(acc)
    if have and int(have[0][0]) >= limit:
        return False, f"Your account can hold {limit} characters (extra slots are in the Spire Shop)."
    if sql(f"SELECT id FROM players WHERE name={hexlit(character)} LIMIT 1") or name_held(character, acc):
        return False, "That character name is already taken."
    sql(NEW_CHAR.format(name=hexlit(character), acc=acc, look=128 if sex == "1" else 136, sex=int(sex)))
    _newchars.setdefault(addr, []).append(now)
    return True, f"{character} is ready. Log in with your account in the game client and pick {character} from the list."


NEWCHAR_FORM = """<p>Extra characters are welcome: up to 10 on one account, and they can hunt anywhere.</p>
{msg}<form class="form" method="post" action="/newchar">
<label>Account name or e-mail<input name="account" value="{account}"></label>
<label>Password<input name="password" type="password"></label>
<label>Two-step code (only if you switched two-step login on)<input name="code" autocomplete="one-time-code" inputmode="numeric"></label>
<label>New character's name (e.g. Mira or Tom Reed)<input name="character" value="{character}"></label>
<p><label class="choice"><input name="sex" type="radio" value="1" checked> Male</label>
<label class="choice"><input name="sex" type="radio" value="0"> Female</label></p>
<p><label class="choice"><input name="agree" type="checkbox" value="yes" required> I have read the
<a href="rules.html" target="_blank">rules</a> and agree to them</label></p>
<button class="btn">Make character</button></form>
<p>No account yet? <a href="/signup">Create one</a>. Lost your password? <a href="/forgot">Choose a new one</a>.</p>"""


def newchar_page(msg="", account="", character=""):
    box = f'<p class="msg">{html.escape(msg)}</p>' if msg else ""
    return gen_site.shell("Make another character", NEWCHAR_FORM.format(
        msg=box, account=html.escape(account), character=html.escape(character)))


_pending = {}                 # setup token -> (account id, account name, secret, expires): two-step login being switched on
SETUP_MINUTES = 10


def security_page(msg="", account="", extra=""):
    box = f'<p class="msg">{html.escape(msg)}</p>' if msg else ""
    a = html.escape(account)
    body = f"""{box}{extra}
<h2>Two-step login</h2>
<p>With two-step login on, logging in needs your password <b>and</b> a 6-digit code from an authenticator app on your
phone (Google Authenticator, Microsoft Authenticator, Authy or any other). Someone who learns your password still
cannot get in. The game client asks for the code after your password.</p>
<form class="form" method="post" action="/security"><input type="hidden" name="do" value="start">
<label>Account name or e-mail<input name="account" value="{a}"></label>
<label>Password<input name="password" type="password"></label>
<button class="btn">Switch two-step login on</button></form>
<h3>Switch it off</h3>
<form class="form" method="post" action="/security"><input type="hidden" name="do" value="off">
<label>Account name or e-mail<input name="account" value="{a}"></label>
<label>Password<input name="password" type="password"></label>
<label>Code from your app, or a backup code<input name="code" autocomplete="one-time-code"></label>
<button class="btn small">Switch two-step login off</button></form>
<h2>Change your password</h2>
<form class="form" method="post" action="/security"><input type="hidden" name="do" value="password">
<label>Account name or e-mail<input name="account" value="{a}"></label>
<label>Current password<input name="password" type="password"></label>
<label>Two-step code (only if it is on)<input name="code" autocomplete="one-time-code" inputmode="numeric"></label>
<label>New password (at least 8 characters; a few unrelated words make a strong one)<input name="new" type="password"></label>
<label>New password again<input name="new2" type="password"></label>
<button class="btn small">Change password</button></form>
<p>Lost your password? <a href="/forgot">Get a link to choose a new one</a>.</p>
<p>Lost your phone? Use one of your backup codes in place of the app's code, then switch two-step login off and on
again. Lost those too? Ask a gamemaster.</p>"""
    return gen_site.shell("Account security", body)


def security_post(form, addr, now=None):
    """The /security forms: switch two-step login on (two stages), off, or change the password. Returns the page."""
    now = now or time.time()
    do, account = form.get("do", ""), form.get("account", "")
    if do == "confirm":
        if too_many_fails(addr, now):              # CR5: guessing the six digits is limited like passwords are
            return security_page("Too many wrong tries. Wait a few minutes and try again.")
        token = form.get("setup", "")
        pending = _pending.get(token)
        if not pending or pending[3] < now:
            _pending.pop(token, None)
            return security_page("That setup took too long. Please start again.")
        acc, name, secret, _exp = pending
        step = sec.check_code(secret, form.get("code", ""), now=now)
        if step < 0:
            note_fail(addr, now)
            return security_page("That code is not right. Check the key you typed, and that your phone's clock is correct.", name,
                                 setup_box(token, secret, name))
        codes = sec.backup_codes()
        two_factor(acc)                                # makes sure the table exists
        sql(f"DELETE FROM spirebound_twofactor WHERE account_id={acc}")
        sql("INSERT INTO spirebound_twofactor (account_id, secret, last_step, backup, created) VALUES "
            f"({acc}, {hexlit(secret)}, {step}, {hexlit(','.join(sec.hash_backup(c) for c in codes))}, {int(now)})")
        _pending.pop(token, None)
        listed = "".join(f"<li><code>{c}</code></li>" for c in codes)
        return security_page("Two-step login is on. From now on the game asks for your app's code after your password.", name,
                             f'<div class="card"><b>Your backup codes.</b> Each works once, in place of the app\'s code, if you '
                             f'lose your phone. Write them down now: they are not shown again.<ul>{listed}</ul></div>')
    if too_many_fails(addr, now):
        return security_page("Too many wrong tries. Wait a few minutes and try again.", account)
    acc = check_account(account, form.get("password", ""))
    if acc is None:
        note_fail(addr, now)
        return security_page("Account name or password is not correct.", account)
    if do == "start":
        if two_factor(acc) is not None:
            return security_page("Two-step login is already on for this account.", account)
        for t in [t for t, p in _pending.items() if p[3] < now]:
            _pending.pop(t, None)
        token, secret = secrets.token_urlsafe(24), sec.new_secret()
        _pending[token] = (acc, account, secret, now + SETUP_MINUTES * 60)
        return security_page("", account, setup_box(token, secret, account))
    if do == "off":
        if two_factor(acc) is None:
            return security_page("Two-step login is not on for this account.", account)
        if not check_second_step(acc, form.get("code", ""), now=now):
            note_fail(addr, now)
            return security_page("That code is not right.", account)
        sql(f"DELETE FROM spirebound_twofactor WHERE account_id={acc}")
        return security_page("Two-step login is off. Logging in needs only your password now.", account)
    if do == "password":
        if not check_second_step(acc, form.get("code", ""), now=now):
            note_fail(addr, now)
            return security_page("This account has two-step login: enter the code from your app.", account)
        new = form.get("new", "")
        names = [r[0] for r in sql(f"SELECT name FROM players WHERE account_id={acc}")]
        problem = sec.password_problem(new, account, *names)
        if problem:
            return security_page(problem, account)
        if new != form.get("new2", ""):
            return security_page("The two new passwords are not the same.", account)
        sql(f"UPDATE accounts SET password={hexlit(sec.hash_password(new))} WHERE id={acc}")
        sql(f"DELETE FROM account_sessions WHERE account_id={acc}")      # log out everywhere else
        void_reset_links(acc, now)                                        # PL10: an old lost-password link stops working
        return security_page("Your password is changed. Use the new one next time you log in.", account)
    return security_page()


def setup_box(token, secret, account):
    return f"""<div class="card"><b>Step 1.</b> In your authenticator app, add an account and choose <i>enter a setup key</i>.
Name it Spirebound and type this key (spaces don't matter):<p style="font-size:1.3rem;letter-spacing:.08em"><code>{sec.pretty_secret(secret)}</code></p>
<b>Step 2.</b> Type the 6-digit code the app now shows, within {SETUP_MINUTES} minutes:
<form class="form" method="post" action="/security"><input type="hidden" name="do" value="confirm">
<input type="hidden" name="setup" value="{html.escape(token)}">
<label>Code from the app<input name="code" autocomplete="one-time-code" inputmode="numeric"></label>
<button class="btn">Switch it on</button></form></div>"""


def refresh_site():
    """Rebuild the live website from the game's records; a failure keeps the last good pages."""
    try:
        site_snapshot.build_site(sql, SITE_DIR, "/signup")
    except Exception as e:  # never take the login service down over the website
        print("website refresh failed:", e, flush=True)


def site_loop():
    while True:
        refresh_site()
        time.sleep(SITE_REFRESH)


def site_file(path, floor=1):
    """(bytes, content type) for a website page, or None. Only plain page names: no folders, nothing else on disk.
    A wiki file comes from the floor pack of the reader's floor (tools/gen_wiki.py build_packs) when there is one;
    the public wiki shows Floor 1 only."""
    path = path.split("?", 1)[0]
    if path == "/":
        path = "/index.html"
    if path in ("/wiki", "/wiki/"):            # the wiki's front page (its pages use <base href="../">, right from both)
        path = "/wiki/index.html"
    m = PAGE_NAME.match(path)
    if not m:
        return None
    folders = [SITE_DIR, PUBLIC_DIR]
    pack = pack_for(floor) if m.group(1).startswith("wiki/") else None
    if pack:
        folders = [WIKI_PACKS / str(pack)] + folders
    for folder in folders:
        f = folder / m.group(1)
        if f.is_file():
            return f.read_bytes(), TYPES[m.group(2)]
    return None


# ---------------------------------------------------------------- the wiki by floor (Jay, 2026-12-23: Floor 2's town and
# monsters stay hidden "until it's unlocked"). A reader signed in on the website sees the floors a character on their
# account has reached (lib/spirebound/... SpirePortals.reached keeps it as player.<id>.spirebound-house.reached), never
# beyond the floors the tower has opened; signed out, Floor 1. The sign-in is the website's own: a random cookie whose
# hash maps to the account in this program's memory only (the game's account_sessions tokens are never used for it).
WIKI_PACKS = ROOT / ".local" / "wiki_floors"
WEB_COOKIE = "spire_web"
WEB_HOURS = 12
_web = {}                     # sha256(cookie) -> (account id, expires)
_web_lock = threading.Lock()
WEB_MAX = 5000


def pack_for(floor):
    """The highest floor pack that exists at or below floor (None for Floor 1: the public wiki)."""
    try:
        floor = int(floor)
    except (TypeError, ValueError):
        return None
    for n in range(min(floor, 10), 1, -1):
        if (WIKI_PACKS / str(n) / "wiki" / "index.html").is_file():
            return n
    return None


def open_floors():
    """The highest floor the tower has opened: floor n+1 is open once floor n's boss has died (Floors.isOpen)."""
    top = 1
    rows = sql("SELECT key_name, HEX(value) FROM kv_store WHERE key_name LIKE 'spirebound-floors.floor-%'")
    done = set()
    for key, hexval in rows:
        m = re.fullmatch(r"spirebound-floors\.floor-(\d+)", key)
        try:
            rec = site_snapshot.decode(bytes.fromhex(hexval)) if m else None
        except (ValueError, IndexError):
            rec = None
        if isinstance(rec, dict) and rec.get("bossDeadAt") is not None:
            done.add(int(m.group(1)))
    while top in done and top < 10:
        top += 1
    return top


def account_floor(acc):
    """The highest floor any character on the account has stood on, capped by the floors open now. 1 at the least."""
    ids = [int(r[0]) for r in sql(f"SELECT id FROM players WHERE account_id={int(acc)} AND deletion=0") if r and r[0].isdigit()]
    if not ids:
        return 1
    keys = ",".join(hexlit(f"player.{i}.spirebound-house.reached") for i in ids)
    best = 1
    for _key, hexval in sql(f"SELECT key_name, HEX(value) FROM kv_store WHERE key_name IN ({keys})"):
        try:
            v = site_snapshot.decode(bytes.fromhex(hexval))
        except (ValueError, IndexError):
            continue
        if isinstance(v, (int, float)) and 1 <= v <= 10:
            best = max(best, int(v))
    return min(best, open_floors()) if best > 1 else 1


def web_signin(acc, now=None):
    """A new website cookie for the account (only its hash is kept, in memory)."""
    now = now or time.time()
    token = secrets.token_urlsafe(32)
    with _web_lock:
        for k in [k for k, (_a, exp) in _web.items() if exp < now]:
            del _web[k]
        if len(_web) >= WEB_MAX:
            for k in sorted(_web, key=lambda k: _web[k][1])[: len(_web) - WEB_MAX + 1]:
                del _web[k]
        _web[hashlib.sha256(token.encode()).hexdigest()] = (int(acc), now + WEB_HOURS * 3600)
    return token


def web_account(cookie_header, now=None):
    """The account id behind the request's website cookie, or None."""
    now = now or time.time()
    m = re.search(r"(?:^|;\s*)%s=([A-Za-z0-9_-]{20,100})(?:;|$)" % WEB_COOKIE, cookie_header or "")
    if not m:
        return None
    h = hashlib.sha256(m.group(1).encode()).hexdigest()
    with _web_lock:
        got = _web.get(h)
        if got and got[1] < now:
            del _web[h]
            got = None
    return got[0] if got else None


def web_signout(cookie_header):
    m = re.search(r"(?:^|;\s*)%s=([A-Za-z0-9_-]{20,100})(?:;|$)" % WEB_COOKIE, cookie_header or "")
    if m:
        with _web_lock:
            _web.pop(hashlib.sha256(m.group(1).encode()).hexdigest(), None)


_floor_seen = {}              # account id -> (floor, when): one look at the database a minute, not one per picture
FLOOR_CACHE = 60


def reader_floor(cookie_header, now=None):
    """(account id or None, the floor the wiki shows this reader). Any trouble reading the game's records: Floor 1."""
    now = now or time.time()
    acc = web_account(cookie_header, now)
    if acc is None:
        return None, 1
    seen = _floor_seen.get(acc)
    if seen and now - seen[1] < FLOOR_CACHE:
        return acc, seen[0]
    try:
        floor = account_floor(acc)
    except Exception as e:  # the database is down: the safe answer
        print("wiki floor lookup failed:", type(e).__name__, flush=True)
        return acc, 1
    if len(_floor_seen) > WEB_MAX:
        _floor_seen.clear()
    _floor_seen[acc] = (floor, now)
    return acc, floor


def account_line(acc, floor):
    """The line at the top of every wiki page: signed in or not, and how far the wiki shows."""
    if acc is None:
        return ('<p class="wiki-account">The wiki shows Floor 1. <a href="/signin">Sign in</a> to see the floors your '
                "characters have reached.</p>")
    shown = "Floor 1" if floor <= 1 else f"Floors 1 to {floor}"
    return (f'<p class="wiki-account">Signed in. The wiki shows {shown}, as far as your characters have climbed. '
            '<a href="/signout">Sign out</a></p>')


SIGNIN_FORM = """<p>Sign in to see the wiki pages of every floor a character on your account has reached. Floors you
have not reached stay hidden, so nothing is spoiled.</p>
{msg}<form class="form" method="post" action="/signin">
<label>Account name or e-mail<input name="account" value="{account}" autocomplete="username"></label>
<label>Password<input name="password" type="password" autocomplete="current-password"></label>
<label>Two-step code (only if it is on)<input name="code" autocomplete="one-time-code" inputmode="numeric"></label>
<button class="btn">Sign in</button></form>
<p>No account yet? <a href="/signup">Make one</a>. Lost your password? <a href="/forgot">Get a new one</a>.</p>"""


def signin_page(msg="", account=""):
    box = f'<p class="msg">{html.escape(msg)}</p>' if msg else ""
    return gen_site.shell("Sign in", SIGNIN_FORM.format(msg=box, account=html.escape(account)))


def signin(form, addr, now=None):
    """(account id or None, message) for the website sign-in form. Uses the same wrong-password limit as the game login."""
    if too_many_fails(addr, now):
        return None, "Too many wrong passwords. Wait a few minutes and try again."
    acc = check_account(form.get("account", ""), form.get("password", ""))
    if acc is None:
        note_fail(addr, now)
        return None, "Account name or password is not correct."
    if two_factor(acc) is not None and not check_second_step(acc, form.get("code", ""), now=now):
        note_fail(addr, now)
        return None, "Two-step login is on for this account: enter the 6-digit code from your app (or a backup code)."
    return acc, ""


SIGNUP_FORM = """<p>One account holds all your characters. You pick your vocation in the game, at the end of a short
guided start, not here.</p>
{msg}<form class="form" method="post" action="/signup">
<label>Account name (3-20 letters or digits; only you see it)<input name="name" value="{name}"></label>
<label>E-mail<input name="email" type="email" value="{email}"></label>
<label>Password (at least 8 characters)<input name="password" type="password"></label>
<label>Password again<input name="password2" type="password"></label>
<label>Your first character's name (e.g. Mira or Tom Reed)<input name="character" value="{character}"></label>
<p><label class="choice"><input name="sex" type="radio" value="1" checked> Male</label>
<label class="choice"><input name="sex" type="radio" value="0"> Female</label></p>
<p><label class="choice"><input name="agree" type="checkbox" value="yes" required> I have read the
<a href="/rules" target="_blank">rules</a>, the <a href="/terms" target="_blank">terms of service</a> and the
<a href="/privacy" target="_blank">privacy page</a>, and I agree to them</label></p>
<button class="btn">Create account</button></form>
<p>Already have an account? <a href="/newchar">Make another character</a>. Lost your password? <a href="/forgot">Choose a new one</a>.</p>"""


def rules_page():
    """The rules in the website's frame (the same page as rules.html)."""
    return gen_site.shell("Rules", player_rules.to_html({"pvp": "pvp.html", "modes": "modes.html", "ledger": "exile-ledger.html"}),
                          "rules.html")


def legal_page(name):
    """PL11: the terms of service or the privacy page (docs/legal/<name>.md) in the website's frame."""
    title = {"terms": "Terms of service", "privacy": "Privacy"}[name]
    return gen_site.shell(title, gen_site.legal_html(name), f"{name}.html")


def signup_page(msg="", name="", email="", character=""):
    box = f'<p class="msg">{html.escape(msg)}</p>' if msg else ""
    return gen_site.shell("Create your account", SIGNUP_FORM.format(
        msg=box, name=html.escape(name), email=html.escape(email), character=html.escape(character)))


# BT6: whether the game is up, and the beta's play hours (one line in lib/spirebound/beta.lua, SpireBeta.PLAY_HOURS),
# for the website (/status, /status.json and a line on the front page) and the friends' download page (port 8090,
# which reads /status.json from here). When Jay's PC is off none of this answers: the invite says so.
BETA_LUA = ROOT / "server" / "data-spirebound" / "lib" / "spirebound" / "beta.lua"
NO_HOURS = "whenever Jay's PC is on"


def play_hours(text=None):
    """SpireBeta.PLAY_HOURS from beta.lua (a double-quoted string), else NO_HOURS."""
    if text is None:
        try:
            text = BETA_LUA.read_text(encoding="utf-8")
        except OSError:
            text = ""
    m = re.search(r'^SpireBeta\.PLAY_HOURS\s*=\s*"([^"\n]+)"', text, re.M)
    return m.group(1) if m else NO_HOURS


def game_up(port=None):
    """True when the game server takes connections on its game port."""
    import socket
    try:
        with socket.create_connection(("127.0.0.1", port or GAME_PORT), timeout=1.5):
            return True
    except OSError:
        return False


def server_status():
    return {"up": game_up(), "hours": play_hours(), "checked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}


def status_line(st=None):
    """The one line the website shows: up or down, and the play hours."""
    st = st or server_status()
    state = ('<b style="color:#7fc77f">The server is up.</b>' if st["up"]
             else '<b style="color:#e07a6a">The server is down right now.</b>')
    return (f'<div class="server-status" style="text-align:center;padding:.4em;background:#1d1a14;border-bottom:1px solid #3a3326">'
            f'{state} Play hours: {html.escape(st["hours"])}.</div>')


def status_page():
    st = server_status()
    return gen_site.shell("Server status", status_line(st) + "<p>This page checks the game server each time you open it. "
                          "Spirebound runs on one PC: when that PC is off or asleep, nothing can be played and this "
                          "page does not open at all.</p>")


def with_status(page_bytes):
    """The website's front page with the status line at the top of its body."""
    text = page_bytes.decode("utf-8", "replace")
    m = re.search(r"<body[^>]*>", text)
    if not m:
        return page_bytes
    return (text[:m.end()] + status_line() + text[m.end():]).encode("utf-8")


# PL10: e-mail for accounts. After sign-up a mail with a link checks the address; "forgot my password" mails a link
# that works once and for an hour. Links are random tokens; only their SHA-256 is stored, as with sessions. A link is
# always built from SITE_URL, never from what the browser says the site is called (a forged Host header would otherwise
# send someone's reset link to another site). Mail goes through tools/account_mail.py: a pretend sender (files in
# .local/mail/) until Jay picks a free mail service, whose password then lives only in the git-ignored .local/mail.json.
SITE_URL = os.environ.get("SPIRE_SITE_URL", f"http://localhost:{PORT}").rstrip("/")
VERIFY_HOURS = 48
RESET_MINUTES = 60
FORGOT_TRIES = 5            # lost-password requests per address per hour
FORGOT_PER_ACCOUNT = 3      # reset mails per account per hour
PRETEND_NOTE = ("Mail is not switched on yet on this server, so the mail may not reach you. If you lose your password, "
                "ask Jay or a gamemaster in the game.")
MAIL_TABLE = ("CREATE TABLE IF NOT EXISTS spirebound_mail_links (token CHAR(64) NOT NULL PRIMARY KEY, account_id INT UNSIGNED "
              "NOT NULL, kind VARCHAR(8) NOT NULL, email VARCHAR(255) NOT NULL, created BIGINT NOT NULL, expires BIGINT NOT NULL, "
              "used BIGINT NOT NULL DEFAULT 0, KEY account_kind (account_id, kind))")
VERIFIED_TABLE = ("CREATE TABLE IF NOT EXISTS spirebound_mail_checked (account_id INT UNSIGNED NOT NULL PRIMARY KEY, "
                  "email VARCHAR(255) NOT NULL, checked BIGINT NOT NULL)")
_mail_ready = []
_forgot_tries = {}
TOKEN_RULE = re.compile(r"^[A-Za-z0-9_-]{20,100}\Z")


def mail_tables():
    if not _mail_ready:
        sql(MAIL_TABLE)
        sql(VERIFIED_TABLE)
        _mail_ready.append(True)


def new_link(acc, kind, email, minutes, now):
    """A one-use link token for the account (stored as its hash)."""
    mail_tables()
    token = secrets.token_urlsafe(32)
    sql(f"DELETE FROM spirebound_mail_links WHERE expires < {int(now) - 86400}")
    sql("INSERT INTO spirebound_mail_links (token, account_id, kind, email, created, expires) VALUES "
        f"({hexlit(hashlib.sha256(token.encode()).hexdigest())}, {int(acc)}, {hexlit(kind)}, {hexlit(email)}, {int(now)}, "
        f"{int(now + minutes * 60)})")
    return token


def find_link(token, kind, now):
    """(account id, e-mail) for a link that is unused and not expired, else None."""
    if not TOKEN_RULE.match(token or ""):
        return None
    mail_tables()
    rows = sql("SELECT account_id, email FROM spirebound_mail_links WHERE token="
               f"{hexlit(hashlib.sha256(token.encode()).hexdigest())} AND kind={hexlit(kind)} AND used=0 AND expires>={int(now)} LIMIT 1")
    return (int(rows[0][0]), rows[0][1]) if rows else None


def use_link(token, now):
    sql(f"UPDATE spirebound_mail_links SET used={int(now)} WHERE token={hexlit(hashlib.sha256(token.encode()).hexdigest())}")


def void_reset_links(acc, now):
    mail_tables()
    sql(f"UPDATE spirebound_mail_links SET used={int(now)} WHERE account_id={int(acc)} AND kind='reset' AND used=0")


def send_check_mail(acc, name, email, now):
    token = new_link(acc, "check", email, VERIFY_HOURS * 60, now)
    account_mail.send(email, "Spirebound: check your e-mail address", f"""Hello,

someone (we hope you) made the Spirebound account "{name}" with this e-mail address. To confirm that the address is
yours, open this link within {VERIFY_HOURS} hours:

{SITE_URL}/verify?t={token}

A checked address is how you get back in if you ever lose your password. If you did not make this account, you can
ignore this mail.

Spirebound""")


def is_checked(acc):
    mail_tables()
    rows = sql(f"SELECT c.email FROM spirebound_mail_checked c JOIN accounts a ON a.id=c.account_id WHERE c.account_id={int(acc)} "
               "AND c.email=a.email LIMIT 1")
    return bool(rows)


def verify(token, now=None):
    """The link in the check mail. Returns the message to show."""
    now = now or time.time()
    found = find_link(token, "check", now)
    if not found:
        return "That link is not valid any more: it may be used already or older than two days."
    acc, email = found
    use_link(token, now)
    sql(f"REPLACE INTO spirebound_mail_checked (account_id, email, checked) VALUES ({acc}, {hexlit(email)}, {int(now)})")
    return f"Thank you: {email} is checked. If you ever lose your password, a link to choose a new one can be sent there."


FORGOT_REPLY = ("If that account exists, a mail with a link to choose a new password is on its way to its e-mail address. "
                f"The link works once, for {RESET_MINUTES} minutes.")


def forgot(who, addr, now=None):
    """'Forgot my password': mail a reset link. The answer is the same whether or not the account exists."""
    now = now or time.time()
    tries = [t for t in _forgot_tries.get(addr, []) if now - t < 3600]
    if len(tries) >= FORGOT_TRIES:
        return "Too many requests from here. Please wait an hour."
    _forgot_tries[addr] = tries + [now]
    prune_counters(_forgot_tries, 3600, now)
    reply = FORGOT_REPLY + (" (" + PRETEND_NOTE + ")" if account_mail.is_pretend() else "")
    if not valid_name(who):
        return reply
    rows = sql(f"SELECT id, name, email FROM accounts WHERE (email={hexlit(who)} OR name={hexlit(who)}) LIMIT 1")
    if not rows or not EMAIL_RULE.match(rows[0][2] or ""):
        return reply
    acc, name, email = int(rows[0][0]), rows[0][1], rows[0][2]
    mail_tables()
    sent = sql(f"SELECT COUNT(*) FROM spirebound_mail_links WHERE account_id={acc} AND kind='reset' AND created>{int(now) - 3600}")
    if sent and int(sent[0][0]) >= FORGOT_PER_ACCOUNT:
        return reply
    token = new_link(acc, "reset", email, RESET_MINUTES, now)
    account_mail.send(email, "Spirebound: choose a new password", f"""Hello,

someone (we hope you) asked to choose a new password for the Spirebound account "{name}". Open this link within
{RESET_MINUTES} minutes; it works once:

{SITE_URL}/reset?t={token}

If you did not ask for this, ignore this mail: your password stays as it is.

Spirebound""")
    return reply


def reset_password(token, new, new2, addr, now=None):
    """The form behind the reset link. Returns (ok, message)."""
    now = now or time.time()
    if too_many_fails(addr, now):
        return False, "Too many wrong tries. Wait a few minutes and try again."
    found = find_link(token, "reset", now)
    if not found:
        note_fail(addr, now)
        return False, "That link is not valid any more: it may be used already or older than an hour. Ask for a new one."
    acc = found[0]
    rows = sql(f"SELECT name, email FROM accounts WHERE id={acc} LIMIT 1")
    names = [r[0] for r in sql(f"SELECT name FROM players WHERE account_id={acc}")]
    problem = sec.password_problem(new or "", *(rows[0] if rows else ()), *names)
    if problem:
        return False, problem
    if new != new2:
        return False, "The two new passwords are not the same."
    sql(f"UPDATE accounts SET password={hexlit(sec.hash_password(new))} WHERE id={acc}")
    sql(f"DELETE FROM account_sessions WHERE account_id={acc}")      # whoever had the old password is logged out
    void_reset_links(acc, now)
    return True, "Your new password is set. Log in with it in the game client. Everyone else logged in to this account was logged out."


def forgot_page(msg=""):
    box = f'<p class="msg">{html.escape(msg)}</p>' if msg else ""
    return gen_site.shell("Lost your password?", f"""{box}<p>Type your account name or e-mail. We mail a link to the
account's e-mail address; with it you choose a new password. The link works once, for {RESET_MINUTES} minutes.</p>
<form class="form" method="post" action="/forgot">
<label>Account name or e-mail<input name="account"></label>
<button class="btn">Send the link</button></form>""")


def reset_page(msg="", token="", done=False):
    box = f'<p class="msg">{html.escape(msg)}</p>' if msg else ""
    if done:
        return gen_site.shell("Choose a new password", box)
    return gen_site.shell("Choose a new password", f"""{box}<form class="form" method="post" action="/reset">
<input type="hidden" name="t" value="{html.escape(token)}">
<label>New password (at least 8 characters; a few unrelated words make a strong one)<input name="new" type="password"></label>
<label>New password again<input name="new2" type="password"></label>
<button class="btn">Set the new password</button></form>""")


def verify_page(msg):
    return gen_site.shell("Your e-mail address", f'<p class="msg">{html.escape(msg)}</p>')


def query_value(path, key):
    qs = parse_qs(path.split("?", 1)[1]) if "?" in path else {}
    return (qs.get(key) or [""])[0]


class Handler(BaseHTTPRequestHandler):
    # CR5 exploit review: without a time limit a client could open connections and send nothing (or one byte a
    # minute), keeping one thread each busy for ever. A request must arrive within this many seconds.
    timeout = 20

    def log_message(self, fmt, *args):
        pass

    def reply(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def page(self, text, ctype="text/html; charset=utf-8"):
        body = text if isinstance(text, bytes) else text.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        addr = client_addr(self.client_address[0], self.headers.get("X-Forwarded-For"))
        if self.path.split("?", 1)[0] in ("/signin", "/signin/"):
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size < 0 or size > MAX_BODY:
                    return self.page(signin_page("That request was too large."))
                form = {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode("utf-8", "replace")).items()}
                acc, msg = signin(form, addr)
                if acc is None:
                    return self.page(signin_page(msg, form.get("account", "")))
                cookie = (f"{WEB_COOKIE}={web_signin(acc)}; Path=/; Max-Age={WEB_HOURS * 3600}; HttpOnly; SameSite=Strict")
                return self.go("/wiki/", cookie)
            except Exception as e:
                print("signin error:", type(e).__name__, flush=True)
                return self.page(signin_page("Something went wrong. Please try again."))
        if self.path.split("?", 1)[0] in ("/newchar", "/newchar/"):
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size < 0 or size > MAX_BODY:
                    return self.page(newchar_page("That request was too large."))
                form = {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode("utf-8", "replace")).items()}
                ok, msg = new_character(form.get("account", ""), form.get("password", ""), form.get("character", ""),
                                        form.get("sex", "1"), addr, agree=form.get("agree") == "yes", code=form.get("code", ""))
                return self.page(newchar_page(msg, form.get("account", ""), "" if ok else form.get("character", "")))
            except Exception as e:
                print("newchar error:", e, flush=True)
                return self.page(newchar_page("Something went wrong. Please try again."))
        if self.path.split("?", 1)[0] in ("/security", "/security/"):
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size < 0 or size > MAX_BODY:
                    return self.page(security_page("That request was too large."))
                form = {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode("utf-8", "replace")).items()}
                return self.page(security_post(form, addr))
            except Exception as e:
                print("security error:", e, flush=True)
                return self.page(security_page("Something went wrong. Please try again."))
        if self.path.split("?", 1)[0] in ("/signup", "/signup/"):
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size < 0 or size > MAX_BODY:
                    return self.page(signup_page("That request was too large."))
                form = {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode("utf-8", "replace")).items()}
                ok, msg = signup(form.get("name", ""), form.get("email", ""), form.get("password", ""), form.get("password2", ""), addr,
                                 character=form.get("character", ""), sex=form.get("sex", "1"), agree=form.get("agree") == "yes")
                keep = (lambda k: "" if ok else form.get(k, ""))
                return self.page(signup_page(msg, keep("name"), keep("email"), keep("character")))
            except Exception as e:
                print("signup error:", e, flush=True)
                return self.page(signup_page("Something went wrong. Please try again."))
        if self.path.split("?", 1)[0] in ("/forgot", "/forgot/", "/reset", "/reset/"):     # PL10
            forgetting = self.path.split("?", 1)[0].startswith("/forgot")
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size < 0 or size > MAX_BODY:
                    return self.page((forgot_page if forgetting else reset_page)("That request was too large."))
                form = {k: v[0] for k, v in parse_qs(self.rfile.read(size).decode("utf-8", "replace")).items()}
                if forgetting:
                    return self.page(forgot_page(forgot(form.get("account", ""), addr)))
                ok, msg = reset_password(form.get("t", ""), form.get("new", ""), form.get("new2", ""), addr)
                return self.page(reset_page(msg, form.get("t", ""), done=ok))
            except Exception as e:
                print("lost-password error:", type(e).__name__, flush=True)
                return self.page((forgot_page if forgetting else reset_page)("Something went wrong. Please try again."))
        if self.path.split("?", 1)[0] in ("/api/ask", "/api/ask/"):
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size < 0 or size > MAX_BODY:
                    return self.reply(200, {"status": "too_long", "answer": "That question was too large.", "links": []})
                try:
                    data = json.loads(self.rfile.read(size) or b"{}")
                except ValueError:
                    data = {}
                question = data.get("question", "") if isinstance(data, dict) else ""
                # (who: the browser's own random id, so friends over Tailscale, who all arrive from this PC's address, get
                # one daily count each. It can be faked; the day's total of questions and the day's spending cap count
                # everyone together whatever it says.)
                _acc, floor = reader_floor(self.headers.get("Cookie"))      # it knows only the floors the asker reached
                return self.reply(200, ask_arbiter.default().ask(question, addr, who=data.get("who") if isinstance(data, dict) else None,
                                                                 floor=floor))
            except Exception as e:  # the wiki keeps working whatever happens here
                print("ask error:", type(e).__name__, flush=True)
                return self.reply(200, {"status": "error", "answer": ask_arbiter.ERROR, "links": []})
        try:
            size = int(self.headers.get("Content-Length", 0))
            if size < 0 or size > MAX_BODY:
                return self.reply(200, {"errorCode": 2, "errorMessage": "Request too large."})
            data = json.loads(self.rfile.read(size) or b"{}")
            if not isinstance(data, dict) or data.get("type", "login") != "login":
                return self.reply(200, {"errorCode": 1, "errorMessage": "Not supported."})
            if too_many_fails(addr):
                return self.reply(200, {"errorCode": 3, "errorMessage": "Too many wrong passwords. Wait a few minutes and try again."})
            token = str(data.get("token") or data.get("authenticatorToken") or "")
            res = login(str(data.get("email", "")), str(data.get("password", "")), game_host_for(self.headers.get("Host")), token)
            if res is None:
                note_fail(addr)
                return self.reply(200, {"errorCode": 3, "errorMessage": "Account name or password is not correct."})
            if res.pop("wrongCode", False):
                note_fail(addr)
            self.reply(200, res)
        except Exception as e:  # keep the service alive whatever happens
            print("login error:", e, flush=True)  # details stay in the server window, not in the reply
            self.reply(200, {"errorCode": 2, "errorMessage": "Login service error. Please try again."})

    def go(self, where, cookie=None):
        self.send_response(303)
        self.send_header("Location", where)
        if cookie is not None:
            self.send_header("Set-Cookie", cookie)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def wiki_reply(self, found):
        """A wiki file for this reader: their floor's line on every page, and never kept by a browser or proxy cache
        for another reader."""
        acc, floor = self.reader
        body, ctype = found
        if ctype.startswith("text/html"):
            body = body.replace(b"<!--wiki-account-->", account_line(acc, floor).encode(), 1)
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "private, no-store")
        self.send_header("Vary", "Cookie")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?", 1)[0] in ("/signin", "/signin/"):
            return self.page(signin_page())
        if self.path.split("?", 1)[0] in ("/signout", "/signout/"):
            web_signout(self.headers.get("Cookie"))
            return self.go("/wiki/", f"{WEB_COOKIE}=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict")
        if self.path.split("?", 1)[0] in ("/signup", "/signup/"):
            return self.page(signup_page())
        if self.path.split("?", 1)[0] in ("/rules", "/rules/"):
            return self.page(rules_page())
        if self.path.split("?", 1)[0] in ("/terms", "/terms/", "/privacy", "/privacy/"):   # PL11
            return self.page(legal_page(self.path.split("?", 1)[0].strip("/")))
        if self.path.split("?", 1)[0] in ("/newchar", "/newchar/"):
            return self.page(newchar_page())
        if self.path.split("?", 1)[0] in ("/security", "/security/"):
            return self.page(security_page())
        if self.path.split("?", 1)[0] in ("/forgot", "/forgot/"):           # PL10
            return self.page(forgot_page())
        if self.path.split("?", 1)[0] in ("/reset", "/reset/"):
            token = query_value(self.path, "t")
            try:
                ok = find_link(token, "reset", time.time()) is not None
            except Exception:
                ok = False
            return self.page(reset_page("" if ok else "That link is not valid any more: it may be used already or older "
                                        "than an hour. Ask for a new one on the lost-password page.", token, done=not ok))
        if self.path.split("?", 1)[0] in ("/verify", "/verify/"):
            try:
                return self.page(verify_page(verify(query_value(self.path, "t"))))
            except Exception as e:
                print("verify error:", type(e).__name__, flush=True)
                return self.page(verify_page("Something went wrong. Please try again."))
        if self.path.split("?", 1)[0] in ("/status.json",):     # BT6 (the download page on port 8090 reads it)
            body = json.dumps(server_status()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path.split("?", 1)[0] in ("/status", "/status/"):
            return self.page(status_page())
        if self.path.split("?", 1)[0] in ("/api/ask", "/api/ask/"):
            try:
                return self.reply(200, ask_arbiter.default().status())
            except Exception as e:
                print("ask status error:", type(e).__name__, flush=True)
                return self.reply(200, {"online": False, "message": ask_arbiter.OFFLINE})
        wiki = self.path.split("?", 1)[0].startswith("/wiki")
        self.reader = reader_floor(self.headers.get("Cookie")) if wiki else (None, 1)
        found = site_file(self.path, self.reader[1])
        if found:
            if self.path.split("?", 1)[0] in ("/", "/index.html"):   # BT6: up or down, and the play hours
                return self.page(with_status(found[0]), found[1])
            if wiki:
                return self.wiki_reply(found)
            return self.page(*found)
        self.reply(200, {"service": "Spirebound local login"})


def selftest_security():
    """Two-step login and password changes against a small pretend database (no real database needed)."""
    import re as _re
    global sql
    real = sql
    unhex = lambda s: bytes.fromhex(s[2:]).decode() if s.startswith("0x") else s  # noqa: E731
    db = {"pw": hashlib.sha1(b"old pass word").hexdigest(), "tf": None, "sessions": 1}

    def fake(q):
        if q.startswith("SELECT id, password FROM accounts"):
            return [["7", db["pw"]]] if "0x" + "tomr".encode().hex() in q else []
        m = _re.match(r"UPDATE accounts SET password=(0x[0-9a-f]+) WHERE id=7", q)
        if m:
            db["pw"] = unhex(m.group(1)); return []
        if q.startswith("CREATE TABLE"):
            return []
        if q.startswith("SELECT secret"):
            return [list(map(str, db["tf"]))] if db["tf"] else []
        m = _re.match(r"INSERT INTO spirebound_twofactor .* VALUES \(7, (0x[0-9a-f]+), (\d+), (0x[0-9a-f]*), \d+\)", q)
        if m:
            db["tf"] = [unhex(m.group(1)), int(m.group(2)), unhex(m.group(3)) if len(m.group(3)) > 2 else ""]; return []
        if q.startswith("DELETE FROM spirebound_twofactor"):
            db["tf"] = None; return []
        m = _re.match(r"UPDATE spirebound_twofactor SET last_step=(\d+)", q)
        if m:
            db["tf"][1] = int(m.group(1)); return []
        m = _re.match(r"UPDATE spirebound_twofactor SET backup=(0x[0-9a-f]*)", q)
        if m:
            db["tf"][2] = unhex(m.group(1)) if len(m.group(1)) > 2 else ""; return []
        if q.startswith("SELECT name FROM players"):
            return [["Tom Reed"]]
        if q.startswith("DELETE FROM account_sessions"):
            db["sessions"] = 0; return []
        return []
    sql = fake
    _fails.clear()
    _pending.clear()
    try:
        # an old SHA1 password works once and is upgraded on the spot
        assert check_account("tomr", "old pass word") == 7 and db["pw"].startswith("pbkdf2$"), "old passwords are upgraded"
        assert check_account("tomr", "old pass word") == 7 and check_account("tomr", "wrong") is None
        assert check_account("nobody", "old pass word") is None
        # switch two-step login on: password, then a code from the app
        page = security_post({"do": "start", "account": "tomr", "password": "old pass word"}, "a", now=1000.0)
        token, secret = next(iter(_pending.items()))[0], next(iter(_pending.values()))[2]
        assert sec.pretty_secret(secret) in page and db["tf"] is None, "the key is shown, nothing is on yet"
        page = security_post({"do": "confirm", "setup": token, "code": "000000"}, "a", now=1001.0)
        assert db["tf"] is None and "not right" in page
        page = security_post({"do": "confirm", "setup": token, "code": sec.code_at(secret, 1002.0)}, "a", now=1002.0)
        assert db["tf"] and "backup codes" in page, "two-step login is on, backup codes shown once"
        assert check_second_step(7, sec.code_at(secret, 1002.0 + 30), now=1002.0 + 30), "the next code works right after switching on"
        assert not check_second_step(7, sec.code_at(secret, 1002.0), now=1003.0), "the switch-on code itself does not"
        backups = _re.findall(r"<code>([a-z0-9]{4}-[a-z0-9]{4})</code>", page)
        assert len(backups) == 6 and backups[0] not in db["tf"][2], "only the backup codes' hashes are stored"
        # the game login now needs the code (errorCode 6 makes the client ask for it)
        r = login("tomr", "old pass word")
        assert r == {"errorCode": 6, "errorMessage": "Enter the 6-digit code from your authenticator app."}
        r = login("tomr", "old pass word", token="123456")
        assert r["errorCode"] == 6 and r.get("wrongCode")
        good = sec.code_at(secret, time.time())
        r = login("tomr", "old pass word", token=good)
        assert "session" in r, "the right code lets the player in"
        r = login("tomr", "old pass word", token=good)
        assert r.get("errorCode") == 6, "the same code does not work twice"
        r = login("tomr", "old pass word", token=backups[0])
        assert "session" in r, "a backup code works"
        assert login("tomr", "old pass word", token=backups[0]).get("errorCode") == 6, "a backup code works only once"
        assert login("tomr", "wrong", token=sec.code_at(secret, time.time() + 30)) is None
        # another character needs the code too
        ok, msg = new_character("tomr", "old pass word", "Ash Varrow", "1", "b", agree=True)
        assert not ok and "two-step" in msg
        # change the password: rules, the code, sessions cleared
        page = security_post({"do": "password", "account": "tomr", "password": "old pass word", "code": backups[1],
                              "new": "password123", "new2": "password123"}, "c", now=time.time())
        assert "first ones people guess" in page
        page = security_post({"do": "password", "account": "tomr", "password": "old pass word", "code": backups[2],
                              "new": "yellow kite river", "new2": "yellow kite river"}, "c", now=time.time())
        assert "changed" in page and db["sessions"] == 0 and check_account("tomr", "yellow kite river") == 7
        # switch it off with a backup code
        page = security_post({"do": "off", "account": "tomr", "password": "yellow kite river", "code": backups[3]}, "d", now=time.time())
        assert db["tf"] is None and "off" in page
        assert "session" in login("tomr", "yellow kite river"), "only the password again"
        assert "<script>" not in security_page("<script>x</script>")
    finally:
        sql = real
        _fails.clear()
        _pending.clear()


def selftest():
    """python3 tools/login_server.py --selftest : checks the safety rules without a database."""
    for good in ("jay@localhost", "Test Vanguard", "a.b+c-d_e@x.org"):
        assert valid_name(good), good
    for bad in ("", "x' OR '1'='1", "a;DROP TABLE accounts", "a\\b", 'a"b', "a\nb", "jay\n", "x" * 101, "50%", None, 5):
        assert not valid_name(bad), repr(bad)
    assert hexlit("jay") == "0x6a6179" and "'" not in hexlit("x' OR 1=1 -- ")
    for i in range(MAX_FAILS):
        assert not too_many_fails("t", 1000 + i)
        note_fail("t", 1000 + i)
    assert too_many_fails("t", 1010) and not too_many_fails("other", 1010)
    assert not too_many_fails("t", 1010 + FAIL_WINDOW + 10)
    # R4: the session key is a random token, never the password, and only its hash reaches the database
    global sql
    real, seen = sql, []

    def fake(q):
        seen.append(q)
        if q.startswith("SELECT id, password FROM accounts"):
            return [["7", hashlib.sha1(b"correct horse").hexdigest()]]
        return []
    sql = fake
    try:
        a = login("jay", "correct horse")
        b = login("jay", "correct horse")
        key = a["session"]["sessionkey"]
        # (no "jay" not in key: a random token holds those three letters about once in seven thousand logins, which
        # failed the boot test now and then on 2026-12-21; the token's randomness is checked by the two logins differing)
        assert key != "correct horse" and "correct horse" not in key, "session key must not be the password"
        assert key != b["session"]["sessionkey"], "every login gets a new token"
        assert len(key) >= 40
        stored = [q for q in seen if q.startswith("INSERT INTO account_sessions")]
        assert stored and key not in stored[0] and key.encode().hex() not in stored[0], "only the token's hash is stored"
        assert hashlib.sha256(key.encode()).hexdigest().encode().hex() in stored[0]
        assert login("jay", "wrong") is None
        assert not signup("ab", "a@b.cd", "longenough", "longenough", "x")[0]
        assert not signup("friend1", "a@b.cd", "short", "short", "x")[0]
        assert not signup("friend1", "a@b.cd", "longenough", "different", "x")[0]
        assert not signup("friend1", "a@b.cd", "longenough", "longenough", "y", agree=True, character="")[0], "a character name is needed"
        assert not signup("friend1", "a@b.cd", "longenough", "longenough", "y", agree=True, character="x'; DROP")[0]
        assert not signup("friend1", "a@b.cd", "longenough", "longenough", "y", agree=True, character="Mira", sex="2")[0]
        assert not signup("friend1", "a@b.cd", "longenough", "longenough", "y", character="Tom Reed")[0], "the rules must be agreed"
        seen.clear()
        for rude in ("Kirito", "Fucker", "Gm Mira", "Vesper", "Xwhorex"):
            assert not signup("friend1", "a@b.cd", "longenough", "longenough", "y", agree=True, character=rude)[0], rude
        assert not signup("admin", "a@b.cd", "longenough", "longenough", "y", agree=True, character="Tom Reed")[0], "staff account name"
        assert not any(q.startswith("INSERT") for q in seen), "a refused name never reaches the database"
        seen.clear()
        assert signup("friend1", "a@b.cd", "longenough", "longenough", "y", agree=True, character="Tom  Reed", sex="0")[0]
        made = [q for q in seen if q.startswith("INSERT INTO players")]
        assert made and hexlit("Tom Reed") in made[0] and ", 136, " in made[0], "the first character is made with the account"
        assert "<script>" not in signup_page("<script>x</script>")
        assert 'name="agree"' in signup_page() and "What is not allowed" in rules_page()
        # another character on an existing account: right password, name checks, the rules, the per-account limit
        _fails.clear()
        assert not new_character("jay", "wrong", "Ash Varrow", "1", "z", agree=True)[0]
        assert not new_character("jay", "correct horse", "Kirito", "1", "z", agree=True)[0], "the name checker runs"
        assert not new_character("jay", "correct horse", "Ash Varrow", "1", "z")[0], "the rules must be agreed"
        seen.clear()
        assert new_character("jay", "correct horse", "Ash Varrow", "0", "z", agree=True)[0]
        made = [q for q in seen if q.startswith("INSERT INTO players")]
        assert made and hexlit("Ash Varrow") in made[0] and "7, 1, 0" in made[0], "made on the right account"
        assert "<script>" not in newchar_page("<script>x</script>")
        # SH3: extra character slots raise the limit (at most four); a name given up 30 days ago is held for its account
        sql = lambda q: [["2"]] if "spirebound_account_extras" in q else fake(q)  # noqa: E731
        assert character_limit(7) == MAX_CHARACTERS + 2
        sql = lambda q: [["9"]] if "spirebound_account_extras" in q else fake(q)  # noqa: E731
        assert character_limit(7) == MAX_CHARACTERS + MAX_EXTRA_SLOTS, "never more than four extra"
        sql = lambda q: [["8"]] if "spirebound_name_holds" in q else fake(q)  # noqa: E731
        assert name_held("Old Name", 7) and not name_held("Old Name", 8), "held for its own account only"
        assert not new_character("jay", "correct horse", "Ash Varrow", "0", "z", agree=True)[0], "a held name is refused"
        sql = fake
        assert character_limit(7) == MAX_CHARACTERS and not name_held("Ash Varrow", 7)
        for bad in ("/../config.lua", "/x/../../etc/passwd", "/.local/site/index.html", "/index.html/..", "/A.HTML", "/a.py"):
            assert site_file(bad) is None, bad
        assert site_file("/") and site_file("/rules.html")[1].startswith("text/html") and site_file("/style.css")[1] == "text/css"
        assert site_file("/img/walk_wolf.png")[1] == "image/png" and site_file("/img/../style.css") is None
        if (PUBLIC_DIR / "wiki" / "index.html").is_file():  # the wiki's bare address shows its front page, not JSON
            for bare in ("/wiki", "/wiki/", "/wiki?q=rat", "/wiki/index.html"):
                got = site_file(bare)
                assert got and got[1].startswith("text/html") and b"Spirebound Wiki" in got[0], bare
            assert site_file("/wikix") is None and site_file("/wiki/../config.lua") is None
        assert 'href="style.css"' in signup_page() and "Create your account" in signup_page(), "sign-up wears the website's look"
    finally:
        sql = real
    assert BIND == "127.0.0.1" or os.environ.get("SPIRE_LOGIN_BIND"), "listens on this PC only by default"
    assert game_host_for("100.101.102.103:8080") == "100.101.102.103", "a Tailscale client gets the Tailscale address"
    assert game_host_for("127.0.0.1:8080") == GAME_HOST and game_host_for("evil.example.com") == GAME_HOST, "anything else: this PC"
    assert game_host_for("100.200.1.1:8080") == GAME_HOST, "only Tailscale's 100.64.0.0/10"
    selftest_security()
    # BT6: the play hours come from beta.lua's one line; the status line says up or down
    assert play_hours('SpireBeta.PLAY_HOURS = "Friday 6 pm to Sunday 11 pm"  -- x') == "Friday 6 pm to Sunday 11 pm"
    assert play_hours("SpireBeta.PLAY_HOURS = nil") == NO_HOURS
    # (the file's own line: nil today, the real hours from beta start step 1 on; the rehearsal found this check failing
    # the boot test the moment the hours were set)
    assert isinstance(play_hours(), str) and play_hours().strip()
    assert "is up" in status_line({"up": True, "hours": "x"}) and "is down" in status_line({"up": False, "hours": "x"})
    assert b"server-status" in with_status(b"<html><body class=a><p>hi</p></body></html>")
    assert game_up(1) is False, "a closed port is down"
    # CR5: sign-up attempts are limited per address, wrong ones included (no endless "is this e-mail taken?" probing)
    _signup_tries.pop("probe", None)
    for _ in range(SIGNUP_TRIES):
        signup("x", "bad", "", "", "probe")              # wrong on purpose: refused before the database is asked
    assert "Too many sign-up attempts" in signup("Goodname1", "a@b.cd", "x", "x", "probe")[1], "the 21st try is refused"
    _signup_tries.pop("probe", None)
    assert Handler.timeout and Handler.timeout <= 60, "slow clients are cut off"
    # CR5 second pass: the proxy line is believed only from our own proxy, and only when switched on
    assert client_addr("203.0.113.9", "1.2.3.4", trust=True) == "203.0.113.9", "a stranger can't pick their own address"
    assert client_addr("127.0.0.1", "1.2.3.4", trust=False) == "127.0.0.1", "off unless switched on"
    assert client_addr("127.0.0.1", "9.9.9.9, 1.2.3.4", trust=True) == "1.2.3.4", "the proxy's own entry (the last) counts"
    assert client_addr("127.0.0.1", "1.2.3.4'; DROP", trust=True) == "127.0.0.1", "nonsense is ignored"
    # the two-step setup code can't be guessed without limit
    for i in range(MAX_FAILS):
        note_fail("guess", time.time())
    assert "Too many wrong tries" in security_post({"do": "confirm", "setup": "x", "code": "123456"}, "guess"), "confirm is limited"
    _fails.pop("guess", None)
    # the address lists forget old entries once large
    table = {f"a{i}": [0] for i in range(PRUNE_AT + 5)}
    prune_counters(table, 60, 1000)
    assert not table, "old addresses are forgotten"
    # hostile form values never reach the database: every refusal below happens before any query
    seen2 = []
    globals()["sql"], keep = (lambda q: seen2.append(q) or []), sql
    try:
        for name, mail, char in (("x' OR '1'='1", "a@b.cd", "Mira"), ("Goodname", "a@b.cd' --", "Mira"),
                                 ("Goodname", "a@b.cd", "Mira'); DROP TABLE players; --"), ("Goodname", "a@b.cd", "M" * 5000)):
            ok, _ = signup(name, mail, "long enough pass 1", "long enough pass 1", "hostile", character=char, agree=True)
            assert not ok, (name, mail, char[:20])
        assert not seen2, seen2
        ok, _ = new_character("x' OR 1=1 --", "pw", "Mira", "1", "hostile2", agree=True)
        assert not ok and not seen2, "a hostile account name is refused before the database"
        assert not new_character("jay", "x" * 500, "Mira", "1", "hostile3", agree=True)[0], "a huge password is refused"
    finally:
        globals()["sql"] = keep
    _signup_tries.pop("hostile", None)
    selftest_mail()
    selftest_ask()
    selftest_wiki_floors()
    print("login_server selftest: OK (with two-step login, Ask the Arbiter and the wiki by floor)")


def selftest_mail():
    """PL10: the lost-password page says the same whether or not the account exists, bad links never reach the
    database, and links are built from SITE_URL only."""
    global sql
    real, seen = sql, []

    def fake(q):
        seen.append(q)
        return []
    sql = fake
    try:
        _forgot_tries.clear()
        a = forgot("nobody@example.com", "9.9.9.9", 5000)
        b = forgot("x' OR 1=1", "9.9.9.9", 5001)
        assert a == b and a.startswith(FORGOT_REPLY), (a, b)
        for _ in range(FORGOT_TRIES):
            forgot("nobody", "8.8.8.8", 6000)
        assert forgot("nobody", "8.8.8.8", 6001).startswith("Too many")
        n = len(seen)
        assert find_link("short", "reset", 1) is None and find_link("a'b" * 10, "reset", 1) is None and len(seen) == n
        assert not reset_password("bad", "new password here", "new password here", "7.7.7.7", 7000)[0]
        assert SITE_URL.startswith("http") and "Host" not in SITE_URL
    finally:
        sql = real
        _forgot_tries.clear()
        _mail_ready.clear()
    assert account_mail.selftest() == 0


def selftest_wiki_floors():
    """The wiki by floor: signed out shows Floor 1 and the sign-in line; a signed-in account sees the pack of the highest
    floor its characters reached, never past the floors open; a forged or old cookie is Floor 1; wrong passwords count."""
    import tempfile
    import urllib.error
    import urllib.request
    import struct
    g = globals()
    keep = {k: g[k] for k in ("sql", "check_account", "two_factor", "WIKI_PACKS", "PUBLIC_DIR", "SITE_DIR")}
    tmp = Path(tempfile.mkdtemp())
    for folder, text in ((tmp / "public" / "wiki", "Floor one only <!--wiki-account-->"),
                         (tmp / "packs" / "2" / "wiki", "Floor two pack <!--wiki-account-->")):
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(f"<html><body>{text}</body></html>", encoding="utf-8")
    (tmp / "packs" / "2" / "wiki" / "highland.html").write_text("<p>pack only</p>", encoding="utf-8")
    num = lambda v: "19" + struct.pack("<d", v).hex()  # noqa: E731  a ValueWrapper number, as Canary stores it
    world = {"reached": {11: 2, 12: 1}, "open": True}

    def fake(q):
        if q.startswith("SELECT id FROM players WHERE account_id=7"):
            return [["11"], ["12"]]
        if q.startswith("SELECT id FROM players"):
            return []
        if "key_name IN (" in q:            # the names go in as hex: only the characters asked for come back
            return [[f"player.{i}.spirebound-house.reached", num(v)] for i, v in world["reached"].items()
                    if hexlit(f"player.{i}.spirebound-house.reached") in q]
        if "spirebound-floors.floor-" in q:
            return [["spirebound-floors.floor-1", boss_dead_hex()]] if world["open"] else []
        return []

    def boss_dead_hex():
        key = b"bossDeadAt"
        val = bytes.fromhex(num(1700000000))
        item = b"\x0a" + bytes([len(key)]) + key + b"\x12" + bytes([len(val)]) + val
        table = b"\x0a" + bytes([len(item)]) + item
        return (b"\x2a" + bytes([len(table)]) + table).hex()

    g.update(sql=fake, check_account=lambda a, p: 7 if (a, p) == ("tomr", "right pass") else None,
             two_factor=lambda acc: None, WIKI_PACKS=tmp / "packs", PUBLIC_DIR=tmp / "public", SITE_DIR=tmp / "none")
    _web.clear()
    _floor_seen.clear()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"

    class NoFollow(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    raw = urllib.request.build_opener(NoFollow)

    def get(path, cookie=""):
        req = urllib.request.Request(base + path, headers={"Cookie": cookie} if cookie else {})
        try:
            r = urllib.request.urlopen(req, timeout=10)
            return r.read().decode(), r.headers
        except urllib.error.HTTPError as e:
            return e.read().decode(), e.headers

    def sign_in(pw):
        data = f"account=tomr&password={pw.replace(' ', '+')}".encode()
        try:
            raw.open(urllib.request.Request(base + "/signin", data=data, method="POST"), timeout=10)
            return None
        except urllib.error.HTTPError as e:
            return e.headers.get("Set-Cookie")
    try:
        page, hdr = get("/wiki/")
        assert "Floor one only" in page and "/signin" in page and "pack" not in page, page
        assert "no-store" in hdr.get("Cache-Control", "") and "Cookie" in hdr.get("Vary", ""), dict(hdr)
        assert "pack only" not in get("/wiki/highland.html")[0], "signed out never reaches a pack page"
        assert sign_in("wrong") is None and "not correct" in urllib.request.urlopen(urllib.request.Request(
            base + "/signin", data=b"account=tomr&password=bad", method="POST"), timeout=10).read().decode()
        cookie = sign_in("right pass")
        assert cookie and "HttpOnly" in cookie and "SameSite=Strict" in cookie, cookie
        c = cookie.split(";", 1)[0]
        page, _ = get("/wiki/", c)
        assert "Floor two pack" in page and "Floors 1 to 2" in page and "/signout" in page, page
        assert "pack only" in get("/wiki/highland.html", c)[0]
        assert "Floor one only" in get("/wiki/", c.replace(c[-4:], "AAAA"))[0], "a forged cookie is signed out"
        world["open"] = False                            # Floor 1's boss has not died: no pack, whatever was reached
        _floor_seen.clear()
        assert "Floor one only" in get("/wiki/", c)[0], "never past the floors the tower has opened"
        world.update(open=True, reached={11: 1, 12: 1})
        _floor_seen.clear()
        assert "Floor one only" in get("/wiki/", c)[0], "an account that reached only Floor 1 sees Floor 1"
        world["reached"] = {11: 2}
        _floor_seen.clear()
        assert "Floor two pack" in get("/wiki/", c)[0]
        get("/signout", c)
        assert "Floor one only" in get("/wiki/", c)[0], "after signing out the old cookie is Floor 1"
        assert pack_for(9) == 2 and pack_for(1) is None and pack_for("x") is None
        for k in list(_fails):
            _fails.pop(k, None)
    finally:
        srv.shutdown()
        g.update(keep)
        _web.clear()
        _floor_seen.clear()


def selftest_ask():
    """AI1: the helper's own checks, then /api/ask through a real local connection (no key: the resting message)."""
    import tempfile
    import urllib.request
    assert ask_arbiter.selftest() == 0
    assert broker_talk.selftest() == 0
    keep = ask_arbiter._default
    ask_arbiter._default = ask_arbiter.Helper(state_path=Path(tempfile.mkdtemp()) / "s.json", key=lambda: "", secrets=set())
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{srv.server_address[1]}/api/ask"
        got = json.loads(urllib.request.urlopen(base, timeout=10).read())
        assert got["online"] is False and got["message"] == ask_arbiter.OFFLINE, got
        req = urllib.request.Request(base, data=json.dumps({"question": "What does the Acorn Squirrel drop?"}).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        got = json.loads(urllib.request.urlopen(req, timeout=10).read())
        assert got["status"] == "offline" and got["answer"] == ask_arbiter.OFFLINE, got
        req = urllib.request.Request(base, data=b"x" * (MAX_BODY + 1), method="POST")
        assert json.loads(urllib.request.urlopen(req, timeout=10).read())["status"] == "too_long"
        req = urllib.request.Request(base, data=b"not json", method="POST")
        assert json.loads(urllib.request.urlopen(req, timeout=10).read())["status"] == "empty"
    finally:
        srv.shutdown()
        ask_arbiter._default = keep


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        sys.exit(0)
    print(f"Spirebound login service on {BIND}:{PORT} (website at /, sign-up at /signup)", flush=True)
    threading.Thread(target=site_loop, daemon=True).start()
    broker_talk.Bridge(sql).start()   # AI3: answers what players say to Vesper (the game's spirebound_broker_talk table)
    ThreadingHTTPServer((BIND, PORT), Handler).serve_forever()
