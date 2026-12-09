"""The camera ladder's renders (runs inside Blender, no window): one of our 3D creature models, standing, seen
through a ladder of cameras. Used by `camera.py ladder`; nobody runs it by hand.

  blender -b --factory-startup --python art/workbench/ladder_render.py -- <model> <out_dir> <rungs.json>

rungs.json: [{"rung": "A", "kind": "tilt", "elevation": 35}, {"rung": "F", "kind": "oblique", "shear": 0.71}, ...]
For each rung and direction (N E S W) it writes <out_dir>/<rung>_<D>_id.png (which part each pixel is) and
<rung>_<D>_normal.png (which way the surface faces, world space), at the pipeline's 4x supersample on a 4-tile
canvas, plus meta.json (parts, and the matrix each rung applies so the normals can be read back).
  tilt     an orthographic camera tilted down by `elevation` degrees, looking north; no stretch, no lean
  oblique  Tibia's map rule: the camera looks straight down and height slides up and left by `shear` per unit
"""
from __future__ import annotations

import importlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE.parent
sys.path.insert(0, str(ART / "pipeline"))
sys.path.insert(0, str(ART / "models"))

import bpy  # noqa: E402
from mathutils import Matrix  # noqa: E402

import rig  # noqa: E402
from shapes import Model  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    name, out, rungs = argv[0], Path(argv[1]), json.loads(Path(argv[2]).read_text())
    out.mkdir(parents=True, exist_ok=True)
    creature = importlib.import_module(name)
    rig.VIEW_TILES, rig.CAM_SHIFT_X, rig.CAM_SHIFT_Y = 4.0, 0.0, 0.0
    meta = {"model": name, "parts": creature.PARTS, "supersample": rig.SUPERSAMPLE, "view_tiles": rig.VIEW_TILES,
            "rungs": {}}
    for r in rungs:
        scene = rig.reset_scene()
        if r["kind"] == "tilt":
            rig.ELEVATION = float(r["elevation"])
            cam = rig.add_camera(scene, "tilt")
            root, facing = rig.add_world_root(scene, 0.0, "tilt")
            root.scale = (1.0, 1.0, 1.0)                       # no ground stretch: a plain tilted camera
            facing.matrix_parent_inverse = Matrix.Identity(4)
            linear = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        else:
            k = float(r["shear"])
            cam = rig.add_camera(scene, "oblique")
            root, facing = rig.add_world_root(scene, k, "oblique")
            linear = [[1, 0, -k], [0, 1, k], [0, 0, 1]]
        size = getattr(creature, "SIZE", 1.0)
        holder = bpy.data.objects.new("CreatureSize", None)
        holder.parent = facing
        holder.scale = (size, size, size)
        scene.collection.objects.link(holder)
        model = creature.build(Model, holder)
        mat_normal = rig.normal_material()
        layer = scene.view_layers[0]
        for d in rig.ORDER:
            rig.set_direction(facing, d, 0.0)
            creature.pose(model, None)
            bpy.context.view_layer.update()
            cam_inv = cam.matrix_world.inverted()
            creature.assign_depth_parts(model, lambda p: -(cam_inv @ p).z)
            for pname, mat in (("id", None), ("normal", mat_normal)):
                layer.material_override = mat
                scene.render.filepath = str(out / f"{r['rung']}_{d}_{pname}.png")
                bpy.ops.render.render(write_still=True)
            layer.material_override = None
        meta["rungs"][r["rung"]] = dict(r, linear=linear)
        print(f"rendered rung {r['rung']}")
    (out / "meta.json").write_text(json.dumps(meta, indent=1))


main()
