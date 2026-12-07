"""The night run's watchdog (design 8): writes down every sign of trouble the moment it happens, with a picture, the
place and the last chat lines. One JSON line per trouble in <run>/troubles.jsonl; the report ranks them.

Trouble kinds (each proven by causing it on purpose: `python tools/nightrun/night.py selftest-watchdog`):
  stuck           no progress toward the errand (the client's STUCK / TIMEOUT / no path lines), or walking in circles
  death           a death, with what hit it and whether it had potions and was healing
  npc_silent      an NPC that did not answer
  refused         a door, gate, NPC or service that said no
  item_refused    an item that could not be used
  no_next_step    the "Next upgrade" line offered nothing to do
  no_progress     no experience or gold for 10 minutes while hunting
  too_easy        no potion used in 20 minutes of hunting
  deadly          two deaths in 20 minutes
  supplies_cost   a town trip that spent more than the hunting since the last trip earned
  spell_unused    a spell or skill it owns that was never worth casting
  client          a crash, a frozen client, frames per second under 20
  server_lag      the server said it was lagging
  server_error    a new [error] line in the night server's log
  head            a bug in the planner itself
"""
from __future__ import annotations

import json
import re
import shutil
import threading
import time
from pathlib import Path

SEVERITY = {"server_error": 9, "death": 8, "deadly": 8, "client": 8, "no_next_step": 7, "refused": 7, "stuck": 6,
            "npc_silent": 6, "item_refused": 5, "no_progress": 6, "supplies_cost": 5, "server_lag": 5, "spell_unused": 3,
            "too_easy": 3, "head": 7, "npc_missing": 6, "fps": 6}
REFUSALS = ("is locked", "you cannot", "you are not allowed",   # ("not possible" and "not enough room" are only a blocked step)
            "you may not", "only climbers", "come back when", "you do not have", "you need")
ITEM_REFUSALS = ("you cannot use this object", "you can't use", "cannot be used")
LAG = ("lag", "server is overloaded")


