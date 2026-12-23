"""pixelize with a part map: every frame also saved (parts_<D>_<F>.npy; the standing one also as parts_<D>.npy) as which part owns each pixel
(parts_<D>.npy + parts.json), for the leg check. Same canvas offset as the frame."""
import json
import numpy as np
import pixelize


class Creature(pixelize.Creature):
    def frame(self, d, f):
        im = super().frame(d, f)
        if True:                                       # every frame (the apron hand pass needs the walk frames too)
            part = self.shrink(*self.load(d, f))[0].astype(np.uint8)
            dx, dy = self.meta.get("canvas_offset", [0, 0])
            if dx or dy:
                sh = np.zeros_like(part)
                sh[max(dy, 0):part.shape[0] + min(dy, 0), max(dx, 0):part.shape[1] + min(dx, 0)] = \
                    part[max(-dy, 0):part.shape[0] - max(dy, 0), max(-dx, 0):part.shape[1] - max(dx, 0)]
                part = sh
            out = self.dir / "frames"
            out.mkdir(exist_ok=True)
            np.save(out / f"parts_{d}_{f}.npy", part)
            if f == 0:
                np.save(out / f"parts_{d}.npy", part)
            (out / "parts.json").write_text(json.dumps(self.parts))
        return im
