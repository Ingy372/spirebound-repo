"""Checks for the Pilot raid players (FW4 rerun, 2026-12-22).

  python tools/raid_check.py lane          the client's charge lane (autopilot.lua, chargeLane block) must be the
                                           server's F2.wideLane tile for tile; a planted copy of the old guess (the
                                           straight line through the target) must be caught
  python tools/raid_check.py logs [since]  counts the three faults of the first ten-Pilot Aurochs raid in each raid
                                           client's log: spells cast with no target (and how many re-attacks
                                           followed), charge hits on a Pilot that the charge was not aimed at, and
                                           hits from 1 tile on the ranged Pilots, and the
                                           casters' mana shields cast and hits taken on mana
  python tools/raid_check.py selftest      the lane check and the ring timing check (the client's quake-ring
                                           steps against F2.quakeRings), each real and planted

The lane check runs the two Lua pieces in WSL's Lua 5.1 (no game needed).
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLIENT = ROOT / "client/modules/game_autopilot/autopilot.lua"
BOSSES = ROOT / "server/data-spirebound/scripts/spirebound/bosses_floor2.lua"

OLD_GUESS = """local function inChargeLane(bp, tp, p, len)
    local vx, vy = tp.x - bp.x, tp.y - bp.y
    local l = math.max(1, math.sqrt(vx * vx + vy * vy))
    local px, py = p.x - bp.x, p.y - bp.y
    local along = (px * vx + py * vy) / l
    return along > -1 and math.abs(px * vy - py * vx) / l <= 1.5
end
"""


def server_lane_src() -> str:
    t = BOSSES.read_text(encoding="utf-8")
    a = t.index("local function step(from, to)")
    b = t.index("return all, middle", a)
    b = t.index("end", b) + 3
    return t[a:b]


def client_lane_src(planted=False) -> str:
    t = CLIENT.read_text(encoding="utf-8")
    a = t.index("-- BEGIN chargeLane")
    b = t.index("-- END chargeLane")
    src = t[a:b]
    if planted:
        src = re.sub(r"local function inChargeLane.*?\nend\n", lambda m: OLD_GUESS, src, flags=re.S)
    return src


def lane_check(planted=False) -> bool:
    lua = f"""
Position = function(x, y, z) return {{ x = x, y = y, z = z }} end
F2 = {{}}
{server_lane_src()}
{client_lane_src(planted)}
math.randomseed(7)
local open = function() return true end
local bad, cases = 0, 0
for n = 1, 400 do
    local bp = {{ x = 100, y = 100, z = 7 }}
    local tp = {{ x = 100 + math.random(-9, 9), y = 100 + math.random(-9, 9), z = 7 }}
    local all = F2.wideLane(bp, tp, 14, open)
    local set = {{}}
    for _, p in ipairs(all) do set[p.x .. ':' .. p.y] = true end
    for x = 84, 116 do
        for y = 84, 116 do
            local p = {{ x = x, y = y, z = 7 }}
            cases = cases + 1
            if (set[x .. ':' .. y] == true) ~= inChargeLane(bp, tp, p, 14) then bad = bad + 1 end
        end
    end
