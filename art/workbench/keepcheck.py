"""The keep check: a correction to art Jay has approved changes only the part he named.

  python art/workbench/keepcheck.py <approved.png> <new.png> --box x0 y0 x1 y1
  python art/workbench/keepcheck.py --plant        (proves it catches a change outside the box)

The box is the part he named (a face, a hoof), edges included. Any pixel changed outside it fails.
"""
import argparse, sys
import numpy as np
from PIL import Image


def outside(old, new, box):
    if old.shape != new.shape:
        raise SystemExit("keepcheck: FAIL, the two pictures differ in size")
    old, new = old.astype(int).copy(), new.astype(int).copy()
    old[old[..., 3] == 0] = 0
    new[new[..., 3] == 0] = 0
    changed = np.abs(old - new).max(2) > 0
    x0, y0, x1, y1 = box
    out = changed.copy()
    out[y0:y1 + 1, x0:x1 + 1] = False
    return int(changed.sum()), out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("old", nargs="?")
    p.add_argument("new", nargs="?")
    p.add_argument("--box", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"))
    p.add_argument("--plant", action="store_true")
    a = p.parse_args()
    if a.plant:
        old = np.full((64, 64, 4), 200, np.uint8)
        good, bad = old.copy(), old.copy()
        good[10, 10] = bad[40, 40] = (1, 2, 3, 255)
        ok = not outside(old, good, (8, 8, 12, 12))[1].any() and outside(old, bad, (8, 8, 12, 12))[1].sum() == 1
        print("keepcheck plant:", "ok" if ok else "FAIL")
        return 0 if ok else 1
    if not (a.old and a.new and a.box):
        p.error("give the approved picture, the new one and --box")
    load = lambda f: np.array(Image.open(f).convert("RGBA"))
    total, out = outside(load(a.old), load(a.new), a.box)
    if out.any():
        ys, xs = np.where(out)
        print("keepcheck: FAIL, %d of %d changed pixels lie outside the part he named (x %d-%d, y %d-%d)"
              % (len(xs), total, xs.min(), xs.max(), ys.min(), ys.max()))
        return 1
    print("keepcheck: ok, %d pixels changed, all inside the part he named" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
