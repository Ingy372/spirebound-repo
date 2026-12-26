#!/usr/bin/env python3
"""The effect filmer (2026-12-23; Jay on the hand-drawn spell effects: "would honestly need to see a gif of it
happening in game to be able to judge better"): films a real game client while a character casts, and cuts a looping
GIF around the caster at exactly twice game size.

No session can watch a spell play, and a strip of frames on grey is not the game: the ground, the caster, the timing
and whatever else the spell throws all change how an effect reads. This films what a player would see.

  python art/workbench/fxcap.py client                           make .local/client_fx for the filming test server
  python art/workbench/fxcap.py size                             bring the open filming client's map to 64 pixels a tile
  python art/workbench/fxcap.py windows                          the open game clients (process id, title, size)
  python art/workbench/fxcap.py grab <pid> <out.png>             one picture of a client's window (works when covered)
  python art/workbench/fxcap.py film <pid> <name> --seconds 3 [--fps 30]   raw frames to .local/review/fx_hand/ingame/raw/<name>/
  python art/workbench/fxcap.py cut <name> [--tiles 5] [--at dx,dy] [--from ms --to ms]   raw frames -> <name>.gif
  python art/workbench/fxcap.py start V|R|A|M                    open the filming client as that class's test character, map at 2x
  python art/workbench/fxcap.py say "/pilot level 120" ...       test commands or speech, then what the game answered
  python art/workbench/fxcap.py shoot <shot> [<shot> ...]        film shots of art/workbench/fxcap_shots.json and cut their GIFs
  python art/workbench/fxcap.py stop                             close the filming client (and check it is gone)
  python art/workbench/fxcap.py strip [<name> ...]               six busy frames of a finished GIF side by side, to look at
  python art/workbench/fxcap.py page                             one page showing every GIF (index.html beside them)
  python art/workbench/fxcap.py selftest

The window is read with Windows' own PrintWindow, so a client behind other windows films the same as one in front; it
must not be minimised. Pictures show the client's own (stock) sprites and stay under .local/review/fx_hand/ingame/.
"""
from __future__ import annotations

import ctypes
import json
import sys
import time
from ctypes import wintypes
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / ".local" / "review" / "fx_hand" / "ingame"
RAW = OUT / "raw"

user32, gdi32 = ctypes.windll.user32, ctypes.windll.gdi32
user32.SetProcessDPIAware()


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
                ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD)]


def windows():
    """[(pid, hwnd, title, (w, h))] for every visible top-level window of an otclient.exe"""
    import subprocess
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq otclient.exe", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout
    pids = {int(l.split('","')[1]) for l in out.splitlines() if l.startswith('"otclient')}
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def each(hwnd, _):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value in pids and user32.IsWindowVisible(hwnd):
            r = wintypes.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(r))
            buf = ctypes.create_unicode_buffer(200)
            user32.GetWindowTextW(hwnd, buf, 200)
            if r.right > 200 and r.bottom > 200:
                found.append((pid.value, hwnd, buf.value, (r.right, r.bottom)))
        return True

    user32.EnumWindows(each, 0)
    return found


def window_of(pid: int):
    for p, hwnd, _, _ in windows():
        if p == pid:
            return hwnd
    raise SystemExit(f"fxcap: no game client window for process {pid} (python art/workbench/fxcap.py windows)")


