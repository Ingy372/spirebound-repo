#!/usr/bin/env python3
"""Live motion on the shop outfits' standing east frames (roadmap SH5; Jay, 2026-12-26: every premium outfit has
"something moving or flashing. lights that rise in brightness and fall, or physical motion").

  python art/shop/outfit_motion.py [name ...]   art/shop/out/<name>_live/{f_NN.png, film.png, sheet.png}

The figure is the rendered east frame, untouched; the motion is drawn over it pixel by pixel, eight frames a loop.
For the sample only: on Jay's yes the same motion is carried to the other views and into the walk.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import motion as M  # noqa: E402

N = 8
WHITE = (255, 255, 255, 255)


def load(name):
    p = ROOT / "art" / "shop" / "out" / name / "E_0.png" if name == "starweaver" else ROOT / "art" / "output" / f"shop_{name}" / "frames" / "E_0.png"
    if name == "frostpelt_hunter":                                # his east with its hand pass (art/shop/frostpelt_hand.py)
        p = ROOT / "art" / "shop" / "out" / "frostpelt_hunter2" / "E_0.png"
    return np.array(Image.open(p).convert("RGBA"))


def twinkle(a, x, y, size, core=WHITE, ray=(214, 230, 255, 255), only_on=False):
    """A star that opens: 0 nothing, 1 a pixel, 2 a plus, 3 a plus with long points."""
    if size <= 0:
        return
    M.put(a, x, y, core)
    if size >= 2:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if not only_on or a[y + dy, x + dx, 3] > 0:
                M.put(a, x + dx, y + dy, ray)
    if size >= 3:
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            if not only_on or a[y + dy, x + dx, 3] > 0:
                M.put(a, x + dx, y + dy, ray)


def ashen_knight():
    base = load("ashen_knight")
    r, g, b = (base[..., i].astype(int) for i in range(3))
    coal = (base[..., 3] > 0) & (r > 170) & (g > 50) & (b < 100) & (r - b > 110)
    rnd = random.Random(2)
    embers = [(rnd.choice([(37, 60), (38, 55), (36, 50), (40, 30), (45, 46), (39, 62)]), rnd.randint(0, 7), rnd.uniform(-0.9, -0.2)) for _ in range(9)]
    frames = []
    for f in range(N):
        a = base.copy()
        k = 0.5 + 0.5 * math.sin(2 * math.pi * f / N)             # the coals breathe: banked, then white-hot
        for y, x in zip(*np.nonzero(coal)):
            wave = 0.5 + 0.5 * math.sin(2 * math.pi * (f / N - (x + y) / 40.0))   # and the heat runs along the seams
            t = 0.55 * k + 0.45 * wave
            c = base[y, x, :3].astype(float)
            dim, hot = c * np.array([0.72, 0.42, 0.35]), np.minimum(255, c + np.array([40, 110, 120]))
            a[y, x, :3] = (dim + (hot - dim) * t).astype(np.uint8)
        M.flame(a, 40, 28, f, 1, big=1)                           # the helm's crest burns
        for (x0, y0), start, vx in embers:                        # sparks lift off the cloak's hem and the seams
            t = (f - start) % N
            if t < 6:
                x, y = round(x0 + vx * t), y0 - 2 * t - 1
                M.put(a, x, y, M.FIRE[0] if t < 2 else M.FIRE[2] if t < 4 else M.FIRE[3])
                if t < 2:
                    M.put(a, x, y + 1, M.FIRE[2])
        frames.append(a)
    return M.write("ashen_knight_live", frames, "The Ashen Knight (tougher): coals that breathe", 120)


K_ = (24, 18, 20, 255)
ASH = [(214, 218, 234, 255), (160, 166, 192, 255), (108, 112, 142, 255), (64, 66, 92, 255), (38, 38, 56, 255)]
CHAR = [(120, 116, 124, 255), (84, 80, 90, 255), (56, 52, 62, 255), (36, 32, 40, 255), (22, 20, 26, 255)]


def ashen_helm(base, kind):
    """The Ashen Knight with one of three helmets drawn by hand over the same body (Jay, 2026-12-26: "loving everything
    except the helmet"): "closed" a knight's great helm with a glowing slit, "open" an open helm with his face,
    "hood" a hood of charred mail."""
    a = base.copy()
    for y in range(18, 43):                                       # the old helm, horns, face and crest come off
        for x in range(24, 43):
            if (x <= 38 and y <= 42) or y <= 34:
                a[y, x] = (0, 0, 0, 0)
    cx, cy, r = 33.5, 36.5, 5.6
    ramp = CHAR if kind == "hood" else ASH
    inside = set()
    for y in range(28, 44):
        for x in range(26, 41):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                inside.add((x, y))
    if kind == "hood":                                            # the hood runs to a soft point at the back and a drape on the neck
        inside |= {(27, 34), (27, 35), (26, 35), (28, 42), (29, 42), (29, 43), (30, 43), (31, 43), (32, 43)}
    for x, y in inside:
        t = ((x - cx) + (y - cy)) / (2 * r)                       # lit from the upper left
        i = 0 if t < -0.55 else 1 if t < -0.2 else 2 if t < 0.2 else 3 if t < 0.55 else 4
        if kind == "hood" and (x + 2 * y) % 3 == 0 and i < 4:         # mail: a broken weave
            i += 1
        a[y, x] = ramp[i]
    if kind == "closed":
        for x, y in ((29, 36), (30, 36), (31, 36), (32, 36), (33, 36), (34, 36), (35, 36)):   # the ridge along the crown
            a[y, x] = ASH[0] if x < 33 else ASH[1]
        for x, y in ((36, 33), (36, 34), (37, 35), (37, 36), (37, 37), (37, 38), (36, 39), (36, 40)):   # the eye slit, lit from within
            a[y, x] = (255, 150, 40, 255)
        for x, y in ((37, 36), (37, 37)):
            a[y, x] = (255, 236, 150, 255)
        for x, y in ((35, 33), (35, 34), (36, 35), (36, 36), (36, 37), (36, 38), (35, 39), (35, 40)):   # the slit's dark lip
            a[y, x] = ASH[4]
        for x, y in ((38, 38), (38, 39), (37, 40), (37, 41)):     # breath holes
            a[y, x] = K_ if (x + y) % 2 else ASH[3]
    else:
        S = {"l": (246, 208, 168, 255), "m": (222, 170, 128, 255), "s": (170, 112, 84, 255), "d": (96, 58, 44, 255), "k": K_,
             "e": (255, 170, 50, 255), "u": (60, 36, 34, 255), "v": (92, 52, 44, 255)}
        if kind == "open":
            rows = {33: "  ml ", 34: " mllm", 35: "mlllm", 36: "mlddm", 37: "mlklls", 38: "mlllms", 39: "mmllms", 40: " smdd", 41: "  ss "}
            x0 = 34
            for x, y in ((33, 32), (34, 32), (35, 31), (33, 33), (33, 41), (34, 42), (33, 40)):   # the helm's brow and cheek guard frame the face
                a[y, x] = ASH[0] if y < 36 else ASH[2]
            for x, y in ((30, 36), (31, 36), (32, 36), (29, 36)):
                a[y, x] = ASH[0]
        else:                                                     # a face deep in the hood's shadow, one ember eye
            rows = {34: " uvv ", 35: "uvvvu", 36: "uvuuv", 37: "uvevv", 38: "uvvvu", 39: "uuvvu", 40: " uuu "}
            x0 = 34
            for x, y in ((33, 31), (35, 32), (37, 34), (38, 37), (37, 41), (32, 42), (29, 33), (28, 38)):   # coals caught in the mail
                if (x, y) in inside:
                    a[y, x] = (214, 96, 30, 255)
        for y, row in rows.items():
            for i, c in enumerate(row):
                if c != " ":
                    a[y, x0 + i] = S[c]
    solid = a[..., 3] > 0                                         # a dark line round the new head where it meets the air
    for x, y in list(inside):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if not solid[yy, xx]:
                a[yy, xx] = K_
    return a


CLOAK = [(46, 12, 10, 255), (78, 20, 14, 255), (112, 30, 18, 255), (146, 44, 24, 255), (176, 62, 30, 255)]


def hand_cloak(a, tl, tr, bl, br, folds, behind, seed, ramp=None, gold=None):
    """The Ashen Knight's cloak drawn by hand for a view where the model's was a flat slab (the lead, 2026-12-26): it
    hangs from the shoulders (tl to tr), narrow at the neck, falls to the hem (bl to br) along his lean in `folds`
    folds lit from the upper left, and ends above the boots in a torn hem with embers in it. `behind` keeps it behind
    the body (a side view); otherwise it lies over his back."""
    rnd = random.Random(seed)
    ramp = ramp or CLOAK
    tear = [(0.0, 0.30, 0.06, 0.24, 0.0), (0.05, 0.0, 0.28, 0.0, 0.18)][seed % 2]    # five rags of uneven length
    if gold:
        tear = (0.0, 0.03, 0.0, 0.04, 0.0)                         # a whole cape: its hem only dips a little between folds
    edges = sorted([0.0, 1.0] + [min(0.92, max(0.08, (k + 1) / folds + rnd.uniform(-0.09, 0.09))) for k in range(folds - 1)])
    uv = {}
    for iv in range(161):
        v = iv / 160
        for iu in range(161):
            u = iu / 160
            lo = 0.22 * max(0.0, 1 - v / 0.22)                     # narrow at the neck, full width by the shoulder blades
            if u < lo or u > 1 - lo:
                continue
            if v > 1 - tear[min(4, int(u * 5))]:                   # the torn hem
                continue
            x = (tl[0] + (tr[0] - tl[0]) * u) * (1 - v) + (bl[0] + (br[0] - bl[0]) * u) * v
            y = (tl[1] + (tr[1] - tl[1]) * u) * (1 - v) + (bl[1] + (br[1] - bl[1]) * u) * v
            uv.setdefault((int(round(x)), int(round(y))), (u, v))
    drawn = set()
    for (x, y), (u, v) in uv.items():
        if not (0 <= x < 62 and 0 <= y < 63) or (behind and a[y, x, 3] > 0):
            continue
        k = max(i_ for i_ in range(len(edges) - 1) if edges[i_] <= u)      # which fold, of uneven widths
        ph = (u - edges[k]) / (edges[k + 1] - edges[k])           # across it: a thin lit ridge, the cloth, a shadowed valley
        i = 3 if ph < 0.14 else 2 if ph < 0.5 else 1 if ph < 0.84 else 0
        if v < 0.12 or (v > 0.7 and ph >= 0.14 and not gold):      # dark under the helm and toward the hem: charred cloth
            i -= 1
        i = max(0, min(4, i))
        a[y, x] = ramp[i]
        if gold and (v > 0.86 or u > 0.93):                        # the gilt hem and the gold lining showing down one edge
            a[y, x] = gold[2 if ph < 0.14 else 1 if ph < 0.6 else 0]
        drawn.add((x, y))
    for (x, y) in list(drawn):                                     # the hem: where cloth ends over nothing of its own, embers glow
        u, v = uv[(x, y)]
        if not gold and v > 0.8 and (x, y + 1) not in drawn and (x + 1, y + 1) not in drawn:
            a[y, x] = (255, 150, 40, 255) if (x + y) % 3 else (255, 226, 130, 255)
            if (x, y - 1) in drawn and (x * 7 + y) % 4 == 0:
                a[y - 1, x] = (214, 84, 24, 255)
    for (x, y) in drawn:                                           # one dark line round it
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < 64 and 0 <= y + dy < 64 and a[y + dy, x + dx, 3] == 0:
                a[y + dy, x + dx] = K_
    return a


def close_holes(a):
    """No ground shows through the figure: every enclosed empty pixel takes the darkest colour beside it."""
    import holes
    for _ in range(4):
        found = holes.enclosed(a)
        if not found:
            break
        for comp in found:
            for x, y in comp:
                near = [a[y + dy, x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if a[y + dy, x + dx, 3] > 0]
                if near:
                    a[y, x] = min(near, key=lambda c: int(c[0]) + int(c[1]) + int(c[2]))
    return a


def ashen_views():
    """The Ashen Knight in his four standing views with the closed helm Jay chose (2026-12-26: "approve. i like the one
    with the closed helmet the best"). East IS the approved drawing, byte for byte. The other three come from the
    model, which now carries a plain round helm with no horns, with the helm's look laid on by hand to match the
    approved drawing: west has the slit on the side he faces, south the slit down the middle of the face, north the
    back of the helm with its ridge. In north and west the model's cloak was one flat slab that hid the legs and ran
    off the tile; there the body is rendered without it (art/shop/base/ashen_knight_body) and the cloak is drawn by
    hand: hung from the shoulders, folded, torn and ember-lit at the hem, the boots showing under it."""
    src = M.ROOT / "art" / "output" / "shop_ashen_knight" / "frames"
    body = M.ROOT / "art" / "shop" / "base" / "ashen_knight_body"
    out = M.OUT / "ashen_knight_closed"
    out.mkdir(exist_ok=True)
    slit, glow, lip = (255, 150, 40, 255), (255, 236, 150, 255), ASH[4]
    approved = np.array(Image.open(M.OUT / "ashen_knight_helms" / "closed.png").convert("RGBA"))
    tiles = []
    for v, (cx, cy) in (("E", (33.5, 36.5)), ("S", (35.5, 36.5)), ("N", (33.5, 36.0)), ("W", (37.5, 37.0))):
        if v == "E":
            a = close_holes(approved.copy())                       # the approved drawing; only its four enclosed EMPTY pixels are filled
        else:
            a = np.array(Image.open((body if v in "NW" else src) / f"{v}_0.png").convert("RGBA"))
            if v == "N":
                hand_cloak(a, (30, 45), (50, 43), (37, 57), (59, 54), 4, False, 3)
            if v == "W":
                hand_cloak(a, (43, 33), (49, 35), (53, 52), (61, 49), 3, True, 5)
            r = 5.6
            for y in range(int(cy - 8), int(cy + 9)):
                for x in range(int(cx - 8), int(cx + 9)):
                    d2 = (x - cx) ** 2 + (y - cy) ** 2
                    if d2 <= r * r:
                        t = ((x - cx) + (y - cy)) / (2 * r)
                        a[y, x] = ASH[0 if t < -0.55 else 1 if t < -0.2 else 2 if t < 0.2 else 3 if t < 0.55 else 4]
                    elif d2 <= (r + 1.0) ** 2 and a[y, x, 3] == 0:
                        a[y, x] = K_
            ix, iy = int(cx), int(cy)
            if v == "W":                                          # the east helm mirrored
                m = lambda x: int(round(2 * cx - x + 0.0)) - 4    # 33.5 -> 37.5: east columns laid over on the west helm
                for x in range(29, 36):
                    a[36, m(x)] = ASH[0] if x < 33 else ASH[1]
                for x, y in ((36, 33), (36, 34), (37, 35), (37, 36), (37, 37), (37, 38), (36, 39), (36, 40)):
                    a[y + 1, m(x)] = slit
                for x, y in ((37, 36), (37, 37)):
                    a[y + 1, m(x)] = glow
                for x, y in ((35, 33), (35, 34), (36, 35), (36, 36), (36, 37), (36, 38), (35, 39), (35, 40)):
                    a[y + 1, m(x)] = lip
            elif v == "S":                                        # facing us: the slit down the middle of the face
                for y in range(iy - 5, iy - 1):
                    a[y, ix] = ASH[0]
                for y in range(iy - 1, iy + 5):
                    a[y, ix] = slit
                    a[y, ix - 1] = lip
                    a[y, ix + 1] = lip
                a[iy + 1, ix] = glow; a[iy + 2, ix] = glow
                for dx in (-3, 3):
                    a[iy + 3, ix + dx] = K_; a[iy + 4, ix + dx] = ASH[3]
            else:                                                 # his back: the ridge runs down the crown
                for y in range(iy - 5, iy + 2):
                    a[y, ix] = ASH[0] if y < iy - 1 else ASH[1]
            close_holes(a)
        Image.fromarray(a).save(out / f"{v}_0.png")
        tiles.append(a)
    row = np.zeros((64, 4 * 70, 4), np.uint8)
    for i, t in enumerate(tiles):
        row[:, i * 70:i * 70 + 64] = t
    M.film([row, row], out / "film_four_closed.png", 600, z=3, title="The Ashen Knight, closed helm: east, south, north, west")
    diff = (approved != tiles[0]).any(-1)
    print("east against the approved closed-helm drawing:", int(diff.sum()), "pixels differ, of which", int((diff & (approved[..., 3] > 0)).sum()), "were drawn pixels")
    return out


HELM_AT = {"E": (33.5, 36.5), "S": (35.5, 36.5), "N": (33.5, 36.0), "W": (37.5, 37.0)}
CLOAK_AT = {"N": ((30, 45), (50, 43), (37, 57), (59, 54), 4, False, 3), "W": ((43, 33), (49, 35), (53, 52), (61, 49), 3, True, 5)}


def ashen_helm_at(a, v, dx=0, dy=0):
    """The closed helm of view v laid on frame a, moved (dx, dy) with his head: the same drawing as ashen_views."""
    slit, glow, lip = (255, 150, 40, 255), (255, 236, 150, 255), ASH[4]
    if v == "E":                                                  # the approved hand drawing, carried with the head
        b = np.roll(np.roll(a, -dy, 0), -dx, 1)
        b = ashen_helm(b, "closed")
        return np.roll(np.roll(b, dy, 0), dx, 1)
    cx, cy = HELM_AT[v][0] + dx, HELM_AT[v][1] + dy
    r = 5.6
    for y in range(int(cy - 8), int(cy + 9)):
        for x in range(int(cx - 8), int(cx + 9)):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= r * r:
                t = ((x - cx) + (y - cy)) / (2 * r)
                a[y, x] = ASH[0 if t < -0.55 else 1 if t < -0.2 else 2 if t < 0.2 else 3 if t < 0.55 else 4]
            elif d2 <= (r + 1.0) ** 2 and a[y, x, 3] == 0:
                a[y, x] = K_
    ix, iy = int(cx), int(cy)
    if v == "W":
        m = lambda x: int(round(2 * HELM_AT["W"][0] - x)) - 4 + dx
        for x in range(29, 36):
            a[36 + dy, m(x)] = ASH[0] if x < 33 else ASH[1]
        for x, y in ((36, 33), (36, 34), (37, 35), (37, 36), (37, 37), (37, 38), (36, 39), (36, 40)):
            a[y + 1 + dy, m(x)] = slit
        for x, y in ((37, 36), (37, 37)):
            a[y + 1 + dy, m(x)] = glow
        for x, y in ((35, 33), (35, 34), (36, 35), (36, 36), (36, 37), (36, 38), (35, 39), (35, 40)):
            a[y + 1 + dy, m(x)] = lip
    elif v == "S":
        for y in range(iy - 5, iy - 1):
            a[y, ix] = ASH[0]
        for y in range(iy - 1, iy + 5):
            a[y, ix] = slit
            a[y, ix - 1] = lip
            a[y, ix + 1] = lip
        a[iy + 1, ix] = glow; a[iy + 2, ix] = glow
        for ddx in (-3, 3):
            a[iy + 3, ix + ddx] = K_; a[iy + 4, ix + ddx] = ASH[3]
    else:
        for y in range(iy - 5, iy + 2):
            a[y, ix] = ASH[0] if y < iy - 1 else ASH[1]
    return a


def ashen_fire(a, f, seed, n=8):
    """The fire of his armour (Jay, 2026-12-26: "dont forget to put the cool fire and effects that go with his armor"):
    every coal seam, the helm's slit and the cloak's ember hem breathe from banked to white-hot with the heat running
    along them, and sparks lift off the seams and the hem and die above him. Nothing falls to the ground."""
    base = a.copy()
    r, g, b = (base[..., i].astype(int) for i in range(3))
    coal = (base[..., 3] > 0) & (r > 170) & (g > 50) & (b < 150) & (r - b > 100) & (r - g > 15)
    k = 0.5 + 0.5 * math.sin(2 * math.pi * f / n)
    for y, x in zip(*np.nonzero(coal)):
        wave = 0.5 + 0.5 * math.sin(2 * math.pi * (f / n - (x + y) / 40.0))
        t = 0.55 * k + 0.45 * wave
        c = base[y, x, :3].astype(float)
        dim, hot = c * np.array([0.72, 0.42, 0.35]), np.minimum(255, c + np.array([40, 110, 120]))
        a[y, x, :3] = (dim + (hot - dim) * t).astype(np.uint8)
    ys, xs = np.nonzero(coal)
    if len(ys):
        rnd = random.Random(seed)
        for _ in range(7):
            i = rnd.randrange(len(ys))
            start, vx = rnd.randint(0, n - 1), rnd.uniform(-0.9, -0.2)
            t = (f - start) % n
            if t < 6:
                x, y = round(xs[i] + vx * t), ys[i] - 2 * t - 1
                if 0 <= x < 64 and 0 <= y < 63:
                    M.put(a, x, y, M.FIRE[0] if t < 2 else M.FIRE[2] if t < 4 else M.FIRE[3])
                    if t < 2:
                        M.put(a, x, y + 1, M.FIRE[2])
    return a


STEP_BOB = (0, -1, 0, 1, 0, -1, 0, 1)      # Tibia's own knight (look 131): his head is on three levels, twice a cycle


def bob_body(a, dy, cut=50):
    """Everything above the hips moved dy whole pixels; the legs stay on the ground and reach up a row when he rises.
    The model's walk kept his head on one level, so he glided (measured: 39 to 50% of him changed per frame against
    79 to 89% for Tibia's knight, whose head rises and falls)."""
    if not dy:
        return a
    b = a.copy()
    b[:cut] = 0
    if dy < 0:
        b[:cut + dy] = a[-dy:cut]
        b[cut + dy:cut] = a[cut:cut + 1]                          # the legs reach up
    else:
        b[dy:cut + dy] = a[:cut]
        keep = (b[cut:cut + dy, :, 3] == 0)
        b[cut:cut + dy][keep] = a[cut:cut + dy][keep]
    return b


def ashen_walk():
    """The Ashen Knight standing and walking in all four directions, closed helm, with the fire of his armour moving.
    Each walk frame is the model's own frame; the helm is carried with his head (found in whole pixels in each frame),
    facing north and west the hand-drawn cloak is carried with his shoulders and its hem swings, then the fire is lit."""
    sys.path.insert(0, str(M.ROOT / "art" / "workbench"))
    import headsync as H
    src = M.ROOT / "art" / "output" / "shop_ashen_knight" / "frames"
    body = M.ROOT / "art" / "shop" / "base" / "ashen_knight_body"
    out = M.OUT / "ashen_knight_closed"
    stand_rows, walk_rows, moves = [], [], {}
    for f in range(8):
        srow, wrow = np.zeros((64, 4 * 70, 4), np.uint8), np.zeros((64, 4 * 70, 4), np.uint8)
        for i, v in enumerate("ESNW"):
            (out / v).mkdir(exist_ok=True)
            folder = body if v in "NW" else src
            st0 = np.array(Image.open(folder / f"{v}_0.png").convert("RGBA"))
            step = np.array(Image.open(folder / f"{v}_{f + 1}.png").convert("RGBA"))
            cx, cy = (int(q) for q in HELM_AT[v])
            dx, dy = (int(q) for q in H.match(st0, step, (cx - 7, cy - 7, cx + 7, cy + 7), reach=4))
            step = bob_body(step, STEP_BOB[f])
            dy += STEP_BOB[f]
            moves.setdefault(v, []).append((dx, dy))
            if v in CLOAK_AT:
                tl, tr, bl, br, folds, behind, seed = CLOAK_AT[v]
                sw = int(round(1.3 * math.sin(2 * math.pi * f / 8)))
                hand_cloak(step, (tl[0] + dx, tl[1] + dy), (tr[0] + dx, tr[1] + dy), (bl[0] + dx + sw, bl[1] + dy), (br[0] + dx + sw, br[1] + dy), folds, behind, seed)
            step = close_holes(ashen_helm_at(step, v, dx, dy))
            step = close_holes(ashen_fire(step, f, 20 + i))        # a spark beside him can close off a pixel
            Image.fromarray(step).save(out / v / f"walk_{f:02d}.png")
            wrow[:, i * 70:i * 70 + 64] = step
            st = close_holes(ashen_fire(np.array(Image.open(out / f"{v}_0.png").convert("RGBA")), f, 40 + i))
            Image.fromarray(st).save(out / v / f"stand_{f:02d}.png")
            srow[:, i * 70:i * 70 + 64] = st
        stand_rows.append(srow)
        walk_rows.append(wrow)
    M.film(stand_rows, out / "film_four_stand.png", 120, z=3, title="The Ashen Knight standing, his armour's fire alive: east, south, north, west")
    M.film(walk_rows, out / "film_four_walk.png", 100, z=3, title="The Ashen Knight walking: east, south, north, west")
    M.strip(walk_rows, out / "sheet_four_walk.png", z=1, title="The Ashen Knight walking: every frame")
    for v in "ESNW":
        print(v, "the helm rides his head by", moves[v])
    return out


def ashen_helms():
    from PIL import Image, ImageDraw
    base = load("ashen_knight")
    z = 5
    names = [("closed", "1. Closed helm, glowing slit"), ("open", "2. Open helm, his face"), ("hood", "3. Hood of charred mail")]
    sh = Image.new("RGBA", (12 + 3 * (64 + 64 * z + 24), 30 + 64 * z + 12), M.PANEL)
    d = ImageDraw.Draw(sh)
    out = M.OUT / "ashen_knight_helms"
    out.mkdir(parents=True, exist_ok=True)
    for i, (k, title) in enumerate(names):
        a = ashen_helm(base, k)
        im = Image.new("RGBA", (64, 64), M.GREY)
        im.alpha_composite(Image.fromarray(a))
        Image.fromarray(a).save(out / f"{k}.png")
        x = 12 + i * (64 + 64 * z + 24)
        d.text((x, 8), title + "  - game size, then large", fill=(235, 235, 235, 255))
        sh.paste(im, (x, 30))
        sh.paste(im.resize((64 * z, 64 * z), Image.NEAREST), (x + 70, 30))
    sh.save(out / "choices.png")
    return out


def sway(base, mask, f, amp, along, wave=6.0, axis="y", anchor=None):
    """Move part of the outfit itself: the pixels in mask ride a wave that grows with their distance from where the
    part is fixed (anchor, measured along x or y), so a plume, a scarf or a cape hem swings and the rest stands."""
    a = base.copy()
    # The part's own dark outline moves with it (Jay, 2026-12-26: "im seeing an outline of where the feather and cape
    # are suppose to be"): a dark pixel touching the part, and touching nothing else of the figure but dark or empty,
    # belongs to the part. The rest pose is erased before the moved one is drawn.
    solid = base[..., 3] > 0
    isdark = solid & (base[..., :3].astype(int).sum(axis=2) < 150)
    other = solid & ~isdark & ~mask
    def grow(m):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        return g
    mask = mask | (isdark & grow(mask) & ~grow(other))
    ys, xs = np.nonzero(mask)
    dark = (24, 18, 20, 255)
    a[mask] = (0, 0, 0, 0)
    for y, x in zip(ys, xs):
        d = abs((x if along == "x" else y) - anchor)
        k = round(amp * min(1.0, d / 14.0) * math.sin(2 * math.pi * f / N - d / wave))
        yy, xx = (y + k, x) if axis == "y" else (y, x + k)
        if 0 <= yy < 64 and 0 <= xx < 64:
            a[yy, xx] = base[y, x]
    for y, x in zip(ys, xs):                                     # a pixel the part has left, shut in by the figure, is closed dark
        if a[y, x, 3] == 0:
            n = sum(1 for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + dy < 64 and 0 <= x + dx < 64 and a[y + dy, x + dx, 3] > 0)
            if n >= 3:
                a[y, x] = dark
    return a


MIST = [(240, 247, 255, 255), (206, 222, 242, 255), (166, 188, 218, 255)]


def puff(a, cx, cy, r, age, life):
    """A cloud of frost: full and pale when young, broken and thin as it goes; never drawn over the figure."""
    for dy in range(-r, r + 1):
        for dx in range(-r - 1, r + 2):
            if (dx / (r + 1.0)) ** 2 + (dy / (r + 0.3)) ** 2 <= 1:
                x, y = cx + dx, cy + dy
                if not (0 <= x < 64 and 0 <= y < 64) or a[y, x, 3] > 0:
                    continue
                u = age / life
                edge = (dx / (r + 1.0)) ** 2 + (dy / (r + 0.3)) ** 2
                if u > 0.5 and edge < 0.22 * u:                     # it thins from its heart outward, leaving a ragged ring
                    continue
                if u > 0.75 and (dx * 5 + dy * 3 + age) % 4 == 0:
                    continue
                a[y, x] = MIST[0] if dy < 0 and u < 0.4 else MIST[1] if u < 0.7 else MIST[2]


def frostpelt_hunter():
    base = load("frostpelt_hunter")
    r, g, b = (base[..., i].astype(int) for i in range(3))
    solid = base[..., 3] > 0
    yy, xx = np.indices(base.shape[:2])
    ice = solid & (r < 160) & (g > 190) & (b > 230)               # the wolf hood's eyes
    dark = solid & (r + g + b < 150)
    pale = solid & (r > 190) & (g > 200) & (b > 215)
    near = np.zeros_like(solid)                                   # pale fur lying against the outline, back and hem of the pelt
    for dy, dx in ((0, -1), (1, 0), (1, -1)):
        near |= np.roll(np.roll(dark, -dy, 0), -dx, 1)
    edge = pale & near & (xx < 37) & (yy > 37)
    ICE = np.array([120, 220, 255])
    frames = []
    for f in range(N):
        a = base.copy()
        for y, x in zip(*np.nonzero(edge)):                       # icy light swells and fades along the pelt's edge, running down it
            t = 0.5 + 0.5 * math.sin(2 * math.pi * (f / N - (y - 38) / 26.0))
            a[y, x, :3] = (base[y, x, :3] * (1 - 0.85 * t) + ICE * 0.85 * t).astype(np.uint8)
        k = 0.5 + 0.5 * math.sin(2 * math.pi * f / N)             # and in the hood's eyes
        for y, x in zip(*np.nonzero(ice)):
            a[y, x, :3] = (np.array([40, 120, 200]) * (1 - k) + np.array([230, 250, 255]) * k).astype(np.uint8)
            if k > 0.8:
                for dy, dx in ((0, -1), (-1, 0)):
                    if pale[y + dy, x + dx]:
                        a[y + dy, x + dx, :3] = ICE
        wisp = {3: [(42, 40)], 4: [(43, 39), (44, 39)], 5: [(45, 38), (46, 37), (45, 37)], 6: [(47, 36), (48, 35)], 7: [(49, 34)]}.get(f, [])
        for x, y in wisp:                                         # one small breath at his mouth
            if a[y, x, 3] == 0:
                a[y, x] = (236, 244, 252, 255) if f < 6 else (190, 206, 230, 255)
        frames.append(a)
    return M.write("frostpelt_hunter_live", frames, "The Frostpelt Hunter (tougher): a white wolf's head for a hood, icy light in the fur", 130)


def duelist_face(a):
    """The Duelist's face by hand, the way Tibia draws a man facing east at this size (Jay, 2026-12-26: "does the face
    look tibian?"): a small light skin patch at the front of the head, one dark eye pixel low and forward under a brow,
    a lit nose, a shaded jaw, and the hat's shadow over the back of it. Looked at beside Tibia's citizen and nobleman."""
    S = {"l": (246, 208, 168, 255), "m": (222, 170, 128, 255), "s": (170, 112, 84, 255), "d": (96, 58, 44, 255),
         "k": (24, 18, 20, 255), "h": (70, 44, 30, 255), "H": (104, 68, 42, 255)}
    # Jay, 2026-12-26: "the face is really off. it doesnt look like a tibia face." Laid beside four Tibia men at 8x
    # (citizen, nobleman, knight, mage): their head is mostly hair, a mass about six wide at the back; the face is a
    # plain skin patch four wide and six tall at the front in two tones; the eye is ONE dark pixel low and forward
    # with a pixel of shade under it; no brow line, no nose, no drawn jaw. Ours showed seven columns of face with a
    # brow and a modelled jaw. Rebuilt to their build.
    S["G"] = (140, 96, 58, 255)
    rows = {33: "hHGGHmms  ",
            34: "hHGGHmllm ",
            35: "hHHGmllllm",
            36: "hHHHmllllm",
            37: "hHHHmlllkl",
            38: "hHHHmllmml",
            39: "hHHhmllllm",
            40: " hHhsmllms",
            41: "  hhssmms "}
    for y, row in rows.items():
        for i, c in enumerate(row):
            x = 30 + i
            if c != " " and a[y, x, 3] > 0:
                a[y, x] = S[c]
    return a


def duelist_cape(a, old, f):
    """Jay, 2026-12-26: "the cape is still kinda broken". The modelled cape came out as a ragged strip two pixels wide
    that the sway then tore into pieces. It is taken out and drawn by hand as ONE shape in every frame: a half cape
    hung from the shoulder, widening to its hem, lit from the left, under one outline; only the hem swings (whole
    pixels, most at the bottom), so the shape never breaks."""
    a = a.copy()
    a[old] = 0
    R = [(92, 14, 26, 255), (140, 22, 36, 255), (186, 36, 48, 255), (222, 70, 76, 255)]
    lean = 2.0 * math.sin(2 * math.pi * f / N)
    inside = np.zeros(a.shape[:2], bool)
    for y in range(43, 61):
        t = (y - 43) / 17
        cx = 34.6 - 5.0 * t + lean * t * t
        hw = 1.6 + 2.2 * t
        for x in range(int(math.floor(cx - hw)), int(math.ceil(cx + hw)) + 1):
            if cx - hw <= x <= cx + hw and (a[y, x, 3] == 0):
                u = (x - (cx - hw)) / (2 * hw)
                fold = 1 if int(round(x - cx + 40)) % 3 == 0 and t > 0.25 else 0       # two soft folds down its length
                a[y, x] = R[max(0, min(3, (3 if u < 0.3 else 2 if u < 0.65 else 1) - fold))]
                inside[y, x] = True
    for y, x in zip(*np.nonzero(inside)):                              # one outline round it
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if a[y + dy, x + dx, 3] == 0:
                a[y + dy, x + dx] = (24, 18, 20, 255)
    import holes                                                       # no ground shows between cape and coat: that gap is the
    for comp in holes.enclosed(a):                                     # cape's own shadowed inside
        for x, y in comp:
            a[y, x] = R[0]
    return a


CRIMSON_FAR = [(54, 8, 18, 255), (84, 10, 26, 255), (124, 16, 34, 255), (160, 24, 42, 255), (190, 40, 54, 255)]     # the cape on the side away from the light
GILT_FAR = [(120, 82, 20, 255), (176, 128, 30, 255), (214, 160, 40, 255)]
CRIMSON = [(84, 10, 26, 255), (124, 16, 34, 255), (166, 26, 44, 255), (204, 50, 62, 255), (238, 94, 102, 255)]
GILT = [(150, 104, 24, 255), (214, 160, 40, 255), (250, 214, 90, 255)]
DUEL_CAPE = {"N": ((33, 41), (47, 40), (40, 57), (58, 54), 4, False, 2), "W": ((40, 40), (46, 40), (52, 55), (59, 51), 3, False, 4)}


def duelist_face_south(a):
    """His face seen from the front, to Tibia's build (Jay, 2026-12-26: "face still looks a little off to me. when
    drawing all 4 directions just give it an extra scan and make sure its right"): laid beside Tibia's citizen and
    mage facing south, whose face is a plain skin patch six wide and four or five tall under the fringe, two dark eye
    pixels two apart on its second row, a tone of shade down the far side and under the chin. The model gave a smear
    with no eyes."""
    S = {"l": (246, 208, 168, 255), "m": (222, 170, 128, 255), "s": (170, 112, 84, 255), "k": (24, 18, 20, 255)}
    rows = {35: (29, "mllllm"), 36: (29, "llllllm"), 37: (29, "lkllkls"), 38: (30, "llllls"), 39: (30, "mlllms"), 40: (31, "smmss")}
    for y, (x0, row) in rows.items():
        for i, c in enumerate(row):
            if a[y, x0 + i, 3] > 0:
                a[y, x0 + i] = S[c]
    return a


DK = (30, 20, 17, 255)                                        # the model's own outline colour
TEAL = [(24, 50, 56, 255), (47, 87, 94, 255), (66, 112, 116, 255), (96, 142, 144, 255)]
PLUME = [(110, 10, 30, 255), (175, 25, 49, 255), (228, 52, 76, 255), (246, 117, 125, 255)]
STEEL = [(150, 162, 184, 255), (195, 206, 220, 255), (232, 238, 246, 255)]


def reline(a):
    """One dark line wherever colour now touches empty ground (after something was cut away or drawn by hand)."""
    op = a[..., 3] > 0
    dark = (a[..., :3].astype(int).sum(-1) < 110) & op
    for y, x in zip(*np.nonzero(op & ~dark)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= x + dx < 64 and 0 <= y + dy < 64 and a[y + dy, x + dx, 3] == 0:
                a[y + dy, x + dx] = DK
    return a


def _rows(a, x0, rows, pal):
    for y, row in rows.items():
        for i, c in enumerate(row):
            if c == ".":
                a[y, x0 + i] = (0, 0, 0, 0)
            elif c != " ":
                a[y, x0 + i] = pal[c]


def duelist_west(a):
    """His head in profile facing west (the lead, 2026-12-26: the plume and hat covered nearly all of the face, "he
    reads as a hat with a sword"). Redrawn by hand beside three Tibia men facing west: the brim juts forward over a
    brow, one dark eye, a lit cheek, nose and chin clear under it, hair behind the ear; the plume leaves the cheek
    and sweeps back from the crown over the far side; and the rapier, which the model held level with his nose, is
    held lower and angled out from the hand as in the east view."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    pink = (a[..., 3] > 0) & (r > 100) & (r - g > 70) & (b < 140)
    for y in range(32, 41):                                       # the plume off his cheek, with its outline
        for x in range(31, 52):
            if pink[y, x] or (y >= 34 and x >= 38 and y <= 39):
                a[y, x] = (0, 0, 0, 0)
    a[33:40, 11:31] = 0                                           # the rapier and hand from in front of the face
    a[24:42, 25:46] = 0                                           # the old head and hat
    a[24:39, 46:50] = 0
    pal = {"K": DK, "t": TEAL[1], "T": TEAL[2], "L": TEAL[3], "d": TEAL[0], "g": (214, 160, 40, 255), "G": (250, 214, 90, 255),
           "l": (250, 212, 180, 255), "m": (222, 170, 128, 255), "s": (170, 112, 84, 255), "e": (24, 18, 20, 255),
           "H": (104, 68, 42, 255), "h": (70, 44, 30, 255)}
    # The lead, 2026-12-26 (night): "the same hat as facing east, not a round cap". Read off the approved east head: the
    # hat is a soft teal cap hanging down the BACK of the head, hair between it and the face, the face clear with no
    # brim over it, a gold stud on the hat, a gold button at the crown where the plume starts. West is that head seen
    # from its other side and lit from the upper left: face in front (one eye pixel), hair, the cap behind.
    _rows(a, 25, {30: "         KKKKKK    ",
                  31: "     KKKKLLTTTtK   ",
                  32: "  KKKHHHhLLTTttdK  ",
                  33: " KmllHHHhTTTTtttdK ",
                  34: " KlllmHHhTTTttttdK ",
                  35: "KlelllmHhTTtttttdK ",
                  36: " KllllmshTtttttddK ",
                  37: " KmlllmshttgtttdK  ",
                  38: "  KmmmsshtttttdK   ",
                  39: "   KKKKshKtttddK   ",
                  40: "       KK KKKKK    "}, pal)
    _rows(a, 32, {26: " KKK ", 27: "KGGgK", 28: "KGggK", 29: "KgggK"}, pal)   # the gold button at the crown
    for x in range(29, 35):                                       # the sword arm: a sleeve from the shoulder, a cuff, the hand
        for y in (42, 43, 44):
            a[y, x] = TEAL[2] if y == 42 else TEAL[1] if y == 43 else TEAL[0]
    a[42:45, 28] = (236, 232, 222, 255)
    a[42:45, 27] = (250, 212, 180, 255)
    a[41:46, 26] = (214, 160, 40, 255)                            # the guard
    a[42:45, 25] = (250, 214, 90, 255)
    for x in range(11, 25):                                       # the rapier, angled out and a little up, clear of the face
        y = 43 - round((24 - x) * 0.22)
        a[y, x] = STEEL[2]
        a[y + 1, x] = STEEL[1] if x % 5 else STEEL[0]
    return reline(a)


def duelist_west_plume(a):
    """The plume, drawn after the cape so a dark line parts the two reds."""
    mine = set()
    for cx, cy, rad in ((38, 25, 2.0), (41, 23, 2.3), (44, 22, 2.4), (47, 22, 2.3), (50, 23, 1.9), (52, 25, 1.3)):   # the plume, back over the far side
        for y in range(int(cy - 3), int(cy + 4)):
            for x in range(int(cx - 3), int(cx + 4)):
                d = math.hypot(x - cx, y - cy)
                if d <= rad and y < 27 and (a[y, x, 3] == 0 or (x, y) in mine or tuple(a[y, x]) in CRIMSON_FAR or tuple(a[y, x]) in GILT_FAR or tuple(a[y, x]) == K_):
                    t = ((x - cx) + (y - cy)) / (2 * rad)
                    a[y, x] = PLUME[3 if t < -0.45 else 2 if t < 0.0 else 1 if t < 0.5 else 0]
                    mine.add((x, y))
    for x, y in mine:
        for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            if (x + dx, y + dy) not in mine and tuple(a[y + dy, x + dx]) != DK and (a[y + dy, x + dx, 3] == 0 or tuple(a[y + dy, x + dx]) in CRIMSON_FAR or tuple(a[y + dy, x + dx]) in GILT_FAR or tuple(a[y + dy, x + dx]) == K_):
                a[y + dy, x + dx] = DK
    return a


def duelist_south(a):
    """Facing south the rapier hung straight down like a post in front of him: it is angled out from the hand, away
    from his body, as in the east view."""
    a[52:64, 29:36] = 0
    for i in range(12):
        x, y = 31 - round(i * 0.62), 51 + i
        if y < 63:
            a[y, x] = STEEL[2]
            a[y, x + 1] = STEEL[1] if i % 4 else STEEL[0]
    return reline(duelist_face_south(a))


def duelist_north(a):
    """From behind: the model showed his brow over the top of the hat and a plume as long as an arm. The crown is
    closed over the head, so it reads as a hat from behind, and the plume is a feather on it, not a limb."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    for y in range(29, 36):
        for x in range(26, 39):
            if a[y, x, 3] > 0 and r[y, x] > 110 and r[y, x] > b[y, x] + 25:        # skin, hair and fringe showing over the crown
                a[y, x] = TEAL[3] if (x + y) < 61 else TEAL[2] if (x + y) < 65 else TEAL[1]
    pink = (a[..., 3] > 0) & (r > 100) & (r - g > 70) & (b < 140)
    a[pink] = 0                                                   # the model's plume goes, with the outline that hung round it
    for _ in range(2):
        for y in range(30, 55):
            for x in range(17, 31):
                if a[y, x, 3] > 0 and int(a[y, x, :3].astype(int).sum()) < 110 and not any(
                        a[y + dy, x + dx, 3] > 0 and int(a[y + dy, x + dx, :3].astype(int).sum()) >= 110
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    a[y, x] = (0, 0, 0, 0)
    for y in range(14, 37):                                       # the rapier stood bolt upright, a flat edge seven pixels long down
        for x in range(40, 48):                                   # to the guard; it leans a little, as the east view's does
            c = a[y, x].astype(int)
            if a[y, x, 3] > 0 and ((c[2] > 170 and c[0] > 140 and abs(c[0] - c[2]) < 60) or (c[:3].sum() < 110 and y < 35)):
                a[y, x] = (0, 0, 0, 0)
    for i in range(20):
        x, y = 45 - round(i * 0.22), 35 - i
        a[y, x] = STEEL[2]
        a[y, x + 1] = STEEL[1] if i % 5 else STEEL[0]
    a = reline(a)
    mine = set()                                                  # a feather from the crown, swept back toward us over the hat's near side
    for cx, cy, rad in ((31, 33, 1.9), (28, 35, 2.3), (25, 38, 2.4), (23, 41, 2.2), (22, 44, 1.8), (22, 47, 1.2)):
        for y in range(int(cy - 3), int(cy + 4)):
            for x in range(int(cx - 3), int(cx + 4)):
                d = math.hypot(x - cx, y - cy)
                if d <= rad:
                    t = ((x - cx) + (y - cy)) / (2 * rad)
                    a[y, x] = PLUME[3 if t < -0.45 else 2 if t < 0.0 else 1 if t < 0.5 else 0]
                    mine.add((x, y))
    for x, y in mine:
        for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
            if (x + dx, y + dy) not in mine:
                a[y + dy, x + dx] = DK
    return a


def duelist_views():
    """The Gilded Duelist standing in his four views. East is the approved drawing (the live sample's first frame).
    South is the model with his face drawn by hand. North and west had the model's cape as one flat slab that ran off
    the tile: there the body is rendered without it (art/shop/base/gilded_duelist_body) and the gold-lined cape is
    drawn by hand, hanging from the shoulders in folds with its gilt hem above the boots."""
    src = M.ROOT / "art" / "output" / "shop_gilded_duelist" / "frames"
    body = M.ROOT / "art" / "shop" / "base" / "gilded_duelist_body"
    out = M.OUT / "gilded_duelist_views"
    out.mkdir(parents=True, exist_ok=True)
    row = np.zeros((64, 4 * 70, 4), np.uint8)
    for i, v in enumerate("ESNW"):
        if v == "E":
            a = np.array(Image.open(M.OUT / "gilded_duelist_live" / "f_00.png").convert("RGBA"))
        elif v == "S":
            a = duelist_south(np.array(Image.open(src / "S_0.png").convert("RGBA")))
        else:
            a = np.array(Image.open(body / f"{v}_0.png").convert("RGBA"))
            a = duelist_west(a) if v == "W" else duelist_north(a)
            tl, tr, bl, br, folds, behind, seed = DUEL_CAPE[v]
            hand_cloak(a, tl, tr, bl, br, folds, behind, seed, ramp=CRIMSON_FAR if v == "W" else CRIMSON, gold=GILT_FAR if v == "W" else GILT)
            if v == "W":
                a = duelist_west_plume(a)
                # The construction study read west as lit from the wrong side (the side toward the light 16% darker:
                # a dark hat upper left, a bright gilt skirt and cape lower right). His clothes are shaded across the
                # figure, a little lighter toward the upper left and darker toward the lower right; skin, steel and
                # the outline are left alone.
                ys, xs = np.nonzero(a[..., 3])
                lo, hi = (xs + ys).min(), (xs + ys).max()
                for y, x in zip(ys, xs):
                    c = a[y, x, :3].astype(int)
                    if c.sum() < 110 or (c[0] > 200 and c[1] > 150 and c[2] > 110) or (abs(c[0] - c[2]) < 50 and c[2] > 150):
                        continue
                    t = (x + y - lo) / (hi - lo)
                    a[y, x, :3] = np.clip(c * (1.14 - 0.38 * t), 0, 255).astype(np.uint8)
        a = close_holes(a)
        Image.fromarray(a).save(out / f"{v}_0.png")
        row[:, i * 70:i * 70 + 64] = a
        ys, xs = np.nonzero(a[..., 3])
        print(v, "box", xs.min(), ys.min(), xs.max(), ys.max())
    M.film([row, row], out / "film_four_stand.png", 600, z=3, title="The Gilded Duelist standing: east, south, north, west")
    return out


def gilded_duelist():
    base = duelist_face(load("gilded_duelist"))
    r, g, b = (base[..., i].astype(int) for i in range(3))
    yy, xx = np.indices(base.shape[:2])
    red = (base[..., 3] > 0) & (r > 90) & (g < 130) & (b < 140) & (r - g > 50)
    plume = red & (yy < 36) & (xx < 34)
    cape = red & (yy > 44) & (xx < 41)
    blade = [(x, 47 - (x - 51) // 3) for x in range(51, 63)]
    frames = []
    for f in range(N):
        a = sway(base, plume, f, 2.2, "x", wave=5.0, axis="y", anchor=34)       # the plume nods along its length
        a = duelist_cape(a, cape, f)                                # the cape: one drawn shape in every frame, its hem swinging
        if f < 6:                                                 # Jay: "the flash of the sword needs to calm down some": a short
            i = f * 2                                             # pale glint two pixels long slides up the blade's edge, one
            for k in (0, 1):                                      # pixel thick, and ends in a single small spark at the point
                if 0 <= i + k < len(blade):
                    x, y = blade[i + k]
                    if a[y, x, 3] > 0:
                        a[y, x] = (226, 236, 250, 255)
        twinkle(a, 61, 44, (0, 0, 0, 0, 0, 1, 2, 1)[f])
        for i, (x, y) in enumerate(((39, 47), (48, 60))):          # the gold catches the light in turn
            twinkle(a, x, y, (0, 1, 2, 1, 0, 0, 0, 0)[(f + i * 2) % N], core=(255, 255, 236, 255), ray=(255, 232, 140, 255), only_on=True)
        frames.append(a)
    return M.write("gilded_duelist_live", frames, "The Gilded Duelist (cooler), with both addons: plume, cape and blade", 120)


def snowman_suit():
    base = load("snowman_suit")
    r, g, b = (base[..., i].astype(int) for i in range(3))
    yy, xx = np.indices(base.shape[:2])
    scarf = (base[..., 3] > 0) & (r > 110) & (g < 120) & (b < 120) & (r - g > 60) & (xx < 40) & (yy > 40)
    rnd = random.Random(11)
    flakes = [(rnd.uniform(26, 50), rnd.uniform(0, 1), rnd.uniform(0, 6.3), 1) for _ in range(6)]
    frames = []
    for f in range(N):
        a = sway(base, scarf, f, 2.0, "y", wave=4.0, axis="x", anchor=40)      # the scarf's tail flaps
        for (x0, u0, ph, big) in flakes:                          # he sheds snow as he goes
            u = (u0 + f / N) % 1.0
            x, y = round(x0 - 4 * u + 1.5 * math.sin(ph + u * 6)), round(14 + u * 26)     # snow stays on or above him: none reaches the ground,
            if u > 0.8 and (x + y) % 2:                                                    # which belongs to a trail or footprints
                continue
            if 0 <= x < 63 and 0 <= y < 63 and a[y, x, 3] == 0:
                M.put(a, x, y, WHITE)
                if big and a[y, x + 1, 3] == 0 and a[y + 1, x, 3] == 0:
                    M.put(a, x + 1, y, (214, 228, 250, 255)); M.put(a, x, y + 1, (214, 228, 250, 255))
        frames.append(a)
    return M.write("snowman_suit_live", frames, "The Snowman Suit (funny): scarf flapping, snow shedding", 130)


def _largest(mask):
    """The biggest joined patch of a mask (the scarf and its tail, not the hat band)."""
    seen = np.zeros_like(mask)
    best = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, comp = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            comp.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < 64 and 0 <= xx < 64 and mask[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
        if len(comp) > len(best):
            best = comp
    out = np.zeros_like(mask)
    for y, x in best:
        out[y, x] = True
    return out


def snowman_frame(base, f, flakes):
    """One frame of the Snowman's live motion on ANY view or walk frame: the scarf (found by its colour, with its own
    outline) flaps from where it is tied, and he sheds a little snow that stays above him."""
    r, g, b = (base[..., i].astype(int) for i in range(3))
    solid = base[..., 3] > 0
    scarf = _largest(solid & (r > 110) & (g < 120) & (b < 120) & (r - g > 60))
    a = base
    if scarf.sum() > 12:
        ys, xs = np.nonzero(scarf)
        hat = solid & (r + g + b < 200) & (np.indices(base.shape[:2])[0] < ys.mean())
        hy, hx = (np.nonzero(hat)[0].mean(), np.nonzero(hat)[1].mean()) if hat.any() else (ys.min(), xs.mean())
        k = int(np.argmin((ys - hy) ** 2 + (xs - hx) ** 2))         # where it is tied: the end nearest the hat
        if xs.max() - xs.min() >= ys.max() - ys.min():
            a = sway(base, scarf, f, 2.0, "x", wave=4.0, axis="y", anchor=int(xs[k]))
        else:
            a = sway(base, scarf, f, 2.0, "y", wave=4.0, axis="x", anchor=int(ys[k]))
    else:
        a = base.copy()
    ys, xs = np.nonzero(solid)
    top, mid = ys.min(), (ys.min() + ys.max()) // 2
    for (x0, u0, ph, big) in flakes:
        u = (u0 + f / N) % 1.0
        x = round(xs.min() + (x0 - 26) / 24 * (xs.max() - xs.min()) - 4 * u + 1.5 * math.sin(ph + u * 6))
        y = round(max(1, top - 8) + u * (mid - max(1, top - 8)))
        if u > 0.8 and (x + y) % 2:
            continue
        if 0 <= x < 63 and 0 <= y < 63 and a[y, x, 3] == 0:
            M.put(a, x, y, WHITE)
            if big and a[y, x + 1, 3] == 0 and a[y + 1, x, 3] == 0:
                M.put(a, x + 1, y, (214, 228, 250, 255)); M.put(a, x, y + 1, (214, 228, 250, 255))
    return a


def snowman_views():
    """The Snowman Suit in all four directions, standing and walking, with his live motion in every frame."""
    src = ROOT / "art" / "output" / "shop_snowman_suit" / "frames"
    rnd = random.Random(11)
    flakes = [(rnd.uniform(26, 50), rnd.uniform(0, 1), rnd.uniform(0, 6.3), 1) for _ in range(6)]
    d = M.OUT / "snowman_suit_live"
    for kind in ("stand", "walk"):
        four = []
        for f in range(N):
            row = np.zeros((64, 4 * 70, 4), np.uint8)
            for i, v in enumerate("ESNW"):
                base = np.array(Image.open(src / (f"{v}_0.png" if kind == "stand" else f"{v}_{f + 1}.png")).convert("RGBA"))
                a = snowman_frame(base, f, flakes)
                (d / v).mkdir(parents=True, exist_ok=True)
                Image.fromarray(a).save(d / v / f"{kind}_{f:02d}.png")
                row[:, i * 70:i * 70 + 64] = a
            four.append(row)
        M.film(four, d / f"film_four_{kind}.png", 130 if kind == "stand" else 100, z=3, title=f"The Snowman Suit, {'standing' if kind == 'stand' else 'walking'}: east, south, north, west")
        M.strip(four, d / f"sheet_four_{kind}.png", z=1, title=f"The Snowman Suit, {'standing' if kind == 'stand' else 'walking'}")
    return d


def starweaver(fit=False):
    """fit=True: the robe rebuilt to sit inside the frame (lead, 2026-12-26: the approved east's hem and trailing cloth
    were cut by the frame's edge); the same stars lighting in turn, and her stardust now stays beside her, off the ground."""
    base = np.array(Image.open(ROOT / "art" / "shop" / "out" / "starweaver2" / "E_0.png").convert("RGBA")) if fit else load("starweaver")
    stars = [(38, 46), (43, 49), (41, 53), (47, 56), (52, 55), (56, 58), (53, 61)] if fit else [(35, 47), (40, 51), (35, 55), (40, 59), (47, 56), (52, 54), (55, 58)]
    hx, hy = (48, 50) if fit else (47, 49)
    rnd = random.Random(9)
    dust = [(rnd.uniform(24, 34), rnd.uniform(0, 1), rnd.uniform(0, 6.3)) for _ in range(7)]
    HALO = (255, 244, 190, 255)
    frames = []
    for f in range(N):
        a = base.copy()
        for i, (x, y) in enumerate(stars):                        # the constellations light star by star, then all together
            s = (1, 2, 3, 2)[(f - i) % 4] if f < 6 else 3
            twinkle(a, x, y, s, ray=(190, 212, 255, 255), only_on=True)
        if f in (2, 3, 4):                                        # the moon on her brow swells with light
            ys, xs = np.nonzero((base[..., 0] > 240) & (base[..., 1] > 240) & (base[..., 2] > 200) & (np.indices(base.shape[:2])[0] < 32))
            for y, x in zip(ys, xs):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if a[y + dy, x + dx, 3] == 0 or tuple(a[y + dy, x + dx][:3]) == (16, 12, 24):
                        if a[y + dy, x + dx, 3] == 0 and (x + dx + y + dy + f) % 2 == 0:
                            M.put(a, x + dx, y + dy, HALO)
        s = (1, 2, 3, 3, 2, 1, 1, 2)[f]                           # the star in her hand turns and flares
        twinkle(a, hx, hy, s + 0, ray=(255, 255, 255, 255) if f % 2 else (200, 220, 255, 255))
        if s == 3:
            for dx, dy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
                M.put(a, hx + dx, hy + dy, (200, 220, 255, 255))
        for (x0, u0, ph) in dust:                                 # stardust sifts from the star-cloth
            u = (u0 + f / N) % 1.0
            x, y = round(x0 - 5 * u + math.sin(ph + u * 6)) + (6 if fit else 0), round(42 + u * (9 if fit else 20))
            if a[y, x, 3] == 0 and not (fit and u > 0.75 and (x + y) % 2):
                M.put(a, x, y, WHITE if u < 0.5 else (170, 196, 255, 255))
        frames.append(a)
    return M.write("starweaver2_live" if fit else "starweaver_live", frames, "The Starweaver (pretty): stars that light in turn", 140)


ALL = {"duelist_views": duelist_views, "ashen_views": ashen_views, "ashen_walk": ashen_walk, "ashen_knight": ashen_knight, "frostpelt_hunter": frostpelt_hunter, "gilded_duelist": gilded_duelist, "starweaver": starweaver, "snowman_suit": snowman_suit, "ashen_helms": ashen_helms, "snowman_views": snowman_views, "starweaver_fit": lambda: starweaver(True)}

if __name__ == "__main__":
    for k in (sys.argv[1:] or list(ALL)):
        print(ALL[k]())
