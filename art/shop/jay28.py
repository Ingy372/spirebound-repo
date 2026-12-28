"""Jay's corrections of 28 December 2026 to three approved live outfits (art/JAY_SAID.md). Each starts from the
builder that made the loop he saw, changes only the part he named, and is compared frame by frame with the file he
saw (art/workbench/keepcheck.py).

  python art/shop/jay28.py duelist | hunter | starweaver
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import faces_east as FE          # noqa: E402
import holes                     # noqa: E402
import motion as M               # noqa: E402
import outfit_motion as OM       # noqa: E402

OUT = HERE / "out"
N = OM.N
GREY = (128, 128, 128, 255)
DARK = (24, 18, 20, 255)


def keep(old, new, boxes):
    """keepcheck with more than one named part: every changed pixel must lie inside one of the boxes. The tool takes
    one box, so it is run on a copy of the new picture in which the other boxes are put back as they were."""
    lines = []
    a, b = np.array(Image.open(old).convert("RGBA")), np.array(Image.open(new).convert("RGBA"))
    for i, box in enumerate(boxes):
        c = b.copy()
        for j, (x0, y0, x1, y1) in enumerate(boxes):
            if j != i:
                c[y0:y1 + 1, x0:x1 + 1] = a[y0:y1 + 1, x0:x1 + 1]
        tmp = OUT / "_keep.png"
        Image.fromarray(c).save(tmp)
        r = subprocess.run([sys.executable, str(ROOT / "art" / "workbench" / "keepcheck.py"), str(old), str(tmp), "--box", *map(str, box)], capture_output=True, text=True)
        lines.append(r.stdout.strip())
        tmp.unlink()
    return lines


def pieces(a):
    """How many separate islands of pixels a frame holds: a part left behind, or an outline standing by itself, is one more."""
    solid = a[..., 3] > 0
    seen = np.zeros_like(solid)
    n = 0
    for y, x in zip(*np.nonzero(solid)):
        if seen[y, x]:
            continue
        n += 1
        stack = [(y, x)]
        seen[y, x] = True
        while stack:
            cy, cx = stack.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = cy + dy, cx + dx
                    if 0 <= yy < 64 and 0 <= xx < 64 and solid[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True
                        stack.append((yy, xx))
    return n


def write(name, frames, ms, saw, boxes, title):
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    out = set()
    nold = len(list(saw.glob("f_*.png")))                           # a longer loop is compared with the loop he saw, played round again
    for i, fr in enumerate(frames):
        Image.fromarray(fr).save(d / f"f_{i:02d}.png")
        Image.fromarray(fr).save(d / f"E_{i}.png")
        out.update(keep(saw / f"f_{i % nold:02d}.png", d / f"f_{i:02d}.png", boxes))
    Image.fromarray(np.ascontiguousarray(frames[0].transpose(1, 0, 2))).save(d / "S_0.png")
    for v in "NW":
        if (saw / f"{v}_0.png").exists():
            Image.open(saw / f"{v}_0.png").save(d / f"{v}_0.png")
    olds = [np.array(Image.open(saw / f"f_{i % nold:02d}.png").convert("RGBA")) for i in range(len(frames))]
    g = []
    for o, fr in zip(olds, frames):                                # the loop he saw beside the corrected one: game size, then three times
        t = Image.new("RGBA", (2 * (64 + 12 + 192) + 24, 192), GREY)
        for k, pic in enumerate((o, fr)):
            x = k * (64 + 12 + 192 + 24)
            t.alpha_composite(Image.fromarray(pic), (x, 0))
            t.alpha_composite(Image.fromarray(pic).resize((192, 192), Image.NEAREST), (x + 76, 0))
        g.append(t)
    g[0].save(d / "film.png", save_all=True, append_images=g[1:], duration=ms, loop=0)
    cols = min(len(frames), 8)
    rows = (len(frames) + cols - 1) // cols
    sh = Image.new("RGBA", (cols * 196 + 4, rows * 196 + 4), GREY)
    for i, fr in enumerate(frames):
        sh.alpha_composite(Image.fromarray(fr).resize((192, 192), Image.NEAREST), (4 + (i % cols) * 196, 4 + (i // cols) * 196))
    sh.save(d / "sheet.png")
    print(f"{name}: {title}; {len(frames)} frames of {ms} ms")
    print("  keep check against the loop he saw, every frame:", sorted(out))
    print("  separate pieces in each frame (1 = nothing stands apart from the figure):", [pieces(fr) for fr in frames])
    return d


# ------------------------------------------------------------------------------------------------ the Gilded Duelist
R = [(92, 14, 26, 255), (140, 22, 36, 255), (186, 36, 48, 255), (222, 70, 76, 255)]


def plume(base, mask, f):
    """Jay: "there a time at the base of the feather as it waves that it has a flat red line thats super visable. if we
    could blend it just a touch better". The old sway moved every column up and down by the same swing, so once a loop
    the feather's own arch was cancelled and it lay as one straight bar, with a hard step where the moving part met
    the part pinned at the hat. Now the swing grows smoothly from nothing at the hat, and it swings between the rest
    arch and a deeper droop, never upward past the arch, so the feather keeps its curve in every frame."""
    a = base.copy()
    solid = base[..., 3] > 0
    isdark = solid & (base[..., :3].astype(int).sum(axis=2) < 150)
    other = solid & ~isdark & ~mask

    def grow(m):
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        return g
    mask = mask | (isdark & grow(mask) & ~grow(other))
    ys, xs = np.nonzero(mask)
    root = xs.max()
    a[mask] = 0
    for y, x in zip(ys, xs):
        d = root - x
        ramp = (d / 22.0) ** 1.6
        k = round(2.6 * ramp * (0.55 + 0.75 * math.sin(2 * math.pi * f / N - d / 9.0)))
        if 0 <= y + k < 64:
            a[y + k, x] = base[y, x]
    for y, x in zip(ys, xs):                                      # a pixel the feather has left, shut in by the figure, is closed
        if a[y, x, 3] == 0:
            nb = [a[y + dy, x + dx] for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if sum(1 for q in nb if q[3] > 0) >= 3:
                reds = [q for q in nb if q[3] and int(q[0]) > 90 and int(q[0]) - int(q[1]) > 50]
                a[y, x] = reds[0] if len(reds) >= 3 else DARK
    return a


def cape(a, old, f):
    """Jay: "the cape is waving, but there is a part of the cape that is left behind. can we map the flowing cape one
    solid piece that waves". The cape was a lit strip whose hem swung beside a dark strip that never moved. It is one
    cloth now: hung from the shoulder, both its edges and every fold riding the same wave, which starts small at the
    shoulder and grows to the hem."""
    a = a.copy()
    a[old] = 0
    inside = np.zeros(a.shape[:2], bool)
    for y in range(42, 62):
        t = (y - 42) / 19.0
        off = 2.3 * (t ** 1.3) * math.sin(2 * math.pi * f / N - 1.9 * t)
        left = 32.4 - 5.6 * t + off
        right = 35.4 + 3.2 * t + off * 0.8
        for x in range(int(math.floor(left)), int(math.ceil(right)) + 1):
            if left <= x <= right and a[y, x, 3] == 0:
                u = (x - left) / max(1e-6, right - left)
                tone = 3 if u < 0.14 else 2 if u < 0.48 else 1 if u < 0.8 else 0
                for fold in (0.33, 0.62):                             # two folds, carried by the cloth
                    if t > 0.2 and abs(u - fold) < 0.5 / max(3.0, right - left):
                        tone = max(0, tone - 1)
                a[y, x] = R[tone]
                inside[y, x] = True
    ys, xs = np.nonzero(inside)
    hem = ys.max()
    for y, x in zip(ys, xs):                                        # the gold lining shows along the hem's back corner
        if y == hem and x >= xs[ys == hem].max() - 1:
            a[y, x] = (214, 160, 40, 255)
    for y, x in zip(ys, xs):                                        # one outline round the whole cloth
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if a[y + dy, x + dx, 3] == 0:
                a[y + dy, x + dx] = DARK
    for comp in holes.enclosed(a):                                  # no ground shows between cape and coat
        for x, y in comp:
            a[y, x] = R[0]
    return a


def duelist():
    base = OM.duelist_face(OM.load("gilded_duelist"))
    r, g, b = (base[..., i].astype(int) for i in range(3))
    yy, xx = np.indices(base.shape[:2])
    solid = base[..., 3] > 0
    red = solid & (r > 90) & (g < 130) & (b < 140) & (r - g > 50)
    maroon = solid & (r > g + 25) & (b < 90) & (g < 60)
    isdark = solid & (r + g + b < 150)
    feather = red & (yy < 36) & (xx < 34)
    old = ((red | maroon) & (yy >= 43) & (xx <= 38) & ~((yy < 48) & (xx > 33))) | ((isdark | red | maroon) & (yy >= 49) & (xx <= 38) & (xx >= 28))
    blade = [(x, 47 - (x - 51) // 3) for x in range(51, 63)]
    P = FE.PIECES["gilded_duelist_noble"]
    frames = []
    for f in range(N):
        a = plume(base, feather, f)
        a = cape(a, old, f)
        if f < 6:                                                   # the blade's glint and the gold's, exactly as they were
            i = f * 2
            for k in (0, 1):
                if 0 <= i + k < len(blade):
                    x, y = blade[i + k]
                    if a[y, x, 3] > 0:
                        a[y, x] = (226, 236, 250, 255)
        OM.twinkle(a, 61, 44, (0, 0, 0, 0, 0, 1, 2, 1)[f])
        for i, (x, y) in enumerate(((39, 47), (48, 60))):
            OM.twinkle(a, x, y, (0, 1, 2, 1, 0, 0, 0, 0)[(f + i * 2) % N], core=(255, 255, 236, 255), ray=(255, 232, 140, 255), only_on=True)
        frames.append(FE.patch(a, P))
    return write("gilded_duelist_noble_2", frames, 120, OUT / "gilded_duelist_noble", [(8, 18, 36, 37), (22, 41, 41, 63)],
                 "The Gilded Duelist: the feather keeps its arch, the cape is one cloth")


# ------------------------------------------------------------------------------------------------ the Frostpelt Hunter
DEEP, BRIGHT = np.array([34, 62, 124]), np.array([126, 214, 255])
# The breath, frame by frame: a small round cloud, (centre x, centre y, radius, how thinned). It leaves the mouth, passes
# in front of his collar and rises into the air; in front of him it has a cool blue-grey rim so it shows on white fur.
BREATH = {2: (40.5, 39.5, 1.0, 0), 3: (42.0, 38.0, 1.5, 0), 4: (44.0, 36.0, 2.1, 0), 5: (46.0, 34.5, 2.4, 1), 6: (48.0, 33.0, 2.4, 2)}
RIM, BODY, HEART = (118, 150, 200), (196, 216, 242), (246, 251, 255)


def breath(a, f, skin):
    # Jay, 2026-12-28 (second set): "the rate the breathing can be slowed some". The loop is sixteen frames now: the
    # pelt's lines brighten and fade twice, exactly as he approved, and he breathes out once, the cloud taking ten
    # frames to rise where it took five, with six frames of rest before the next breath.
    if not 3 <= f <= 12:
        return
    st = min(6.0, 2 + (f - 3) / 2)
    i0 = int(st)
    i1 = min(6, i0 + 1)
    u = st - i0
    cx, cy, rad = (BREATH[i0][j] * (1 - u) + BREATH[i1][j] * u for j in range(3))
    thin = BREATH[i0][3]
    if f == 12:
        cy -= 1
    for y in range(int(cy - rad - 1), int(cy + rad + 2)):
        for x in range(int(cx - rad - 1), int(cx + rad + 2)):
            d = math.hypot(x - cx, (y - cy) * 1.15)
            if d > rad + 0.25 or (x, y) in skin:
                continue
            if thin == 1 and (x + 2 * y) % 3 == 0 and d > rad * 0.55:                       # it thins: its edge breaks up
                continue
            if thin == 2 and (int(x - cx), int(y - cy)) not in ((-1, 1), (1, 0), (0, -2)):  # the last of it: three specks, not in a row
                continue
            tone = RIM if d > rad - 0.75 and thin == 0 else BODY if d > rad * 0.4 or thin else HEART
            a[y, x] = (*(BODY if thin and tone == RIM else tone), 255)


def hunter():
    """Jay: "i see a single line coming off him in the gif. lets remove that. i also see blue lines dancing ... lets give
    it dark blue lines that get bright and fade. lets also give the hunter a small "breath" that is visable from him
    being cold". The single line was the old breath, a row of lone pixels; it is gone. The light that ran along the
    pelt's edge is now lines of dark blue that stay where they are and brighten and fade together. The breath is a
    small cloud that forms at his mouth, swells as it drifts up and forward, and thins away."""
    base = OM.load("frostpelt_hunter")
    r, g, b = (base[..., i].astype(int) for i in range(3))
    solid = base[..., 3] > 0
    yy, xx = np.indices(base.shape[:2])
    ice = solid & (r < 160) & (g > 190) & (b > 230)
    dark = solid & (r + g + b < 150)
    pale = solid & (r > 190) & (g > 200) & (b > 215)
    near = np.zeros_like(solid)
    for dy, dx in ((0, -1), (1, 0), (1, -1)):
        near |= np.roll(np.roll(dark, -dy, 0), -dx, 1)
    edge = pale & near & (xx < 37) & (yy > 37)
    P = FE.PIECES["frostpelt_hunter_citizen"]
    frames = []
    for f in range(2 * N):
        a = base.copy()
        t = 0.5 + 0.5 * math.sin(2 * math.pi * f / N)               # every line together: no running, no dancing
        t = t * t * (3 - 2 * t)
        for y, x in zip(*np.nonzero(edge)):
            a[y, x, :3] = (DEEP * (1 - t) + BRIGHT * t).astype(np.uint8)
        k = 0.5 + 0.5 * math.sin(2 * math.pi * f / N)               # the hood's eyes, as they were
        for y, x in zip(*np.nonzero(ice)):
            a[y, x, :3] = (np.array([40, 120, 200]) * (1 - k) + np.array([230, 250, 255]) * k).astype(np.uint8)
            if k > 0.8:
                for dy, dx in ((0, -1), (-1, 0)):
                    if pale[y + dy, x + dx]:
                        a[y + dy, x + dx, :3] = OM.np.array([120, 220, 255])
        a = FE.patch(a, P)
        skin = {(x, y) for y in range(34, 44) for x in range(33, 40) if tuple(int(v) for v in a[y, x, :3]) in set(P["skin"]) | {FE.EYE}}
        breath(a, f, skin)
        for comp in holes.enclosed(a):                              # no speck of ground shut in between the cloud and his hood
            for hx, hy in comp:
                if 38 <= hx <= 54 and 28 <= hy <= 41:
                    a[hy, hx] = (*BODY, 255)
        frames.append(a)
    return write("frostpelt_hunter_citizen_2", frames, 130, OUT / "frostpelt_hunter_citizen", [(18, 36, 37, 63), (38, 28, 54, 41), (26, 20, 40, 34)],
                 "The Frostpelt Hunter: fixed dark blue lines that brighten and fade, a small breath")


# ------------------------------------------------------------------------------------------------ the Starweaver
def starweaver():
    """Jay: "yep to busy, the 6 stars connecting is to much ... the shooting star towards the end is a bit much as well.
    i think the light twinkle that happens as the orbiting sparks pop out if good, the orbiting sparks are good, and
    if we can borrow the effect at the end as the 6 connected stars die. i would like to put that on the orbiting
    sparks towards the end as they are disappearing". The constellation and the shooting star are not drawn. The two
    orbiting stars go round as they did for frames 0 to 12; at 13 each falls apart into sparks that drop away (the
    constellation's ending), and they are away through the dark beat and the wave until the loop starts over."""
    import starweaver_live3 as S3
    L = S3.L
    base = np.array(Image.open(L.SRC / "E_0.png").convert("RGBA"))
    S = L.stars(base)
    path = []
    for p_, q in zip(S, S[1:]):
        path += L.line(p_, q)[:-1]
    path.append(S[-1])
    rng = np.random.default_rng(11)                                    # the hem's stars, exactly as in the loop he saw
    edge = [(x, y) for y in range(55, 62) for x in range(42, 58) if base[y, x, 3] and not base[y, x - 1, 3]] + [(x, 60) for x in range(48, 57) if base[59, x, 3]]
    hem = []
    for j in range(S3.N):
        x, y = edge[int(rng.integers(len(edge)))]
        hem.append((x - 1, y, -rng.uniform(0.8, 1.6), -rng.uniform(0.4, 1.2), j))
    frames = [S3.frame(base, L.frame(base, f, S, path, hem), f, S, con=False, shoot=False, die=True) for f in range(S3.N)]
    for a in frames:
        for patch in holes.enclosed(a):
            if len(patch) == 1:
                (x, y), = patch
                a[y, x] = (*S3.BLUE, 255)
    saw = OUT / "starweaver_live3"
    d = OUT / "starweaver_live4"
    d.mkdir(exist_ok=True)
    olds = [np.array(Image.open(saw / f"f_{f:02d}.png").convert("RGBA")) for f in range(S3.N)]
    solid = base[..., 3] > 0
    for f, a in enumerate(frames):
        Image.fromarray(a).save(d / f"f_{f:02d}.png")
        Image.fromarray(a).save(d / f"E_{f}.png")
    for v in "SNW":
        Image.open(saw / f"{v}_0.png").save(d / f"{v}_0.png")
    print("starweaver_live4:", S3.N, "frames of", S3.MS, "ms")
    print("  pixels ON HER that differ from the frame he saw:", [int(((a != o).any(-1) & solid).sum()) for a, o in zip(frames, olds)])
    print("  pixels in the air that differ from the frame he saw:", [int(((a != o).any(-1) & ~solid).sum()) for a, o in zip(frames, olds)])
    print("  lit pixels in the air, he saw:", [int(((o[..., 3] > 0) & ~solid).sum()) for o in olds])
    print("  lit pixels in the air, now:   ", [int(((a[..., 3] > 0) & ~solid).sum()) for a in frames])
    DK = (34, 40, 34, 255)
    g = []
    for o, a in zip(olds, frames):
        t = Image.new("RGBA", (2 * (64 + 12 + 192) + 24, 192), DK)
        for k, pic in enumerate((o, a)):
            x = k * (64 + 12 + 192 + 24)
            t.alpha_composite(Image.fromarray(pic), (x, 0))
            t.alpha_composite(Image.fromarray(pic).resize((192, 192), Image.NEAREST), (x + 76, 0))
        g.append(t)
    g[0].save(d / "film.png", save_all=True, append_images=g[1:], duration=S3.MS, loop=0)
    sh = Image.new("RGBA", (8 * 196 + 4, 3 * 196 + 4), DK)
    for i, fr in enumerate(frames):
        sh.alpha_composite(Image.fromarray(fr).resize((192, 192), Image.NEAREST), (4 + (i % 8) * 196, 4 + (i // 8) * 196))
    sh.save(d / "sheet.png")


ALL = {"duelist": duelist, "hunter": hunter, "starweaver": starweaver}

if __name__ == "__main__":
    for k in sys.argv[1:]:
        ALL[k]()
