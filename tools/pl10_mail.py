#!/usr/bin/env python3
"""PL10 and PL11 proof: the website's account pages on a test copy, played through as a stranger would.

A copy of the login service runs from this folder on its own port (8981) against its own database
(spirebound_pl10, made from the game's own schema), with the pretend mail sender writing into /root/pl10_mail. It
never touches the live, night or any other server. The test signs up (and is refused first without the rules tick),
reads the check mail and opens its link, asks for a lost-password link, reads that mail, chooses a new password on
the page behind it, logs in with the new password (the old one and a second use of the link are refused), and reads
the rules, terms and privacy pages. At the end the database and the mail folder are removed.

Usage (from Windows or WSL):  python tools/pl10_mail.py
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WSL_REPO = "/mnt/c/Users/Muth3/Desktop/spirebound-repo"
DB, PORT, MAIL = "spirebound_pl10", 8981, "/root/pl10_mail"
BASE = f"http://127.0.0.1:{PORT}"


def mysql(q):
    r = subprocess.run(["mysql", "-h127.0.0.1", "-uspire", "-pspiretest", DB, "-N", "-e", q], capture_output=True, text=True)
    return r.stdout.strip()


def http(path, form=None):
    data = urllib.parse.urlencode(form).encode() if form is not None else None
    with urllib.request.urlopen(urllib.request.Request(BASE + path, data=data), timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def login(account, password):
    req = urllib.request.Request(BASE + "/", data=json.dumps({"type": "login", "email": account, "password": password}).encode())
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())


def mails():
    return sorted(Path(MAIL).glob("*.txt")) if Path(MAIL).exists() else []


def link(path, kind):
    m = re.search(r"http://127\.0\.0\.1:%d(/%s\?t=[A-Za-z0-9_-]+)" % (PORT, kind), path.read_text())
    return m.group(1) if m else ""


def msg(page):
    m = re.search(r'<p class="msg">(.*?)</p>', page, re.S)
    return m.group(1) if m else "(no message on the page)"


def inside():
    checks = []

    def check(what, ok, detail=""):
        checks.append((what, bool(ok)))
        print(("PASS  " if ok else "FAIL  ") + what + (f"  ({detail})" if detail and not ok else ""), flush=True)

    acc, mail, pw, char = "wrenpl", "wren.hollow@pl10-mail.com", "lantern moss harbor", "Wren Hollow"
    form = {"name": acc, "email": mail, "password": pw, "password2": pw, "character": char, "sex": "1"}
    # PL11: the pages are served, and sign-up links them and refuses without the tick
    for path, words in (("/rules", "What is not allowed"), ("/terms", "One account is for one person"), ("/privacy", "Your password is never stored")):
        page = http(path)
        check(f"{path} is served", words in page, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))[:300])
    page = http("/signup")
    check("the sign-up page links the rules, the terms and the privacy page",
          all(h in page for h in ('href="/rules"', 'href="/terms"', 'href="/privacy"')))
    page = http("/signup", form)
    check("sign-up without the tick is refused", "tick the box" in msg(page) and mysql(f"SELECT COUNT(*) FROM accounts WHERE name='{acc}'") == "0",
          msg(page))
    page = http("/signup", {**form, "agree": "yes"})
    check("sign-up with the tick makes the account", mysql(f"SELECT COUNT(*) FROM accounts WHERE name='{acc}'") == "1",
          msg(page))
    check("the sign-up page says a check mail was sent", "We sent a mail to" in page)
    # PL10: the check mail and its link
    got = mails()
    check("the pretend sender wrote the check mail", len(got) == 1 and "check your e-mail" in got[0].read_text().lower())
    if got:
        print("---- the check mail, as the pretend sender wrote it ----\n" + got[0].read_text().strip() + "\n----")
    v = link(got[0], "verify") if got else ""
    page = http(v) if v else ""
    check("its link checks the address", "is checked" in page and mysql("SELECT COUNT(*) FROM spirebound_mail_checked") == "1")
    check("the same link a second time is refused", v and "not valid any more" in http(v))
    # lost password
    reply_known = http("/forgot", {"account": acc})
    reply_unknown = http("/forgot", {"account": "nobody-here"})
    strip = lambda s: re.sub(r"<[^>]+>", " ", s)
    check("the lost-password page answers the same for an account that does not exist",
          "a mail with a link" in reply_known and strip(reply_known) == strip(reply_unknown))
    got = mails()
    reset_mail = [m for m in got if "new password" in m.read_text()]
    check("the pretend sender wrote one reset mail (none for the unknown account)", len(reset_mail) == 1 and len(got) == 2)
    if reset_mail:
        print("---- the reset mail ----\n" + reset_mail[0].read_text().strip() + "\n----")
    r = link(reset_mail[0], "reset") if reset_mail else ""
    check("the reset link opens the new-password form", r and 'name="new"' in http(r))
    token = r.split("t=", 1)[1] if r else ""
    page = http("/reset", {"t": token, "new": "short", "new2": "short"})
    check("a weak new password is refused", "new password is set" not in page)
    new = "copper ferns at dawn"
    page = http("/reset", {"t": token, "new": new, "new2": new})
    check("a good new password is set", "new password is set" in page)
    check("the game login takes the new password", "session" in login(mail, new))
    check("the old password is refused", "session" not in login(mail, pw))
    check("the reset link a second time is refused", "not valid any more" in http("/reset", {"t": token, "new": "another fine pass", "new2": "another fine pass"}))
    check("links are stored only as hashes", mysql(f"SELECT COUNT(*) FROM spirebound_mail_links WHERE token LIKE '%{token[:12]}%'") == "0")
    ok = all(c[1] for c in checks)
    print(f"RESULT {'ok' if ok else 'some failed'} ({sum(c[1] for c in checks)} of {len(checks)})")
    return 0 if ok else 1


SCRIPT = r"""set -u
R=%(repo)s
ss -ltn | grep -q ':%(port)d ' && { echo "PORT-BUSY"; exit 1; }
mysql -uroot --protocol=socket -e "DROP DATABASE IF EXISTS %(db)s; CREATE DATABASE %(db)s"
for h in localhost 127.0.0.1; do mysql -uroot --protocol=socket -e "GRANT ALL PRIVILEGES ON %(db)s.* TO 'spire'@'$h'"; done
mysql -uroot --protocol=socket %(db)s < /root/sb/.build/server/schema.sql
# a plain copy of the folder (no links), without its private, built and heavy parts
rm -rf %(mail)s /root/pl10_root && mkdir -p /root/pl10_root %(mail)s
rsync -a --exclude .git --exclude .local --exclude .build --exclude .cache --exclude backups --exclude art \
  --exclude screenshots --exclude legacy --exclude __pycache__ --exclude '*.otbm' --exclude 'server/local.env' "$R/" /root/pl10_root/