class Grabber:
    """Reads one window's inside again and again (PrintWindow, client area only, drawn content included)."""

    def __init__(self, hwnd):
        self.hwnd = hwnd
        r = wintypes.RECT()
        user32.GetClientRect(hwnd, ctypes.byref(r))
        self.w, self.h = r.right, r.bottom
        self.wdc = user32.GetDC(hwnd)
        self.mdc = gdi32.CreateCompatibleDC(self.wdc)
        self.bmp = gdi32.CreateCompatibleBitmap(self.wdc, self.w, self.h)
        gdi32.SelectObject(self.mdc, self.bmp)
        self.bi = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), self.w, -self.h, 1, 32, 0, 0, 0, 0, 0, 0)
        self.buf = ctypes.create_string_buffer(self.w * self.h * 4)

    def grab(self) -> np.ndarray:
        user32.PrintWindow(self.hwnd, self.mdc, 1 | 2)          # client area only, and what the game itself drew
        gdi32.GetDIBits(self.mdc, self.bmp, 0, self.h, self.buf, ctypes.byref(self.bi), 0)
        a = np.frombuffer(self.buf, np.uint8).reshape(self.h, self.w, 4)
        return a[..., [2, 1, 0]].copy()

    def close(self):
        gdi32.DeleteObject(self.bmp)
        gdi32.DeleteDC(self.mdc)
        user32.ReleaseDC(self.hwnd, self.wdc)



def film(pid: int, seconds: float, fps: float = 40, box=None, stop=None):
    """[(ms since the start, picture)] of a client's window (or of box = (x0, y0, x1, y1) inside it), as fast as fps
    allows, for `seconds` or until stop() says so."""
    g = Grabber(window_of(pid))
    frames, t0, step = [], time.perf_counter(), 1.0 / fps
    film.started = time.time()                          # the wall clock at ms 0 (to place the cast in the film)
    try:
        while True:
            t = time.perf_counter()
            if t - t0 > seconds or (stop and stop()):
                break
            im = g.grab()
            if im.min() > 250 or im.max() < 5:           # Windows now and then hands back an empty picture: not a frame
                continue
            frames.append((int(1000 * (t - t0)), im if box is None else im[box[1]:box[3], box[0]:box[2]].copy()))
            wait = step - (time.perf_counter() - t)
            if wait > 0:
                time.sleep(wait)
    finally:
        g.close()
    return frames


def save_raw(name: str, frames, note=None):
    d = RAW / name
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.png"):
        old.unlink()
    for ms, im in frames:
        Image.fromarray(im).save(d / f"{ms:06d}.png", compress_level=1)
    (d / "note.json").write_text(json.dumps(note or {}, indent=1))
    return d


def load_raw(name: str):
    d = RAW / name
    fs = sorted(f for f in d.glob("*.png") if f.stem.isdigit())
    if not fs:
        raise SystemExit(f"fxcap: nothing filmed under {d}")
    note = json.loads((d / "note.json").read_text()) if (d / "note.json").exists() else {}
    return [(int(f.stem), np.asarray(Image.open(f).convert("RGB"))) for f in fs], note


