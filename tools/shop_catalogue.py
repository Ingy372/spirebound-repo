#!/usr/bin/env python3
"""SH7: the Spire Shop's catalogue for the website, read from the shop's own list (lib/spirebound/shop.lua run by Lua).

    python tools/shop_catalogue.py            # data/shop_catalogue.json, and the page to look at: .local/shop_site/shop.html
    python tools/shop_catalogue.py --check    # fails if the JSON is out of date or the page misses an item

The page is not on the website while the shop is shut (SpireShop.ENABLED = false): tools/gen_site.py adds it, and its
menu line, only when the JSON says "enabled". A picture is shown once website/public/img/shop/<item id>.png exists:
only our own art goes there (Q165: nothing drawn on Tibia's frames is sold), so until then a tile says it is coming.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "shop_catalogue.json"
LUA = r'''
dofile("server/data-spirebound/lib/spirebound/shop.lua")
local S = SpireShop
local function q(v)
  if type(v) ~= "string" then return tostring(v) end
  return '"' .. v:gsub('[%c"\\]', function(c) return string.format("\\u%04x", c:byte()) end) .. '"'
end
local cats = {}
for _, c in ipairs(S.CATEGORIES) do
  local rows = {}
  for _, e in ipairs(S.catalog) do
    if S.categoryOf(e) == c and S.inWindow(e, 1) then
      local r = { '"id":' .. q(e.id), '"name":' .. q(e.name), '"kind":' .. q(e.kind), '"line":' .. q(S.label(e)) }
      for _, k in ipairs({ "price", "look", "addon1", "addon2", "tier", "at", "limit", "floor", "set" }) do
        if e[k] ~= nil then r[#r + 1] = q(k) .. ":" .. q(e[k]) end
      end
      if e.launch then r[#r + 1] = '"launch":true' end
      if e.pieces then
        local p = {}
        for _, x in ipairs(e.pieces) do p[#p + 1] = '{"count":' .. x.count .. ',"name":' .. q(S.get(x.id).name) .. '}' end
        r[#r + 1] = '"pieces":[' .. table.concat(p, ",") .. ']'
      end
      rows[#rows + 1] = "{" .. table.concat(r, ",") .. "}"
    end
  end
  cats[#cats + 1] = '{"id":' .. q(c.id) .. ',"name":' .. q(c.name) .. ',"items":[' .. table.concat(rows, ",") .. ']}'
end
local packs = {}
for _, p in ipairs(S.PACKS) do
  packs[#packs + 1] = string.format('{"name":%s,"dollars":%d,"coins":%d}', q(p.name), p.dollars, p.coins)
end
print('{"enabled":' .. tostring(S.ENABLED == true) .. ',"packs":[' .. table.concat(packs, ",") .. '],"categories":[' .. table.concat(cats, ",") .. ']}')
'''


def read_shop() -> dict:
    """Run the shop's Lua (Lua 5.1: here on Linux, through WSL on Jay's PC) and return its list."""
    cmd = ["lua5.1", "-"] if sys.platform != "win32" else ["wsl", "-e", "lua5.1", "-"]
    r = subprocess.run(cmd, input=LUA.encode(), cwd=ROOT, capture_output=True, timeout=60)
    if r.returncode:
        sys.exit("shop_catalogue: " + r.stderr.decode(errors="replace"))
    return json.loads(r.stdout.decode("utf-8"))


def main() -> int:
    d = read_shop()
    text = json.dumps(d, indent=1, ensure_ascii=False) + "\n"
    n = sum(len(c["items"]) for c in d["categories"])
    if "--check" in sys.argv:
        import gen_site as G
        page, bad = G.shop(d), []
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            bad.append("data/shop_catalogue.json is out of date: run python tools/shop_catalogue.py")
        bad += [f"not on the page: {i['id']}" for c in d["categories"] for i in c["items"] if f'id="{i["id"]}"' not in page]
        print(f"shop_catalogue: {n} items, {len(bad)} problems")
        for b in bad:
            print("  " + b)
        return bool(bad)
    OUT.write_bytes(text.encode("utf-8"))
    import gen_site as G
    out = ROOT / ".local" / "shop_site"
    G.build(out, with_shop=True)
    print(f"shop_catalogue: {n} items in {OUT.name}; the page to look at is {out / 'shop.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
