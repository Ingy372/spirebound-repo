#!/usr/bin/env python3
"""Mail for Spirebound accounts (roadmap PL10): the e-mail check after sign-up and the "forgot my password" link.

Until Jay picks a free mail service, every mail goes to the pretend sender: it is written as a text file in
.local/mail/ (never committed) and one line goes to the login service's window, without the link. Nothing leaves
this PC. While the pretend sender is in use, the pages tell players that mail is not switched on yet, and Jay (or a
gamemaster) can open the file and pass a link on by hand.

A real sender (SMTP, which every free mail service offers) is switched on by a file that stays out of git:
.local/mail.json, for example
    {"host": "smtp.example.com", "port": 587, "user": "spirebound@example.com", "password": "...",
     "from": "Spirebound <spirebound@example.com>"}
The password lives only in that file, never in the repo, never on a command line and never in a log.

Usage:  python tools/account_mail.py --selftest
"""
import json
import os
import re
import smtplib
import ssl
import sys
import time
from email.message import EmailMessage
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIL_DIR = Path(os.environ.get("SPIRE_MAIL_DIR", str(ROOT / ".local" / "mail")))
SETTINGS = Path(os.environ.get("SPIRE_MAIL_SETTINGS", str(ROOT / ".local" / "mail.json")))
FROM = "Spirebound <no-reply@spirebound.localhost>"
SAFE = re.compile(r"[^A-Za-z0-9@._+-]")


def settings():
    """The real sender's settings, or None while the pretend sender is in use."""
    try:
        s = json.loads(SETTINGS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return s if isinstance(s, dict) and s.get("host") and s.get("user") and s.get("password") else None


def is_pretend():
    return settings() is None


def pretend_send(to, subject, body, now=None):
    """Write the mail as a file in .local/mail/; returns its path."""
    now = now or time.time()
    MAIL_DIR.mkdir(parents=True, exist_ok=True)
    name = time.strftime("%Y%m%d-%H%M%S", time.localtime(now)) + f"-{int(now * 1000) % 1000:03d}-" + SAFE.sub("_", to)[:60] + ".txt"
    path = MAIL_DIR / name
    path.write_text(f"To: {to}\nFrom: {FROM}\nSubject: {subject}\nDate: {time.ctime(now)}\n\n{body}\n", encoding="utf-8")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    print(f"mail (pretend sender): '{subject}' for {to} written to {path}", flush=True)
    return path


def send(to, subject, body):
    """Send one plain-text mail. Returns True when it was handed on (a real sender) or written (the pretend one)."""
    s = settings()
    if s is None:
        pretend_send(to, subject, body)
        return True
    msg = EmailMessage()
    msg["To"], msg["From"], msg["Subject"] = to, s.get("from") or s["user"], subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(s["host"], int(s.get("port", 587)), timeout=20) as smtp:
            smtp.starttls(context=ssl.create_default_context())
            smtp.login(s["user"], s["password"])
            smtp.send_message(msg)
        print(f"mail: '{subject}' sent to {to}", flush=True)
        return True
    except Exception as e:  # the page still answers; the reason (never the password) goes to the window
        print(f"mail: '{subject}' for {to} could not be sent ({type(e).__name__})", flush=True)
        return False


def selftest():
    import tempfile
    global MAIL_DIR, SETTINGS
    old = MAIL_DIR, SETTINGS
    with tempfile.TemporaryDirectory() as t:
        MAIL_DIR, SETTINGS = Path(t) / "mail", Path(t) / "mail.json"
        try:
            assert is_pretend()
            assert send("wren.hollow@example.com", "Check your e-mail", "Open this link: http://localhost/verify?t=abc")
            files = list(MAIL_DIR.glob("*.txt"))
            assert len(files) == 1 and "verify?t=abc" in files[0].read_text(encoding="utf-8")
            assert "wren.hollow@example.com" in files[0].name and "/" not in files[0].name
            p = pretend_send("../../evil", "x", "y")
            assert p.parent == MAIL_DIR, p
            SETTINGS.write_text(json.dumps({"host": "smtp.example.com", "user": "a"}))
            assert is_pretend(), "no password: still the pretend sender"
            SETTINGS.write_text(json.dumps({"host": "smtp.example.com", "user": "a", "password": "b"}))
            assert not is_pretend()
        finally:
            MAIL_DIR, SETTINGS = old
    print("account_mail selftest: OK")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    print(__doc__)