find /root/pl10_root/tools -name '*.py' | xargs sed -i 's/\r$//'
cd /root/pl10_root && MYSQL_DATABASE=%(db)s SPIRE_MAIL_DIR=%(mail)s SPIRE_MAIL_SETTINGS=/root/pl10_no_mail.json \
  SPIRE_SITE_URL=http://127.0.0.1:%(port)d setsid python3 tools/login_server.py %(port)d > /root/pl10_web.out 2>&1 < /dev/null &
for i in $(seq 1 40); do ss -ltn | grep -q ':%(port)d ' && break; sleep 0.5; done
python3 /root/pl10_root/tools/pl10_mail.py --inside; RC=$?
pkill -f "login_server.py %(port)d"; sleep 1
echo "---- the service's window ----"; grep -v "^$" /root/pl10_web.out | tail -8
mysql -uroot --protocol=socket -e "DROP DATABASE IF EXISTS %(db)s"
rm -rf %(mail)s /root/pl10_root /root/pl10_web.out
exit $RC
"""


def main():
    if "--inside" in sys.argv:
        return inside()
    f = ROOT / ".local" / "pl10.sh"
    f.parent.mkdir(exist_ok=True)
    f.write_bytes((SCRIPT % {"repo": WSL_REPO, "db": DB, "port": PORT, "mail": MAIL}).replace("\r\n", "\n").encode())
    r = subprocess.run(["wsl", "-u", "root", "--", "bash", "-c", f"tr -d '\\r' < '{WSL_REPO}/.local/pl10.sh' > /root/pl10.sh && bash /root/pl10.sh; R=$?; rm -f /root/pl10.sh; exit $R"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    out = r.stdout + r.stderr
    (ROOT / ".local" / "pl10.log").write_text(out, encoding="utf-8")
    print(out[-6000:])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main() or 0)
