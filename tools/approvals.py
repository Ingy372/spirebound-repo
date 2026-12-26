#!/usr/bin/env python3
"""The approvals page (roadmap TB2): one page of everything waiting on Jay.

Design: docs/superpowers/specs/2026-12-07-approvals-page-design.md

  python tools/approvals.py build                  writes .local/approvals/index.html (local only)
  python tools/approvals.py add --title T --kind art|map|design --ask "..." --recommend "..."
                                [--old P] [--new P] [--picture P] [--fyi] [--id ID] [--date YYYY-MM-DD]
  python tools/approvals.py answer <id|Q123> "<Jay's words>"
  python tools/approvals.py serve [--tailscale]    port 8095, this PC only unless --tailscale (secret address)
  python tools/approvals.py selftest

The page is built from QUESTIONS.md, ROADMAP.md (tasks marked with the person sign) and approvals/items/*.json,
never from memory. Pictures are referenced by path and copied into .local/approvals/img/ at build time, so a
picture under .local/ (which may show Tibia sprites) never reaches git or website/public/.
"""
import argparse
import datetime
import html
import http.server
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_records as cr  # noqa: E402

ITEMS = os.path.join("approvals", "items")
OUT = os.path.join(".local", "approvals")
PORT = 8095
KINDS = ("art", "map", "design")
JAY = "\U0001F9D1"
TS_EXE = r"C:\Program Files\Tailscale\tailscale.exe"
PIC_EXT = (".png", ".gif", ".jpg", ".jpeg", ".webp")


def today():
    return datetime.date.today().isoformat()


# ---------------------------------------------------------------- safety

def _norm(p):
    return os.path.normcase(os.path.abspath(p)).replace("\\", "/")


def is_reference(src):
    """True for Tibia reference art: anything under .local/artref or with 'ref_' in its file name."""
    n = _norm(src)
    return "/.local/artref/" in n or n.endswith("/.local/artref") or "ref_" in os.path.basename(n).lower()


def in_public(dest):
    return "/website/public" in _norm(dest)


def guard_copy(src, dest):
    """Refuse to write reference art (or anything from this tool) into website/public/."""
    if in_public(dest):
        if is_reference(src):
            raise PermissionError("refused: %s is Tibia reference art and may never go into website/public/" % src)
        raise PermissionError("refused: the approvals page never writes into website/public/ (%s)" % dest)


def safe_copy(src, dest):
    guard_copy(src, dest)
    shutil.copyfile(src, dest)


# ---------------------------------------------------------------- items

def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:48].strip("-") or "item"


def items_dir(root):
    return os.path.join(root, ITEMS)


def load_items(root):
    d = items_dir(root)
    out, bad = [], []
    if not os.path.isdir(d):
        return out, bad
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json"):
            continue
        try:
            with open(os.path.join(d, name), encoding="utf-8") as f:
                it = json.load(f)
            it.setdefault("id", name[:-5])
            out.append(it)
        except (ValueError, OSError) as e:
            bad.append("%s: %s" % (name, e))
    return out, bad