end
print(cases .. ' ' .. bad)
"""
    with tempfile.NamedTemporaryFile("w", suffix=".lua", delete=False, dir=ROOT / ".local", encoding="utf-8",
                                     newline="\n") as f:
        f.write(lua)
        path = f.name
    try:
        wpath = "/mnt/" + path[0].lower() + path[2:].replace("\\", "/")
        env = dict(os.environ, MSYS_NO_PATHCONV="1")
        out = subprocess.run(["wsl", "-e", "lua5.1", wpath], capture_output=True, text=True, env=env, timeout=120)
    finally:
        os.unlink(path)
    if out.returncode != 0:
        print("raid lane check: Lua failed:", out.stderr.strip()[:400])
        return False
    cases, bad = map(int, out.stdout.split())
    print(f"raid lane check{' (planted old guess)' if planted else ''}: {cases} tiles, {bad} differ from the server's lane")
    return bad == 0


def ring_check(client_text=None) -> bool:
    """The client's ring timing (RING_GAP, RING_WARN) must be the server's: F2.quakeRings lays ring r after
    (r - 1) * <gap> ms and each lands after F2.WARN_MS (rings hit for less than SpireBoss.LETHAL_HIT, so the floor's
    1 s minimum is the warning)."""
    srv = BOSSES.read_text(encoding="utf-8")
    cli = client_text if client_text is not None else CLIENT.read_text(encoding="utf-8")
    q = srv[srv.index("function F2.quakeRings"):]
    q = q[:q.index("\nend")]
    gap = int(re.search(r"end, \(r - 1\) \* (\d+)\)", q).group(1)) / 1000
    warn = int(re.search(r"F2\.WARN_MS = (\d+)", srv).group(1)) / 1000
    m = re.search(r"local RING_GAP, RING_WARN = ([\d.]+), ([\d.]+)", cli)
    ok = bool(m) and abs(float(m.group(1)) - gap) < 1e-6 and abs(float(m.group(2)) - warn) < 1e-6
    print(f"raid ring check: server gap {gap} s, warning {warn} s; client "
          f"{(m.group(1) + ' s, ' + m.group(2) + ' s') if m else 'none'}: {'same' if ok else 'DIFFERENT'}")
    return ok


def logdir() -> Path:
    if os.environ.get("SPIRE_CLIENT_SET"):              # the raid test server's own client (tools/raid_server.sh)
        base = Path(os.environ.get("APPDATA", "")) / "otcr" / f"otclient_{os.environ['SPIRE_CLIENT_SET']}"
        for f in base.rglob("autopilot_log_tank.txt"):
            return f.parent
    for f in (Path(os.environ.get("APPDATA", "")) / "otcr").rglob("autopilot_log_tank.txt"):
        if "_f2w" not in str(f) and "_night" not in str(f):
            return f.parent
    return Path(os.environ.get("APPDATA", "")) / "otcr" / "otclient" / "otclient"


RAID = ["tank", "rng", "scout", "sage", "heal", "bulw", "arch", "seer", "magus", "mend"]


def logs(since=0.0, d=None):
    d = Path(d) if d else logdir()
    total = {"notarget": 0, "retarget": 0, "casts": 0, "offaim": 0, "close": 0, "shield": 0, "manahit": 0}
    for tag in RAID:
        f = d / f"autopilot_log_{tag}.txt"
        if not f.exists():
            continue
        me = None
        c = dict.fromkeys(total, 0)
        aimed = None  # (time, name) of the last charge yell
        for ln in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\s*([\d.]+)\s+(.*)", ln)
            if not m or float(m.group(1)) < since:
                continue
            t, text = float(m.group(1)), m.group(2)
            mm = re.search(r'autopilot run "claude_play_(\w+)"', text)
            if "lowers its crown at" in text:
                aimed = (t, re.search(r"lowers its crown at (.+?)!", text).group(1))
            if text.startswith("mana shield:"):
                c["shield"] += 1
            if re.search(r"You lose \d+ mana .*crowned aurochs", text):
                c["manahit"] += 1
            if "You need a target" in text:
                c["notarget"] += 1
            if "attacking" in text and "again" in text and "target dropped" in text:
                c["retarget"] += 1
            if re.search(r"^(cast|heal spell|buff|mana shield|party heal|heal Pilot)", text):
                c["casts"] += 1
            hit = re.search(r"You lose (\d+) hitpoints due to an attack by the crowned aurochs\. \(from (\d+) tiles\)", text)
            if hit:
                if int(hit.group(2)) <= 1 and tag != "tank":
                    c["close"] += 1
                if aimed and 0.8 <= t - aimed[0] <= 2.5 and int(hit.group(1)) >= 300:
                    c["offaim"] += 1
        for k in total:
            total[k] += c[k]
        print(f"{tag:6} casts {c['casts']:4}  no target {c['notarget']:3}  attacked again {c['retarget']:3}  "
              f"big hits just after a charge yell {c['offaim']:3}  hits from 1 tile (not the tank) {c['close']:3}  "
              f"shields cast {c['shield']:3}  hits taken on mana {c['manahit']:3}")
    print(f"ALL    casts {total['casts']:4}  no target {total['notarget']:3}  attacked again {total['retarget']:3}  "
          f"big hits just after a charge yell {total['offaim']:3}  hits from 1 tile (not the tank) {total['close']:3}  "
          f"shields cast {total['shield']:3}  hits taken on mana {total['manahit']:3}")
    return total


def main(argv):
    cmd = argv[0] if argv else "selftest"
    if cmd == "lane":
        sys.exit(0 if lane_check() else 1)
    if cmd == "logs":
        logs(float(argv[1]) if len(argv) > 1 else 0.0, argv[2] if len(argv) > 2 else None)
        return
    if cmd == "selftest":
        ok = lane_check() and ring_check()
        if ring_check(CLIENT.read_text(encoding="utf-8").replace("RING_GAP, RING_WARN = 0.7, 1.0", "RING_GAP, RING_WARN = 0.7, 0.6")):
            print("raid ring check: the planted wrong warning was MISSED")
            ok = False
        if lane_check(planted=True):
            print("raid lane check: the planted old guess was MISSED")
            ok = False
        else:
            print("raid lane check: the planted old guess was caught")
        print("raid check selftest:", "PASS" if ok else "FAIL")
        sys.exit(0 if ok else 1)
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