class Watchdog:
    def __init__(self, out: Path, write_dir: Path, server_log: Path | None = None):
        self.out, self.write_dir, self.server_log = out, write_dir, server_log
        (out / "shots").mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.hunt = {}          # tag -> {last_xp_t, last_potion_t, deaths: [t...]}
        self.earned = {}        # tag -> gold earned since the last town trip
        self.err_seen = 0
        if server_log and server_log.exists():
            self.err_seen = len(server_log.read_text(encoding="utf-8", errors="replace").splitlines())
        self.n = 0

    # ------------------------------------------------------------------ writing one trouble
    def trouble(self, tester, kind, what, st=None):
        st = st or (tester.st if tester else {}) or {}
        with self.lock:
            self.n += 1
            shot = None
            src = st.get("screenshot")
            if src:
                f = self.write_dir / src
                if f.exists():
                    shot = self.out / "shots" / f"{self.n:04d}_{kind}_{tester.tag if tester else 'server'}.png"
                    try:
                        shutil.copyfile(f, shot)
                    except OSError:
                        shot = None
            rec = dict(n=self.n, t=time.strftime("%Y-%m-%d %H:%M:%S"), kind=kind, severity=SEVERITY.get(kind, 4),
                       tester=tester.tag if tester else "server", what=what,
                       where=[st.get("x"), st.get("y"), st.get("z")] if st else None, level=st.get("level"),
                       chat=[m[:200] for m in st.get("messages", [])[-8:]],
                       shot=str(shot.relative_to(self.out)) if shot else None)
            with open(self.out / "troubles.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
        if tester:
            tester.note(f"TROUBLE {kind}: {what}")

    # ------------------------------------------------------------------ hooks from the head
    def started(self, tester):
        h = self.hunt.setdefault(tester.tag, dict(last_xp_t=time.time(), last_potion_t=time.time(), deaths=[], hunting=0.0))
        h["last_xp_t"] = time.time()

    def after_batch(self, tester, label, before, st):
        h = self.hunt.setdefault(tester.tag, dict(last_xp_t=time.time(), last_potion_t=time.time(), deaths=[], hunting=0.0))
        msgs = st.get("messages", [])
        low = [m.lower() for m in msgs]
        log = tester.client.log_lines(300)
        # stuck: the client gave up on a walk
        stuck = [ln for ln in log if ("STUCK at" in ln or "TIMEOUT walking" in ln) and ln not in h.setdefault("seen", set())]
        for ln in stuck:
            h["seen"].add(ln)
        if stuck:
            self.trouble(tester, "stuck", f"{label}: {stuck[-1].strip()}", st)
        # death
        if st.get("died", 0) > before.get("died", 0):
            hits = [m for m in msgs if "due to an attack by" in m]
            h["deaths"] = [t for t in h["deaths"] if time.time() - t < 1200] + [time.time()]
            self.trouble(tester, "death", f"died during '{label}' at level {st.get('level')}; "
                         f"{hits[-1] if hits else 'no attacker line'}; potions left {sum(n for i, n in st.get('bagIds', []) if i in (266, 236, 239))}", st)
            if len(h["deaths"]) >= 2:
                self.trouble(tester, "deadly", f"two deaths in 20 minutes ({label})", st)
                h["deaths"] = []
        # refusals
        for m, l in zip(msgs, low):
            if any(r in l for r in ITEM_REFUSALS):
                self.trouble(tester, "item_refused", f"{label}: {m}", st)
            elif any(r in l for r in REFUSALS) and ":" not in m[:30] and not l.startswith("you see"):
                self.trouble(tester, "refused", f"{label}: {m}", st)
            if any(w in l for w in LAG) and "lag" in l.split():
                self.trouble(tester, "server_lag", f"{label}: {m}", st)
        # pace while hunting
        if "hunt" in label or any(s in label for s in (" walk", "Bramblejaw", "rats")):
            if st.get("experience", 0) > before.get("experience", 0):
                h["last_xp_t"] = time.time()
            elif time.time() - h["last_xp_t"] > 600:
                self.trouble(tester, "no_progress", f"no experience for {int((time.time() - h['last_xp_t']) / 60)} minutes ({label})", st)
                h["last_xp_t"] = time.time()
            if st.get("potions", 0) > before.get("potions", 0) or st.get("manaPots", 0) > before.get("manaPots", 0):
                h["last_potion_t"] = time.time()
            elif time.time() - h["last_potion_t"] > 1200 and st.get("level", 0) >= 8:
                self.trouble(tester, "too_easy", f"no potion needed for 20 minutes ({label}, level {st.get('level')})", st)
                h["last_potion_t"] = time.time()
        # frames
        if st.get("lowFps", 0) > before.get("lowFps", 0) + 3:
            self.trouble(tester, "fps", f"frames per second under 20 ({st.get('lowFps')} samples so far, now {st.get('fps')})", st)
        # unused spells: owned, weighed up a lot, never cast
        for words, u in (st.get("spells") or {}).items():
            key = f"unused {words}"
            if u.get("considered", 0) >= 300 and u.get("used", 0) == 0 and key not in h.setdefault("flags", set()):
                h["flags"].add(key)
                self.trouble(tester, "spell_unused", f"{u.get('name')} ({u.get('kind')}) weighed up {u['considered']} times, never cast", st)
        self.check_server(tester)

    def town_trip(self, tester, start_gold, funds, st):
        earned = self.earned.pop(tester.tag, None)
        spent = max(0, funds - (st and sum({3031: 1, 3035: 100, 3043: 10000}.get(i, 0) * n for i, n in st.get("bagIds", [])) or 0))
        if earned is not None and earned > 0 and spent > earned * 1.0 and spent > 200:
            self.trouble(tester, "supplies_cost", f"supplies cost about {spent} gold, the hunting since the last trip earned about {earned}", st)

    def hunt_done(self, tester, ground, totals, secs, xp):
        self.earned[tester.tag] = self.earned.get(tester.tag, 0) + max(0, int(tester.st.get("lootValue", 0)))
        with open(self.out / "laps.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(t=time.strftime("%H:%M:%S"), tester=tester.tag, ground=ground["id"], title=ground["title"],
                                    level=tester.st.get("level"), secs=int(secs), xp=xp, played=int(tester.played))) + "\n")

    def check_server(self, tester=None):
        if not self.server_log or not self.server_log.exists():
            return
        with self.lock:
            lines = self.server_log.read_text(encoding="utf-8", errors="replace").splitlines()
            new, self.err_seen = lines[self.err_seen:], len(lines)
        for ln in new:
            if "[error]" in ln and not re.search(r"key\.pem|boosted boss|Sweeping Takedown", ln):
                self.trouble(None, "server_error", ln.strip()[:300], {})