def save_item(root, it):
    os.makedirs(items_dir(root), exist_ok=True)
    with open(os.path.join(items_dir(root), it["id"] + ".json"), "wb") as f:
        f.write((json.dumps(it, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def rel(root, p):
    """Store paths relative to the repository when they are inside it."""
    a = os.path.abspath(p if os.path.isabs(p) else os.path.join(root, p))
    try:
        r = os.path.relpath(a, root)
    except ValueError:
        return a.replace("\\", "/")
    return a.replace("\\", "/") if r.startswith("..") else r.replace("\\", "/")


def add_item(root, title, kind, ask="", recommend="", old=(), new=(), pictures=(), fyi=False, item_id=None,
             date=None, answer=None, answer_date=None):
    if kind not in KINDS:
        raise ValueError("kind must be one of %s" % ", ".join(KINDS))
    it = {
        "id": slug(item_id or title),
        "title": title,
        "kind": kind,
        "date": date or today(),
        "status": "fyi" if fyi else "open",
        "ask": ask,
        "recommend": recommend,
        "old": [rel(root, p) for p in old],
        "new": [rel(root, p) for p in new],
        "pictures": [rel(root, p) for p in pictures],
    }
    if answer is not None:
        it["status"] = "answered"
        it["answer"] = {"words": answer, "date": answer_date or today()}
    save_item(root, it)
    return it


def answer_item(root, item_id, words, date=None):
    path = os.path.join(items_dir(root), item_id + ".json")
    if not os.path.exists(path):
        raise KeyError("no approvals item called %s (looked for %s)" % (item_id, path))
    with open(path, encoding="utf-8") as f:
        it = json.load(f)
    it["answer"] = {"words": words, "date": date or today()}
    it["status"] = "answered"
    save_item(root, it)
    return it


# ---------------------------------------------------------------- questions

def answer_question(root, qid, words, date=None):
    """Write Jay's answer into QUESTIONS.md and move the question to the top of the Answered list."""
    date = date or today()
    text, nl = cr.read(root, cr.QUESTIONS)
    if text is None:
        raise KeyError("QUESTIONS.md is missing")
    lines = text.split("\n")
    qs = [q for q in cr.parse_questions(text) if q["id"].lower() == qid.lower()]
    opens = [q for q in qs if q["section"].lower().startswith("open")]
    if not opens:
        if qs:
            raise KeyError("%s is not in the open list (it is under '%s')" % (qid, qs[0]["section"]))
        raise KeyError("no question %s in QUESTIONS.md" % qid)
    q = opens[0]
    start, end = q["start"], q["end"]
    while end > start + 1 and lines[end - 1].strip() == "":
        end -= 1
    block = lines[start:end]
    words_q = words.strip()
    if not (words_q.startswith('"') and words_q.endswith('"')):
        words_q = '"%s"' % words_q.replace('"', "'")
    new_line = "- **Jay's answer (%s):** %s" % (date, words_q)
    out, placed = [], False
    for line in block:
        c = cr.clean(line)
        if c.lower().startswith("still open"):
            continue
        m = cr.ANSWER.match(c)
        if m and not m.group(1).strip() and not placed:
            out.append(new_line)
            placed = True
            continue
        if m and m.group(1).strip() and cr.STILL_OPEN.search(m.group(1)):
            line = re.sub(r"\s*\bstill open\b[^.]*\.?", "", line, flags=re.I).rstrip()
        out.append(line)
    if not placed:
        out.append(new_line)
    rest = lines[:start] + lines[end:]
    # tidy blank lines left behind
    while start < len(rest) and start > 0 and rest[start].strip() == "" and rest[start - 1].strip() == "":
        del rest[start]
    ans = next((i for i, l in enumerate(rest) if l.startswith("## ") and l[3:].strip().lower().startswith("answered")),
               None)
    if ans is None:
        rest += ["", "## Answered", ""]
        ans = len(rest) - 2
    ins = ans + 1
    while ins < len(rest) and rest[ins].strip() == "":
        ins += 1
    # skip an italic note line under the heading, if any
    if ins < len(rest) and rest[ins].startswith("*") and not rest[ins].startswith("**"):
        ins += 1
        while ins < len(rest) and rest[ins].strip() == "":
            ins += 1
    rest[ins:ins] = out + [""]
    cr.write(root, cr.QUESTIONS, "\n".join(rest), nl)
    return q["id"]


def question_cards(root):
    text, _ = cr.read(root, cr.QUESTIONS)
    if not text:
        return []
    lines = text.split("\n")
    cards = []
    for q in cr.parse_questions(text):
        if not q["section"].lower().startswith("open"):
            continue
        body, rec, assumed, replies, still = [], [], [], [], []
        for line in lines[q["start"] + 1:q["end"]]:
            if not line.strip():
                continue
            c = cr.clean(line)
            m = re.match(r"^(?:My )?recommendation[^:]*:\s*(.*)$", c, re.I)
            a = re.match(r"^Assumed until you answer[^:]*:\s*(.*)$", c, re.I)
            an = cr.ANSWER.match(c)
            if m:
                rec.append(m.group(1))
            elif a:
                assumed.append(a.group(1))
            elif an:
                if an.group(1).strip():
                    replies.append(c)
            elif c.lower().startswith("still open"):
                still.append(c)
            else:
                body.append(line)
        mdate = re.search(r"\((\d{4}-\d\d-\d\d)", q["title"])
        cards.append({
            "id": q["id"], "title": q["title"], "date": mdate.group(1) if mdate else "",
            "body": body, "recommend": rec, "assumed": assumed, "replies": replies, "still": still,
        })
    return cards


def roadmap_cards(root):
    text, _ = cr.read(root, cr.ROADMAP)
    if not text:
        return []
    out = []
    for t in cr.parse_tasks(text, cr.ROADMAP):
        if t["mark"].lower() == "x" or JAY not in t["text"]:
            continue
        name = t["names"][0] if t["names"] else ""
        rest = t["text"].split("**", 2)[-1].strip() if t["text"].count("**") >= 2 else ""
        out.append({"name": name, "head": t["head"].replace(JAY, "").strip(), "rest": rest, "line": t["line"]})
    return out


# ---------------------------------------------------------------- page

def md(s):
    """A tiny, safe subset of Markdown: **bold**, `code`, *italic*."""
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    return s


def md_lines(lines):
    out, in_list = [], False
    for line in lines:
        st = line.strip()
        if st.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>%s</li>" % md(st[2:]))
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append("<p>%s</p>" % md(st))
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


CSS = """
:root{--bg:#16181d;--card:#20232b;--line:#333845;--ink:#e9e6df;--dim:#a9a69e;--gold:#e0b25c;--ok:#7fc58b;--bad:#e07a6a}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
header{padding:18px 16px 8px;max-width:980px;margin:auto}
h1{font-size:1.4rem;margin:0 0 4px}header p{margin:0;color:var(--dim);font-size:.9rem}
nav{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);display:flex;gap:6px;
 padding:8px 12px;overflow-x:auto}
nav a{color:var(--ink);text-decoration:none;white-space:nowrap;padding:6px 10px;border-radius:16px;background:var(--card);
 font-size:.9rem}
main{max-width:980px;margin:auto;padding:8px 12px 60px}
h2{font-size:1.15rem;margin:26px 4px 10px;color:var(--gold)}
h3{font-size:1rem;margin:18px 4px 8px;color:var(--dim);font-weight:600}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:0 0 14px}
.card h4{margin:0 0 4px;font-size:1.05rem}
.meta{color:var(--dim);font-size:.82rem;margin-bottom:8px}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;background:#2d3240;margin-right:6px;font-size:.78rem}
.ask{font-weight:600;margin:10px 0 4px}
.rec{border-left:3px solid var(--gold);padding:4px 10px;margin:8px 0;background:#262a33;border-radius:0 6px 6px 0}
.assumed{color:var(--dim);font-size:.9rem}
.say{margin-top:10px;font-size:.9rem;color:var(--dim)}
.say code{display:inline-block;background:#11131a;color:var(--ok);padding:3px 8px;border-radius:6px;margin:2px 4px 2px 0;
 font-size:.95rem;user-select:all}
.answer{border-left:3px solid var(--ok);padding:4px 10px;margin:8px 0;background:#232b26;border-radius:0 6px 6px 0}
.pics{display:grid;gap:10px;margin:10px 0}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:10px}
@media (max-width:640px){.pair{grid-template-columns:1fr}}
figure{margin:0;background:#8a8a8a;border-radius:8px;overflow:hidden}
figure img{display:block;margin:auto;max-width:100%;height:auto;cursor:zoom-in}
figcaption{background:#2a2e38;color:var(--dim);font-size:.8rem;padding:4px 8px}
.missing{padding:28px 10px;text-align:center;color:#222;font-size:.85rem;word-break:break-all}
details{margin-top:6px}summary{cursor:pointer;color:var(--dim);font-size:.9rem}
.body p{margin:6px 0}.body ul{margin:6px 0;padding-left:20px}
code{background:#11131a;padding:1px 5px;border-radius:4px;font-size:.88em}
.empty{color:var(--dim);padding:6px 4px}
#zoom{position:fixed;inset:0;background:rgba(0,0,0,.92);display:none;z-index:20;overflow:auto;-webkit-overflow-scrolling:touch}
#zoom.on{display:block}#zoom img{display:block;margin:auto;image-rendering:pixelated;max-width:none}
#zoom.fit img{max-width:100%;max-height:100vh}
#zoombar{position:fixed;top:8px;right:8px;z-index:21;display:none;gap:6px}
#zoombar.on{display:flex}#zoombar button{font:inherit;padding:6px 12px;border-radius:16px;border:0;background:#333a48;color:#fff}
"""

JS = """
(function(){
 // (Jay, 2026-12-25: "some of the gif's are very low quality") a picture is shown at its own size or a whole number of
 // times bigger, counted in the screen's own pixels: stretched to fit, its pixels came out uneven and the names in the
 // films could not be read. One too wide for the page is shrunk smoothly; a click still shows it bigger.
 function fit(i){var n=i.naturalWidth,d=window.devicePixelRatio||1,a=i.parentNode.clientWidth;if(!n||!a)return;
  var k=Math.floor(a*d/n);i.style.imageRendering=k>=1?'pixelated':'auto';i.style.width=k>=1?(n*k/d)+'px':'100%';}
 function all(){document.querySelectorAll('figure img').forEach(fit);}
 document.addEventListener('load',function(e){if(e.target.tagName==='IMG'&&e.target.closest('figure'))fit(e.target);},true);
 document.addEventListener('toggle',all,true);window.addEventListener('resize',all);window.addEventListener('load',all);
 var z=document.getElementById('zoom'),zi=z.querySelector('img'),bar=document.getElementById('zoombar'),scale=1;
 function show(src){zi.src=src;scale=1;zi.style.width='';z.className='on fit';bar.className='on';}
 function hide(){z.className='';bar.className='';zi.src='';}
 document.addEventListener('click',function(e){var t=e.target;
  if(t.tagName==='IMG'&&t.closest('figure')){e.preventDefault();show(t.getAttribute('src'));}});
 z.addEventListener('click',function(){
  if(z.classList.contains('fit')){z.classList.remove('fit');scale=2;zi.style.width=(zi.naturalWidth*scale)+'px';}
  else hide();});
 document.getElementById('zin').onclick=function(){z.classList.remove('fit');scale=Math.min(scale*1.5,12);
  zi.style.width=(zi.naturalWidth*scale)+'px';};
 document.getElementById('zout').onclick=function(){z.classList.remove('fit');scale=Math.max(scale/1.5,.25);
  zi.style.width=(zi.naturalWidth*scale)+'px';};
 document.getElementById('zclose').onclick=hide;
 document.addEventListener('keydown',function(e){if(e.key==='Escape')hide();});
})();
"""


class Pictures:
    """Copies the pictures one build uses into img/, and remembers which were missing."""

    def __init__(self, root, out_dir):
        self.root, self.out_dir = root, out_dir
        self.img = os.path.join(out_dir, "img")
        os.makedirs(self.img, exist_ok=True)
        self.used, self.missing = set(), []

    def place(self, item_id, path, n):
        src = path if os.path.isabs(path) else os.path.join(self.root, path)
        ext = os.path.splitext(path)[1].lower()
        if not os.path.isfile(src) or ext not in PIC_EXT:
            self.missing.append("%s: %s" % (item_id, path))
            return None
        name = "%s-%d%s" % (item_id, n, ext)
        dest = os.path.join(self.img, name)
        if not (os.path.exists(dest) and os.path.getsize(dest) == os.path.getsize(src)
                and os.path.getmtime(dest) >= os.path.getmtime(src)):
            safe_copy(src, dest)
        self.used.add(name)
        return "img/" + name

    def prune(self):
        for name in os.listdir(self.img):
            p = os.path.join(self.img, name)
            if name not in self.used and os.path.isfile(p):
                os.remove(p)


def fig(pics, item_id, path, n, caption):
    src = pics.place(item_id, path, n)
    cap = html.escape(caption or os.path.basename(path))
    if not src:
        return ('<figure><div class="missing">Picture missing:<br>%s</div><figcaption>%s</figcaption></figure>'
                % (html.escape(path), cap))
    return '<figure><img src="%s" alt="%s" loading="lazy"><figcaption>%s</figcaption></figure>' % (src, cap, cap)


def item_card(it, pics):
    iid = it["id"]
    parts = ['<div class="card" id="%s">' % html.escape(iid)]
    parts.append("<h4>%s</h4>" % md(it.get("title", iid)))
    parts.append('<div class="meta"><span class="tag">%s</span>%s · <code>%s</code></div>'
                 % (html.escape(it.get("kind", "")), html.escape(it.get("date", "")), html.escape(iid)))
    old, new, more = it.get("old") or [], it.get("new") or [], it.get("pictures") or []
    n = 0
    figs = []
    for i in range(max(len(old), len(new))):
        row = []
        if i < len(old):
            n += 1
            row.append(fig(pics, iid, old[i], n, "Old: " + os.path.basename(old[i])))
        if i < len(new):
            n += 1
            row.append(fig(pics, iid, new[i], n, "New: " + os.path.basename(new[i])))
        figs.append('<div class="pair">%s</div>' % "".join(row) if len(row) == 2 else row[0])
    for p in more:
        n += 1
        figs.append(fig(pics, iid, p, n, os.path.basename(p)))
    if figs:
        parts.append('<div class="pics">%s</div>' % "".join(figs))
    if it.get("ask"):
        parts.append('<div class="ask">%s</div>' % md(it["ask"]))
    if it.get("recommend"):
        parts.append('<div class="rec"><b>My recommendation:</b> %s</div>' % md(it["recommend"]))
    if it.get("status") == "answered" and it.get("answer"):
        a = it["answer"]
        parts.append('<div class="answer"><b>Your answer (%s):</b> "%s"</div>'
                     % (html.escape(a.get("date", "")), md(a.get("words", ""))))
    elif it.get("status") == "open":
        parts.append('<div class="say">To answer, say: <code>approve %s</code> or <code>%s: your words</code></div>'
                     % (html.escape(iid), html.escape(iid)))
    else:
        parts.append('<div class="say">Nothing to decide. To comment, say: <code>%s: your words</code></div>'
                     % html.escape(iid))
    parts.append("</div>")
    return "\n".join(parts)


def question_card(q):
    parts = ['<div class="card" id="%s">' % q["id"]]
    parts.append("<h4>%s</h4>" % md(q["title"]))
    parts.append('<div class="meta"><span class="tag">question</span>from QUESTIONS.md</div>')
    if q["body"]:
        parts.append('<details%s><summary>The question in full</summary><div class="body">%s</div></details>'
                     % (" open" if len(q["body"]) <= 3 else "", md_lines(q["body"])))
    for r in q["recommend"]:
        parts.append('<div class="rec"><b>My recommendation:</b> %s</div>' % md(r))
    for a in q["assumed"]:
        parts.append('<div class="assumed"><b>Assumed until you answer:</b> %s</div>' % md(a))
    for r in q["replies"]:
        parts.append('<div class="answer">%s</div>' % md(r))
    for s in q["still"]:
        parts.append('<div class="assumed">%s</div>' % md(s))
    yes = "yes" if q["recommend"] else "your answer"
    parts.append('<div class="say">To answer, say: <code>%s: %s</code></div>' % (q["id"], yes))
    parts.append("</div>")
    return "\n".join(parts)


def task_card(t):
    rest = re.sub(r"\s+", " ", t["rest"])
    if len(rest) > 420:
        rest = rest[:417].rsplit(" ", 1)[0] + " …"
    return ('<div class="card"><h4>%s</h4><div class="meta"><span class="tag">roadmap</span>ROADMAP.md line %d</div>'
            '<div class="body"><p>%s</p></div></div>' % (md(t["head"]), t["line"], md(rest)))


def mark_section(root):
    """Links to the sprite studio's marking pages (art/workbench/studio.py mark <name> --serve), where Jay circles a
    spot on a sprite and types a few words; the art session then sees the note with its frame and pixel box."""
    sdir = os.path.join(root, "art", "studio")
    names = sorted(n for n in os.listdir(sdir) if os.path.exists(os.path.join(sdir, n, "project.json"))) \
        if os.path.isdir(sdir) else []
    if not names:
        return ""
    links = " ".join('<a href="http://127.0.0.1:8096/%s/">%s</a>' % (html.escape(n), html.escape(n)) for n in names)
    return ('<h3>Mark up a sprite</h3><div class="empty">Circle a spot on a sprite and type a few words; the art '
            'session sees it with the exact frame and pixels. Open while Claude has the marking page running: %s</div>'
            % links)


def build(root=REPO, out_dir=None, quiet=False):
    """Write the page. Returns (path, warnings)."""
    out_dir = out_dir or os.path.join(root, OUT)
    if in_public(out_dir):
        raise PermissionError("refused: the approvals page is local only and never goes into website/public/")
    os.makedirs(out_dir, exist_ok=True)
    pics = Pictures(root, out_dir)
    items, bad = load_items(root)
    warnings = ["unreadable item %s" % b for b in bad]
    key = lambda it: (it.get("date", ""), it.get("id", ""))  # noqa: E731
    open_items = sorted([i for i in items if i.get("status") == "open"], key=key, reverse=True)
    fyi = sorted([i for i in items if i.get("status") == "fyi"], key=key, reverse=True)
    done = sorted([i for i in items if i.get("status") == "answered"],
                  key=lambda it: ((it.get("answer") or {}).get("date", ""), it.get("date", "")), reverse=True)
    qs = sorted(question_cards(root), key=lambda q: (q["date"], q["id"]), reverse=True)
    tasks = roadmap_cards(root)

    def section(title, anchor, blocks, empty):
        return '<h2 id="%s">%s</h2>\n%s' % (anchor, title, "\n".join(blocks) if blocks else
                                           '<div class="empty">%s</div>' % empty)

    n_dec = len(open_items) + len(qs) + len(tasks)
    body = [
        '<h2 id="decide">Needs a decision (%d)</h2>' % n_dec,
        "<h3>Pictures and designs to approve (%d)</h3>" % len(open_items),
        "\n".join(item_card(i, pics) for i in open_items) or '<div class="empty">Nothing right now.</div>',
        "<h3>Open questions (%d)</h3>" % len(qs),
        "\n".join(question_card(q) for q in qs) or '<div class="empty">No open questions.</div>',
        "<h3>Roadmap tasks that need you (%d)</h3>" % len(tasks),
        "\n".join(task_card(t) for t in tasks) or '<div class="empty">None.</div>',
        section("For your information (%d)" % len(fyi), "fyi", [item_card(i, pics) for i in fyi], "Nothing new."),
        section("Answered (%d)" % len(done), "answered", [item_card(i, pics) for i in done], "Nothing yet."),
        mark_section(root),
    ]
    pics.prune()
    warnings += ["picture missing (%s)" % m for m in pics.missing]
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Spirebound: waiting on Jay</title>
<style>%s</style></head><body>
<header><h1>Waiting on you</h1>
<p>%d to decide · %d for your information · built %s from the project's files. To answer, tell Claude the line under each item.</p></header>
<nav><a href="#decide">Decide (%d)</a><a href="#fyi">For info (%d)</a><a href="#answered">Answered (%d)</a></nav>
<main>
%s
</main>
<div id="zoom"><img alt=""></div>
<div id="zoombar"><button id="zout">−</button><button id="zin">+</button><button id="zclose">Close</button></div>
<script>%s</script>
</body></html>
""" % (CSS, n_dec, len(fyi), stamp, n_dec, len(fyi), len(done), "\n".join(body), JS)
    path = os.path.join(out_dir, "index.html")
    with open(path, "wb") as f:
        f.write(page.encode("utf-8"))
    if not quiet:
        print("Wrote %s: %d to decide (%d items, %d questions, %d tasks), %d for information, %d answered."
              % (os.path.relpath(path, root), n_dec, len(open_items), len(qs), len(tasks), len(fyi), len(done)))
        for w in warnings:
            print("warning: " + w)
    return path, warnings


# ---------------------------------------------------------------- serve

def tailscale_ip():
    try:
        return subprocess.check_output([TS_EXE, "ip", "-4"], text=True, timeout=10).split()[0]
    except (OSError, subprocess.SubprocessError, IndexError):
        return None


def make_handler(directory, key=None):
    prefix = "/k/%s" % key if key else None

    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=directory, **kw)

        def translate_path(self, path):
            if prefix:
                if not (path == prefix or path.startswith(prefix + "/")):
                    return os.path.join(directory, "__nothing_here__")
                path = path[len(prefix):] or "/"
            return super().translate_path(path)

        def list_directory(self, path):
            self.send_error(404)
            return None

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Robots-Tag", "noindex")
            super().end_headers()

        def log_message(self, fmt, *args):
            pass
    return H


def serve(root=REPO, tailscale=False, port=PORT):
    out_dir = os.path.join(root, OUT)
    build(root)
    servers = [http.server.ThreadingHTTPServer(("127.0.0.1", port), make_handler(out_dir))]
    print("The approvals page: http://127.0.0.1:%d/  (this PC only)" % port)
    if tailscale:
        ip = tailscale_ip()
        if not ip:
            print("Tailscale is not running here, so the page is on this PC only.")
        else:
            kp = os.path.join(out_dir, "key.txt")
            if os.path.exists(kp):
                key = open(kp, encoding="utf-8").read().strip()
            else:
                key = secrets.token_urlsafe(18)
                with open(kp, "w", encoding="utf-8") as f:
                    f.write(key + "\n")
            servers.append(http.server.ThreadingHTTPServer((ip, port), make_handler(out_dir, key)))
            print("On your phone (Tailscale on): http://%s:%d/k/%s/" % (ip, port, key))
            print("Only that secret address works; friends on your Tailscale see nothing at the plain address.")
    else:
        print("Not on Tailscale: friends share this PC through it. Use 'serve --tailscale' for a secret phone address.")
    print("Leave this window open. Ctrl+C stops it.")
    for s in servers[1:]:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        servers[0].serve_forever()
    except KeyboardInterrupt:
        pass


# ---------------------------------------------------------------- selftest

def selftest():
    base = tempfile.mkdtemp(prefix="spire_approvals_selftest_")
    ok_all = True

    def check(name, ok, detail=""):
        nonlocal ok_all
        ok_all &= bool(ok)
        print("%s  %s%s" % ("PASS" if ok else "FAIL", name, (" (%s)" % detail) if detail and not ok else ""))

    try:
        root = cr._sample(os.path.join(base, "repo"))
        picdir = os.path.join(root, ".local", "review")
        os.makedirs(picdir)
        gif = (b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x00\x00\x00\x00\x00,"
               b"\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")
        for n in ("old.gif", "new.gif"):
            with open(os.path.join(picdir, n), "wb") as f:
                f.write(gif)
        add_item(root, "A walk to approve", "art", ask="Is it good?", recommend="Yes.",
                 old=[".local/review/old.gif"], new=[".local/review/new.gif"], item_id="test-walk", date="2026-12-06")
        add_item(root, "A map with a lost picture", "map", pictures=[".local/review/gone.png"], fyi=True,
                 item_id="test-map", date="2026-12-05")
        out = os.path.join(root, ".local", "approvals")
        path, warns = build(root, out, quiet=True)
        page = open(path, encoding="utf-8").read()
        check("the page builds", os.path.exists(path))
        check("old and new pictures are copied", os.path.exists(os.path.join(out, "img", "test-walk-1.gif"))
              and os.path.exists(os.path.join(out, "img", "test-walk-2.gif")))
        check("old beside new", 'class="pair"' in page)
        check("a missing picture is reported, not a crash",
              any("gone.png" in w for w in warns) and "Picture missing" in page)
        check("open questions are on the page", "Q3. Something still open" in page and "Q4." in page)
        check("roadmap tasks for Jay are on the page", "A2" in page and "Jay plays it" in page)
        check("each item says how to answer", "approve test-walk" in page and "Q3: yes" in page)
        check("phone width", 'name="viewport"' in page and "max-width:640px" in page)

        answer_item(root, "test-walk", "looks good", date="2026-12-07")
        it = json.load(open(os.path.join(root, ITEMS, "test-walk.json"), encoding="utf-8"))
        check("an item answer is recorded", it["status"] == "answered" and it["answer"]["words"] == "looks good")
        _, _ = build(root, out, quiet=True)
        check("an answered item moves to Answered", 'Your answer (2026-12-07)' in open(path, encoding="utf-8").read())

        answer_question(root, "Q3", "yes", date="2026-12-07")
        answer_question(root, "Q4", "fine, go ahead", date="2026-12-07")
        text, _ = cr.read(root, cr.QUESTIONS)
        qs = {q["id"]: q for q in cr.parse_questions(text)}
        check("answered questions move to the answered list",
              qs["Q3"]["section"].lower().startswith("answered") and qs["Q4"]["section"].lower().startswith("answered"))
        check("Jay's words are written in", "- **Jay's answer (2026-12-07):** \"yes\"" in text
              and "\"fine, go ahead\"" in text)
        errors = [f for f in cr.run_checks(root) if f[0] == "error"]
        check("check_records stays at 0 errors", not errors, "; ".join(m for _, _, m in errors))
        check("the file keeps its Windows line ends",
              b"\r\n" in open(os.path.join(root, cr.QUESTIONS), "rb").read())
        try:
            answer_question(root, "Q3", "again")
            check("answering an answered question is refused", False)
        except KeyError:
            check("answering an answered question is refused", True)

        pub = os.path.join(root, "website", "public", "img")
        os.makedirs(pub)
        os.makedirs(os.path.join(root, ".local", "artref"))
        refs = [os.path.join(root, ".local", "artref", "ground.png"), os.path.join(picdir, "ref_knight.png")]
        for r in refs:
            with open(r, "wb") as f:
                f.write(gif)
        refused = 0
        for r in refs:
            try:
                safe_copy(r, os.path.join(pub, os.path.basename(r)))
            except PermissionError:
                refused += 1
        check("reference art can never be written into website/public/",
              refused == 2 and not os.listdir(pub))
        try:
            build(root, os.path.join(root, "website", "public", "approvals"), quiet=True)
            check("the page refuses to build into website/public/", False)
        except PermissionError:
            check("the page refuses to build into website/public/", True)
    finally:
        shutil.rmtree(base, ignore_errors=True)
    print("ALL PASS" if ok_all else "SOME FAILED")
    return 0 if ok_all else 1


# ---------------------------------------------------------------- main

def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="The approvals page: everything waiting on Jay.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build", help="write .local/approvals/index.html")
    a = sub.add_parser("add", help="add an approvals item")
    a.add_argument("--title", required=True)
    a.add_argument("--kind", required=True, choices=KINDS)
    a.add_argument("--ask", default="")
    a.add_argument("--recommend", default="")
    a.add_argument("--old", action="append", default=[], help="old picture (repeat; shown beside --new)")
    a.add_argument("--new", action="append", default=[], help="new picture (repeat)")
    a.add_argument("--picture", action="append", default=[], help="any other picture (repeat)")
    a.add_argument("--fyi", action="store_true", help="for information only, nothing to decide")
    a.add_argument("--id")
    a.add_argument("--date")
    a.add_argument("--answered", metavar="WORDS", help="record it as already answered with Jay's words")
    a.add_argument("--answer-date")
    n = sub.add_parser("answer", help="record Jay's answer to an item or a question (Q123)")
    n.add_argument("id")
    n.add_argument("words")
    n.add_argument("--date")
    s = sub.add_parser("serve", help="serve the page on port %d" % PORT)
    s.add_argument("--tailscale", action="store_true", help="also on the Tailscale address, under a secret path")
    s.add_argument("--port", type=int, default=PORT)
    sub.add_parser("selftest")
    o = ap.parse_args(argv)
    if o.cmd == "build":
        build()
    elif o.cmd == "add":
        it = add_item(REPO, o.title, o.kind, o.ask, o.recommend, o.old, o.new, o.picture, o.fyi, o.id, o.date,
                      o.answered, o.answer_date)
        print("Added %s (%s). Rebuild with: python tools/approvals.py build" % (it["id"], ITEMS))
        missing = [p for p in it["old"] + it["new"] + it["pictures"]
                   if not os.path.isfile(p if os.path.isabs(p) else os.path.join(REPO, p))]
        for p in missing:
            print("warning: picture not found yet: %s" % p)
    elif o.cmd == "answer":
        if re.match(r"^Q\d+[a-z]?$", o.id, re.I):
            qid = answer_question(REPO, o.id, o.words, o.date)
            print("Recorded Jay's answer to %s in QUESTIONS.md and moved it to Answered." % qid)
        else:
            answer_item(REPO, o.id, o.words, o.date)
            print("Recorded Jay's answer to %s." % o.id)
        build()
    elif o.cmd == "serve":
        serve(tailscale=o.tailscale, port=o.port)
    elif o.cmd == "selftest":
        return selftest()
    return 0


if __name__ == "__main__":
    sys.exit(main())
