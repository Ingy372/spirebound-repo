#!/usr/bin/env python3
"""The wiki as a plain static site for Jay's friends (2026-12-22): every page of website/public (the website and the
wiki) copied into .local/wiki_site/, ready to open from any folder or to put on a free static host. Nothing is
uploaded: hosting waits for Jay's yes.

What changes in the copy:
  * Search works with no server: the search list is also written as a script (wiki/data/search_data.js) that every
    page loads before wiki/search.js, so the box works from a folder on disk (file://), where a browser refuses to
    fetch a file.
  * "Ask the Arbiter" is left out: in its place a line says it works once you are connected to the game.
  * Tibia's own pictures are never published: every picture that is not our own art (the borrowed creature looks
    wiki/img/c*.png, and every Tibia item picture wiki/img/i*.png) becomes a plain tile with the thing's name (an SVG
    file written by this tool). Our own art is copied as it is: website/public/img/ (our creatures, NPCs and class
    outfits) and the item icons drawn by us (pixel-identical to an art/output/<name>/icon.png).
  * Links to the live pages (the Day's Ledger, the Arbiter's calendar and rules, written by the game server) go to a
    page saying they open with the game.
  * PICTURES.txt lists every picture and its origin; the publish check (tools/wiki_publish_check.py) runs at the end.

    python tools/wiki_export.py              # write .local/wiki_site/ and run the publish check
    python tools/wiki_export.py --out DIR    # somewhere else (a folder under .local/ is recommended)
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "website" / "public"
OUT = ROOT / ".local" / "wiki_site"
sys.path.insert(0, str(ROOT / "tools"))

LIVE = ("days-ledger.html", "arbiter-calendar.html", "arbiter-rules.html")
ASK_NOTE = "Ask the Arbiter, the wiki's helper, answers questions once you are connected to the game."
LIVE_NOTE = ("This page is written by the game server from what happens in the tower each day. It opens on the "
             "website once the game is running.")


def own_icon_hashes() -> set:
    """Pixel-identical copies of our own item icons are ours (art/output/<name>/icon.png)."""
    return {hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / "art" / "output").glob("*/icon.png")}


def house_set_files() -> set:
    """The house set pictures the wiki cut from our own sheets (gen_wiki.house_set_picture): ours when they match pixel
    for pixel what the sheets give now."""
    import io
    sys.path.insert(0, str(ROOT / "tools"))
    import gen_wiki
    out = set()
    folder = ROOT / "website" / "public" / "wiki" / "img"
    for p in gen_wiki.house_set_pieces():
        f = folder / f"h{p['item']}.png"
        if f.exists():
            from PIL import Image
            if list(Image.open(f).convert("RGBA").getdata()) == list(gen_wiki.house_set_picture(p["sprite"]).getdata()):
                out.add(f.name)
    return out


def names_from_pages(src: Path) -> dict:
    """picture file -> the name of the thing it shows, read from the page whose portrait it is."""
    out = {}
    for page in (src / "wiki").glob("*.html"):
        text = page.read_text(encoding="utf-8", errors="replace")
        title = re.search(r'<div class="box-title">([^<]+)</div>', text)
        pic = re.search(r'<img class="portrait" src="wiki/img/([^"]+)"', text)
        if title and pic:
            out.setdefault(pic.group(1), html.unescape(title.group(1)).strip())
    # an icon next to a link in a table: the link's text names it
    for page in (src / "wiki").glob("*.html"):
        text = page.read_text(encoding="utf-8", errors="replace")
        for f, name in re.findall(r'src="wiki/img/([^"]+)"[^>]*>\s*(?:</[^>]+>\s*)*(?:<[^>]+>\s*)*<a [^>]*>([^<]+)</a>', text):
            out.setdefault(f, html.unescape(name).strip())
    return out


def tile_svg(name: str) -> str:
    """A plain tile with the name, for a picture we may not publish."""
    words, lines, cur = name.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > 11:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    lines = lines[:4] or ["?"]
    y0 = 32 - (len(lines) - 1) * 6
    text = "".join(f'<text x="32" y="{y0 + i * 12}" text-anchor="middle" dominant-baseline="middle">{html.escape(l)}</text>'
                   for i, l in enumerate(lines))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            f'<title>{html.escape(name)}</title><rect x="1" y="1" width="62" height="62" rx="6" fill="#2a2116" '
            'stroke="#7a6440" stroke-width="2"/><g font-family="Verdana,sans-serif" font-size="9" fill="#e9dcc0">'
            f'{text}</g></svg>')


def export(out: Path = OUT) -> dict:
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SRC, out, ignore=shutil.ignore_patterns("*.tmp", ".gitkeep"))
    # The wiki itself is rebuilt from today's game files into the copy (website/public/wiki is only as new as its
    # last commit, and the committed pages are left alone). Its pictures come from the last full build.
    import gen_wiki
    shutil.rmtree(out / "wiki")
    if (SRC / "wiki" / "img").is_dir():
        shutil.copytree(SRC / "wiki" / "img", out / "wiki" / "img")
    gen_wiki.build(out / "wiki")
    report = {"ours": [], "tibia": [], "pages": 0}
    # ---- pictures: ours stay, Tibia's become name tiles
    own = own_icon_hashes()
    house = house_set_files()
    names = names_from_pages(SRC)
    swap = {}
    for p in sorted((out / "wiki" / "img").glob("*.png")):
        rel = "wiki/img/" + p.name
        if p.name.startswith("i") and hashlib.sha256(p.read_bytes()).hexdigest() in own:
            report["ours"].append((rel, "our own item icon (art/output)"))
            continue
        if p.name.startswith("h") and p.name in house:
            report["ours"].append((rel, "our own house set piece (art/houseset)"))
            continue
        name = names.get(p.name) or ("a creature" if p.name.startswith("c") else "an item")
        svg = p.with_suffix(".svg")
        svg.write_bytes(tile_svg(name[:1].upper() + name[1:]).encode("utf-8"))
        p.unlink()
        swap[rel] = "wiki/img/" + svg.name
        report["tibia"].append((rel, "Tibia " + ("creature look" if p.name.startswith("c") else "item") + f": {name}"))
    for p in sorted((out / "img").glob("*")):
        report["ours"].append(("img/" + p.name, "our own art (website/public/img)"))
    # ---- search with no server, and no Ask the Arbiter box
    data = (out / "wiki" / "data" / "search.json").read_text(encoding="utf-8")
    (out / "wiki" / "data" / "search_data.js").write_bytes(("window.WIKI_SEARCH=" + data.strip() + ";\n").encode("utf-8"))
    js = (out / "wiki" / "search.js").read_text(encoding="utf-8")
    js = js.replace("function load(cb){ if(data)return cb();",
                    "function load(cb){ if(!data&&window.WIKI_SEARCH)data=window.WIKI_SEARCH; if(data)return cb();", 1)
    cut = js.find('// "Ask the Arbiter"')
    if cut < 0:
        raise SystemExit("wiki_export: search.js changed: the Ask the Arbiter part was not found")
    js = js[:cut] + ("// The exported copy (tools/wiki_export.py): Ask the Arbiter needs the game's service, so a line says so.\n"
                     "(function(){ var after=document.getElementById('wiki-results'); if(!after)return;\n"
                     "  var p=document.createElement('p'); p.className='ask-box resting'; p.textContent=%s;\n"
                     "  after.parentNode.insertBefore(p, after.nextSibling); })();\n") % json.dumps(ASK_NOTE)
    if "load(cb){ if(!data&&window.WIKI_SEARCH)" not in js:
        raise SystemExit("wiki_export: search.js changed: the search loader was not found")
    (out / "wiki" / "search.js").write_bytes(js.encode("utf-8"))
    # ---- the live pages: one note page in their place
    note = (out / "wiki" / "index.html").read_text(encoding="utf-8")
    m = re.search(r'(<main>.*?</main>)', note, re.S)
    live = note.replace(m.group(1), '<main><section class="box"><div class="box-title">Opens with the game</div>'
                        f'<div class="box-body"><p>{html.escape(LIVE_NOTE)}</p><p><a href="wiki/index.html">Back to the wiki</a>'
                        '</p></div></section></main>') if m else LIVE_NOTE
    live = re.sub(r"<title>[^<]*</title>", "<title>Opens with the game - Spirebound</title>", live)
    (out / "wiki" / "live.html").write_bytes(live.encode("utf-8"))
    # ---- every page: the swapped pictures, the search list script, the live links
    for page in sorted(out.rglob("*.html")):
        t = page.read_text(encoding="utf-8")
        for a, b in swap.items():
            t = t.replace(f'src="{a}"', f'src="{b}"')
        t = t.replace('<script src="wiki/search.js">', '<script src="wiki/data/search_data.js"></script><script src="wiki/search.js">')
        for lp in LIVE:
            t = re.sub(r'href="(?:wiki/)?%s"' % re.escape(lp), 'href="wiki/live.html"', t)
        if 'name="robots"' not in t:   # unlisted: search engines are asked not to list any page
            t = re.sub(r"(<head[^>]*>)", r'\1<meta name="robots" content="noindex, nofollow">', t, count=1)
        page.write_bytes(t.encode("utf-8"))
        report["pages"] += 1
    (out / "robots.txt").write_bytes(b"User-agent: *\nDisallow: /\n")
    # ---- the picture list
    lines = [f"Pictures in this copy, by origin ({len(report['ours'])} ours, {len(report['tibia'])} Tibia's own replaced by a name tile)", ""]
    lines += [f"ours   {a}   {b}" for a, b in report["ours"]]
    lines += [f"tibia  {a}   {b} -> replaced by {swap[a]}" for a, b in report["tibia"]]
    (out / "PICTURES.txt").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    report["bytes"] = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    report["files"] = sum(1 for p in out.rglob("*") if p.is_file())
    return report


def main():
    out = OUT
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
    if not (SRC / "wiki" / "index.html").exists():
        raise SystemExit("wiki_export: no wiki to export (run python tools/gen_wiki.py first)")
    r = export(out)
    print(f"wiki_export: {r['pages']} pages, {r['files']} files, {r['bytes'] / 1e6:.1f} MB in {out}")
    print(f"  pictures: {len(r['ours'])} our own art, {len(r['tibia'])} Tibia's own replaced by a name tile (PICTURES.txt)")
    import wiki_publish_check
    sys.exit(0 if wiki_publish_check.check(out) else 1)


if __name__ == "__main__":
    main()
