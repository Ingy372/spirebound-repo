"""look.py <key> <frame> [frame ...] [--z 4] [--box x0 y0 x1 y1]: chosen frames of a built piece enlarged on grey, for the artist to read."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
a = sys.argv[1:]
z = int(a[a.index("--z") + 1]) if "--z" in a else 4
box = [int(v) for v in a[a.index("--box") + 1:a.index("--box") + 5]] if "--box" in a else None
key = a[0]; idx = [int(v) for v in a[1:] if v.isdigit() and (("--z" not in a or a.index(v) < a.index("--z")) and ("--box" not in a or a.index(v) < a.index("--box")))]
import importlib
sys.path.insert(0, str(Path(__file__).parent))
import kit
mod, name = key.split(".")
m = importlib.import_module(mod)
frames, alone, ms = m.FX[name][1]()
tiles = []
for i in idx:
    f = frames[i % len(frames)]
    if box: f = f[box[1]:box[3], box[0]:box[2]]
    t = Image.new("RGBA", (f.shape[1], f.shape[0]), kit.GREY); t.alpha_composite(Image.fromarray(np.ascontiguousarray(f)))
    tiles.append(t.resize((t.width * z, t.height * z), Image.NEAREST))
W = sum(t.width + 4 for t in tiles)
im = Image.new("RGBA", (W, tiles[0].height), kit.PANEL)
x = 0
for t in tiles:
    im.paste(t, (x, 0)); x += t.width + 4
im.save(kit.OUT / "_look.png"); print(im.size)