def crop_box(view: dict, tiles=(7, 5), at=(0, 0)):
    """The window box of tiles[0] x tiles[1] tiles centred on the caster's tile moved by `at` tiles (odd sizes)."""
    t = view["tile"]
    size = t["x1"] - t["x0"] + 1
    cx, cy = t["x0"] + at[0] * size, t["y0"] + at[1] * size
    return (cx - (tiles[0] // 2) * size, cy - (tiles[1] // 2) * size,
            cx + (tiles[0] // 2 + 1) * size, cy + (tiles[1] // 2 + 1) * size)


def first_change(frames, floor=0.004):
    """Index of the first frame that differs from the one before it over more than `floor` of the picture
    (a spell starting); 0 if none does."""
    for i in range(1, len(frames)):
        d = (np.abs(frames[i][1].astype(np.int16) - frames[i - 1][1].astype(np.int16)).max(axis=2) > 24).mean()
        if d > floor:
            return i
    return 0


def moving(frames):
    """For each frame, the share of the picture that differs from the frame before."""
    out = [0.0]
    for i in range(1, len(frames)):
        out.append(float((np.abs(frames[i][1].astype(np.int16) - frames[i - 1][1].astype(np.int16)).max(axis=2) > 24).mean()))
    return out


def gif(frames, path: Path, hold_ms=500):
    """A looping GIF from [(ms, picture)]: each frame shown for as long as it was on screen (GIF counts in 10 ms
    steps and browsers slow anything under 20 ms), frames the same as the one before folded into it, the last held."""
    kept = []
    for ms, im in frames:
        if kept and np.array_equal(kept[-1][1], im):
            continue
        kept.append((ms, im))
    end = frames[-1][0] + (frames[-1][0] - frames[-2][0] if len(frames) > 1 else 30)
    durs = [max(20, int(round((b[0] - a[0]) / 10.0)) * 10) for a, b in zip(kept, kept[1:])]
    durs.append(max(20, int(round((end - kept[-1][0]) / 10.0)) * 10) + hold_ms)
    # one palette for the whole GIF (chosen from frames spread over it), so each frame stores only what changed from
    # the one before: per-frame palettes made a 1.5-second GIF weigh 10 MB
    # the palette is chosen half from the still scene and half from the pixels that change (the effect itself):
    # chosen from whole frames, a small effect's blues lost their places to the grass and came out white
    base = kept[0][1]
    moved = [im[(np.abs(im.astype(int) - base.astype(int)).max(axis=2) > 24)] for _, im in kept[1:]]
    moved = np.concatenate(moved) if moved else np.zeros((0, 3), np.uint8)
    still = base.reshape(-1, 3)[::3]
    if len(moved):
        moved = np.tile(moved, (max(1, len(still) // len(moved)), 1))
    sample = np.concatenate([still, moved]).astype(np.uint8)[None, :, :]
    pal = Image.fromarray(sample).quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pics = [Image.fromarray(im).quantize(palette=pal, dither=Image.Dither.NONE) for _, im in kept]
    path.parent.mkdir(parents=True, exist_ok=True)
    pics[0].save(path, save_all=True, append_images=pics[1:], duration=durs, loop=0, optimize=False, disposal=1)
    return len(kept), sum(durs)


def contact(frames, path: Path, every=1, across=10, scale=0.5):
    """Every filmed frame side by side with its time, to pick a cut from by eye."""
    from PIL import ImageDraw
    fs = frames[::every]
    h, w = fs[0][1].shape[:2]
    tw, th = int(w * scale), int(h * scale)
    rows = (len(fs) + across - 1) // across
    sheet = Image.new("RGB", (across * (tw + 2), rows * (th + 12)), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, (ms, im) in enumerate(fs):
        x, y = (i % across) * (tw + 2), (i // across) * (th + 12)
        sheet.paste(Image.fromarray(im).resize((tw, th), Image.NEAREST), (x, y + 11))
        d.text((x + 1, y), f"{ms}", fill=(230, 230, 230))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def cut(name: str, start=None, end=None, lead=120, length=None, out=None, hold=500):
    """Raw frames -> <name>.gif: from `lead` ms before the spell first shows (or start) for `length` ms (or to end)."""
    frames, note = load_raw(name)
    if start is None and note.get("cast_ms") is not None:
        start = max(0, note["cast_ms"] - 250)           # filmed with the cast's own moment written down
    if start is None:
        i = first_change(frames)
        start = max(0, frames[i][0] - lead)
    if end is None:
        end = start + (length or note.get("length") or 2000)
    part = [(ms - start, im) for ms, im in frames if start <= ms <= end]
    if len(part) < 3:
        raise SystemExit(f"fxcap: {name}: only {len(part)} frame(s) between {start} and {end} ms")
    path = OUT / f"{out or name}.gif"
    n, total = gif(part, path, hold)
    contact(part, RAW / name / "cut.png", across=12)
    print(f"{path}: {n} frames, {total} ms a loop, {part[0][1].shape[1]}x{part[0][1].shape[0]} (cut {start} to {end} ms; "
          f"frames to check by eye: {RAW / name / 'cut.png'})")
    return path


def strip(name: str, n=6, most=2000):
    """n frames of a finished GIF side by side (the ones where most is happening kept), to look at as Jay will see
    them but standing still; written to raw/<name>/strip.png."""
    g = Image.open(OUT / f"{name}.gif")
    frames = []
    for k in range(g.n_frames):
        g.seek(k)
        frames.append(np.asarray(g.convert("RGB")))
    g.close()
    still = frames[0].astype(np.int16)
    busy = [float((np.abs(f.astype(np.int16) - still).max(axis=2) > 24).mean()) for f in frames]
    live = [i for i, b in enumerate(busy) if b > 0.001] or list(range(len(frames)))
    pick = [live[int(round(k * (len(live) - 1) / max(1, n - 1)))] for k in range(n)]
    h, w = frames[0].shape[:2]
    sheet = Image.new("RGB", (n * (w + 4), h), (30, 30, 30))
    for k, i in enumerate(pick):
        sheet.paste(Image.fromarray(frames[i]), (k * (w + 4), 0))
    if sheet.width > most:
        sheet = sheet.resize((most, int(sheet.height * most / sheet.width)), Image.LANCZOS)
    path = RAW / name / "strip.png"
    sheet.save(path)
    return path


def page():
    """index.html beside the GIFs: every one with its name and what it shows (from its note)."""
    import html
    rows = []
    for g in sorted(OUT.glob("*.gif")):
        note = {}
        nf = RAW / g.stem / "note.json"
        if nf.exists():
            note = json.loads(nf.read_text())
        rows.append((note.get("order", 999), g.name, note.get("title", g.stem), note.get("says", "")))
    rows.sort()
    cells = "\n".join(
        f'<figure><img src="{html.escape(f)}" alt=""><figcaption><b>{html.escape(t)}</b><br>{html.escape(s)}</figcaption></figure>'
        for _, f, t, s in rows)
    (OUT / "index.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>Spell effects in the game</title>
<style>body{{background:#2b2b2b;color:#ddd;font:14px/1.4 sans-serif;margin:20px}}
h1{{font-size:20px}} .all{{display:flex;flex-wrap:wrap;gap:18px}}
figure{{margin:0;background:#1d1d1d;padding:8px;border-radius:6px;max-width:460px}}
img{{image-rendering:pixelated;display:block}} figcaption{{margin-top:6px}}</style>
<h1>The hand-drawn spell effects, filmed in the game (twice game size, looping)</h1>
<p>Each picture is a real cast in a real game client on a test copy of the server. {len(rows)} shown.</p>
<div class="all">
{cells}
</div>
""", encoding="utf-8")
    print(OUT / "index.html", f"({len(rows)} GIFs)")


CLIENT = ROOT / ".local" / "client_fx"
LOGIN_PORT, GAME_PORT = 8981, 8172                      # the filming test copy (/root/sbfx); "fx" in tools/autopilot.py


def make_client() -> Path:
    """.local/client_fx: a copy of the test client pointed at the filming test server, with its own settings folder
    (%APPDATA%/otcr/otclient_fx) and today's modules. Run the pilot with SPIRE_CLIENT_SET=fx set."""
    import shutil
    src = ROOT / ".local" / "client"
    if not CLIENT.exists():
        shutil.copytree(src, CLIENT, ignore=shutil.ignore_patterns("*.pdb", "*.ilk", "*.log", "run.json"))
    else:                                               # today's game files (the effects just installed among them)
        for sub in ("data", "mods"):
            if (src / sub).exists():
                shutil.copytree(src / sub, CLIENT / sub, dirs_exist_ok=True)
    init = CLIENT / "init.lua"
    t = (src / "init.lua").read_text(encoding="utf-8")
    t = t.replace('["127.0.0.1"] = { port = 8080,', f'["127.0.0.1"] = {{ port = {LOGIN_PORT},')
    t = t.replace('g_app.setCompactName("otclient");', 'g_app.setCompactName("otclient_fx");')
    if f"port = {LOGIN_PORT}" not in t or "otclient_fx" not in t:
        raise SystemExit("fxcap: could not point the filming client at its test server (init.lua changed?)")
    init.write_text(t, encoding="utf-8")
    shutil.copytree(ROOT / "client" / "modules", CLIENT / "modules", dirs_exist_ok=True)
    # today's effect and missile pack into this copy: the test client it was copied from may be a pack behind (on
    # 2026-12-23 it had no missile 101, so the long arrow was wiped at every refresh and never showed in a film)
    import subprocess
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "install_effects.py"), "client", str(CLIENT)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("fxcap: could not install the effect pack in the filming client:\n" + (r.stdout + r.stderr)[-600:])
    return CLIENT


def view_file():
    import os
    base = Path(os.environ.get("APPDATA", "")) / "otcr" / "otclient_fx"
    fs = list(base.rglob("fxcap_view.json")) if base.exists() else []
    return max(fs, key=lambda f: f.stat().st_mtime) if fs else None


def read_view(fresh=3.0, wait=20.0):
    """What the client's helper last wrote (where the caster's tile is drawn), no older than `fresh` seconds."""
    end = time.time() + wait
    while time.time() < end:
        f = view_file()
        if f and time.time() - f.stat().st_mtime < fresh:
            try:
                return json.loads(f.read_text())
            except (OSError, ValueError):
                pass
        time.sleep(0.2)
    raise SystemExit("fxcap: the filming client is not reporting (is it open, with modules/game_fxcap/run.json present?)")


def size_window(width=1432, height=948, fps=60, tries=8):
    """Ask the client for a window in which the map is drawn at exactly 64 pixels a tile (twice game size); nudges the
    size until the helper measures 64. Returns the view."""
    run = CLIENT / "modules" / "game_fxcap" / "run.json"
    for _ in range(tries):
        run.write_text(json.dumps({"width": width, "height": height, "x": 40, "y": 40, "fps": fps, "daylight": True, "quiet": True}))
        time.sleep(1.6)
        v = read_view()
        t = v.get("tile")
        if not t or v.get("asked") != f"{width}x{height}":
            continue
        size = (t["x1"] - t["x0"] + 1, t["y1"] - t["y0"] + 1)
        if size == (64, 64):
            return v
        tiles = v.get("tiles") or {"width": 15, "height": 11}
        width += (64 - size[0]) * tiles["width"]         # the map takes what the side panels leave
        height += (64 - size[1]) * tiles["height"]
    raise SystemExit(f"fxcap: could not bring the map to 64 pixels a tile (last: {v.get('tile')}, window {v.get('window')})")


# ------------------------------------------------------------------------------------------- the pilot and the shots
import os  # noqa: E402
SHOTS = Path(os.environ["FXCAP_SHOTS"]) if os.environ.get("FXCAP_SHOTS") else Path(__file__).resolve().parent / "fxcap_shots.json"
TAG = "fx"
CHARS = {"V": "Pilot Vanguard", "R": "Pilot Ranger", "A": "Pilot Arcanist", "M": "Pilot Mystic"}


def _pilot():
    """tools/claude_play.py as a library, on the filming copy (its own client folder, ports and settings)."""
    import os
    os.environ["SPIRE_CLIENT_SET"] = "fx"
    os.environ["SPIRE_FXCAP"] = "1"                     # the client helper's switch (client/modules/game_fxcap)
    sys.path.insert(0, str(ROOT / "tools"))
    import claude_play as CP
    return CP


def my_pid():
    """The filming client's process id (the otclient.exe started from .local/client_fx)."""
    import subprocess
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_Process -Filter \"Name='otclient.exe'\" | ForEach-Object { \"$($_.ProcessId)|$($_.ExecutablePath)\" }"],
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        pid, _, path = line.partition("|")
        if "client_fx" in path:
            return int(pid)
    return None


def pilot_start(cls: str):
    CP = _pilot()
    if my_pid():
        raise SystemExit("fxcap: a filming client is already open (python art/workbench/fxcap.py stop)")
    make_client()
    (CLIENT / "modules" / "game_fxcap" / "run.json").write_text(json.dumps({"fps": 60}))
    # claude_play's own start, with one difference: the pilot never casts or drinks by itself (only the shot's spell
    # may be on screen)
    import subprocess
    AP, char = CP.AP, CHARS[cls]
    if not (AP.port_open(AP.LOGIN_PORT) and AP.port_open(AP.GAME_PORT)):
        raise SystemExit("fxcap: the filming test server is not running")
    for b in AP.write_dirs():
        for pat in CP.files(TAG) + ("fxcap_view.json",):
            for f in b.rglob(pat):
                f.unlink()
    run_file = AP.MODULE_DST / "run.json"
    run_file.write_text(json.dumps({"name": "fxcap", "account": "autopilot@localhost", "password": AP.PASSWORD,
                                    "character": char, "exit": True, "live": True, "steps": [], "noSpells": True,
                                    "noPotions": True, "tag": TAG, "log": CP.files(TAG)[2], "home": False}), encoding="utf-8")
    subprocess.Popen([str(AP.CLIENT / "otclient.exe")], cwd=str(AP.CLIENT), stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    run = CP.BASE / (time.strftime("%Y-%m-%d_%H%M") + "_" + TAG)
    run.mkdir(parents=True, exist_ok=True)
    CP.save(TAG, {"seq": 0, "run": str(run), "char": char, "account": "autopilot"})
    state = CP.wait_state(TAG, 0, 180)
    run_file.unlink(missing_ok=True)                    # read: no other client may ever start the pilot from it
    (run / "last_state.json").write_text(json.dumps(state), encoding="utf-8")
    print(f"{char}: level {state.get('level')} at ({state.get('x')}, {state.get('y')}, {state.get('z')})")


def pilot_do(steps, limit=120):
    """Raw autopilot steps to the filming client; returns its state once they are done."""
    CP = _pilot()
    err = CP.send(TAG, steps)
    if err:
        raise SystemExit("fxcap: " + err)
    sess = CP.load(TAG)
    state = CP.wait_state(TAG, sess["seq"], limit)
    run = Path(sess["run"])
    (run / "last_state.json").write_text(json.dumps(state), encoding="utf-8")
    return state


def pilot_stop():
    """Ask the client to leave, then make sure its process is gone (a stop that only asks left clients open before)."""
    import subprocess
    pid = my_pid()
    if not pid:
        return print("fxcap: no filming client open")
    try:
        CP = _pilot()
        CP.send(TAG, [{"do": "say", "text": "/pilot logout"}, {"do": "wait", "seconds": 2}])
    except BaseException:
        pass
    time.sleep(4)
    subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
    time.sleep(1)
    print("fxcap: filming client closed" if not my_pid() else "fxcap: THE FILMING CLIENT IS STILL OPEN")


def says(*texts, wait=0.8):
    out = []
    for t in texts:
        out += [{"do": "say", "text": t}, {"do": "wait", "seconds": wait}]
    return out


def shoot(shot: dict, view=None):
    """One shot of the list: set the scene, film the window while the character casts, save the raw frames, cut."""
    import threading
    scene = shots().get("scene", {})
    pre = []
    if scene and shot.get("scene", True):               # the same clear ground and the same monster for every shot
        x, y, z = shot.get("place", scene["at"])        # a shot may ask for other ground (a long clear line)
        pre += says("/pilot clear", f"/pilot jump {x}, {y}, {z}")
        n = int(shot.get("monsters", 1))
        if n:
            pre += says(f"/pilot spawn {shot.get('monster', scene['monster'])}, {n}, {shot.get('health', scene['health'])}")
        else:
            pre += says("/pilot clear")
    pre += says(*shot.get("setup", []))
    pre.append({"do": "wait", "seconds": float(shot.get("settle", 3.5))})   # the monster walks up; old messages fade
    state = pilot_do(pre)
    view = read_view()
    if not view.get("tile"):
        raise SystemExit("fxcap: the client does not say where the caster's tile is")
    box = crop_box(view, tuple(shot.get("tiles", (7, 5))), tuple(shot.get("at", (0, 0))))
    m = view["map"]
    if box[0] < m["x"] or box[1] < m["y"] or box[2] > m["x"] + m["width"] or box[3] > m["y"] + m["height"]:
        raise SystemExit(f"{shot['name']}: its crop {box} runs off the map the client draws ({m})")
    seconds = float(shot.get("seconds", 3))
    pid = my_pid()
    got = {}
    th = threading.Thread(target=lambda: got.update(frames=film(pid, seconds + 0.6, 40, box)))
    th.start()
    time.sleep(0.35)                                    # a few still frames first, so the start of the spell is seen
    steps = []
    for c in shot["cast"]:
        step = {"do": "cast", "text": c["words"], "gap": float(c.get("gap", 0.3)), "name": "fx"}
        for k in ("target", "dir", "face"):
            if k in c:
                step[k] = c[k]
        steps.append(step)
    steps.append({"do": "wait", "seconds": max(0.1, seconds - sum(float(c.get("gap", 0.3)) for c in shot["cast"]))})
    state = pilot_do(steps)
    th.join()
    frames = got["frames"]
    note = {k: shot[k] for k in ("order", "title", "says", "length") if k in shot}
    cast_ms = None                                      # when the character's words came back from the server
    import os
    base = Path(os.environ.get("APPDATA", "")) / "otcr" / "otclient_fx"
    said = [f for f in base.rglob("fxcap_said.json")] if base.exists() else []
    if said:
        f = max(said, key=lambda f: f.stat().st_mtime)
        last = int(1000 * (f.stat().st_mtime - film.started))
        try:
            heard = json.loads(f.read_text()).get("heard", [])
        except (OSError, ValueError):
            heard = []
        times = [last - (heard[-1]["ms"] - h["ms"]) for h in heard] if heard else [last]
        times = [t for t in times if 0 <= t <= frames[-1][0]]        # the casts that fell inside this film
        if times:
            note["casts_ms"] = times
            pick = int(shot.get("cut_cast", len(times))) - 1          # cut_cast: which cast to cut at (1 = the first)
            cast_ms = note["cast_ms"] = times[max(0, min(len(times) - 1, pick))]
    note["messages"] = state.get("messages", [])[-8:]
    save_raw(shot["name"], frames, note)
    gaps = np.diff([ms for ms, _ in frames])
    print(f"{shot['name']}: {len(frames)} frames filmed, {gaps.mean():.0f} ms apart, longest gap {gaps.max()} ms, cast at {cast_ms} ms; "
          f"the game said: {' | '.join(m[:90] for m in note['messages'][-3:])}")
    if shot.get("after"):
        pilot_do(says(*shot["after"]))
    start = shot.get("from")
    if start is None and cast_ms is not None and (len(shot["cast"]) == 1 or shot.get("last_cast") or shot.get("cut_cast")):
        start = max(0, cast_ms - int(shot.get("lead", 250)))
    return cut(shot["name"], start=start, end=shot.get("to"), lead=shot.get("lead", 250), hold=shot.get("hold", 500))


def shots():
    return json.loads(SHOTS.read_text(encoding="utf-8"))


def selftest():
    """The cutting and the GIF timing, on made-up frames (no client needed)."""
    base = np.zeros((40, 60, 3), np.uint8) + 90
    frames = []
    for i in range(30):
        im = base.copy()
        if 10 <= i < 16:
            im[10:30, 20 + i:40 + i] = (250, 200, 40)
        frames.append((i * 33, im))
    assert first_change(frames) == 10, first_change(frames)
    tmp = RAW / "_selftest"
    save_raw("_selftest", frames, {"length": 400})
    path = cut("_selftest", lead=66)
    g = Image.open(path)
    assert g.n_frames >= 6 and g.info["loop"] == 0, (g.n_frames, g.info)
    durs = []
    for k in range(g.n_frames):
        g.seek(k)
        durs.append(g.info["duration"])
    assert min(durs) >= 20 and durs[-1] >= 500, durs
    g.close()
    view = {"tile": {"x0": 640, "x1": 703, "y0": 320, "y1": 383}}
    assert crop_box(view, (7, 5)) == (448, 192, 896, 512), crop_box(view, (7, 5))
    assert crop_box(view, (3, 3), (1, 0)) == (640, 256, 832, 448)
    path.unlink()
    import shutil
    shutil.rmtree(tmp)
    print("fxcap selftest: ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "windows":
        for pid, hwnd, title, size in windows():
            print(pid, title, f"{size[0]}x{size[1]}")
    elif a and a[0] == "grab":
        g = Grabber(window_of(int(a[1])))
        t = time.perf_counter()
        im = g.grab()
        print(f"{g.w}x{g.h}, {1000 * (time.perf_counter() - t):.0f} ms; black: {(im.max(axis=2) < 8).mean():.0%}")
        Path(a[2]).parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(im).save(a[2])
        g.close()
    elif a and a[0] == "film":
        def opt(k, d):
            return a[a.index(k) + 1] if k in a else d
        fr = film(int(a[1]), float(opt("--seconds", 3)), float(opt("--fps", 40)))
        d = save_raw(a[2], fr)
        gaps = np.diff([ms for ms, _ in fr])
        print(f"{len(fr)} frames in {d}; {gaps.mean():.0f} ms apart on average, longest gap {gaps.max()} ms")
    elif a and a[0] == "cut":
        def opt(k, d=None):
            return a[a.index(k) + 1] if k in a else d
        cut(a[1], start=opt("--from") and int(opt("--from")), end=opt("--to") and int(opt("--to")),
            length=opt("--length") and int(opt("--length")))
    elif a and a[0] == "client":
        print(make_client())
    elif a and a[0] == "size":
        print(json.dumps(size_window()))
    elif a and a[0] == "start":
        pilot_start(a[1])
        v = size_window()
        print("map at 64 pixels a tile; caster's tile", v["tile"], "window", v["window"])
    elif a and a[0] == "stop":
        pilot_stop()
    elif a and a[0] == "say":
        st = pilot_do(says(*a[1:]))
        print(" | ".join(m[:160] for m in st.get("messages", [])[-6:]))
        print("at", st.get("x"), st.get("y"), st.get("z"), "level", st.get("level"), "hp", st.get("health"), "mana", st.get("mana"))
    elif a and a[0] == "class":                         # class V|R|A|M: open as that class, film all its shots, close
        table = shots()
        if my_pid():
            pilot_stop()
        pilot_start(a[1])
        size_window()
        pilot_do(says(f"/pilot level {table['scene'].get('level', 300)}", "/pilot gear 1", "/pilot kit", "/pilot trace on"))
        try:
            for sh in table["shots"]:
                if sh["class"] == a[1] and (len(a) < 3 or sh["name"] in a[2:]):
                    try:
                        shoot(sh)
                    except SystemExit as e:
                        print(f"{sh['name']}: NOT FILMED: {e}")
        finally:
            pilot_stop()
    elif a and a[0] == "shoot":
        table = shots()
        for name in a[1:]:
            sh = [x for x in table["shots"] if x["name"] == name]
            if not sh:
                sys.exit(f"fxcap: no shot called {name} in {SHOTS.name}")
            shoot(sh[0])
    elif a and a[0] == "strip":
        for name in a[1:] or [g.stem for g in sorted(OUT.glob("*.gif"))]:
            print(strip(name))
    elif a and a[0] == "page":
        page()
    elif a and a[0] == "selftest":
        selftest()
    else:
        sys.exit(__doc__)
