"""The camera ladder's renders (runs inside Blender, no window): one of our 3D creature models, standing, seen
through a ladder of cameras. Used by `camera.py ladder`; nobody runs it by hand.

  blender -b --factory-startup --python art/workbench/ladder_render.py -- <model> <out_dir> <rungs.json> [<body.json>]

body.json (optional, ladder only: the model file is not changed): {"spec": {setting: value, ...} merged over the
model's SPEC, "neck_scale": k (the neck's thickness), "drop": d (tiles: the legs shortened by d, everything above
lowered by d so the feet stay on the ground), "barrel_scale": k (the barrel, chest and croup made deeper and wider),
"leg_scale": k (leg and hoof thickness), "size": the whole creature's size (the model's SIZE),
"length_scale": k (the body shortened front to back), "far_shoulder": [forward, out] (tiles: where the far
foreleg leaves the body in a turned east or west view, moved that far forward and outward, so the leg shows as a leg
beside the chest and not as a sliver behind it; used with a rung's "stagger"), "scale_objects": {object name: [x, y, z]} (one of the model's pieces made
larger or smaller where it sits, e.g. the muzzle), "far_fore_stand": {"W": tiles} (the standing far forefoot moved that
far forward in that view only: the model stands with one forefoot ahead of the other, so east and west differ), "per_rung": {rung: {any of these}} (a rung's own
settings over the rest: a bigger or smaller pony, the head carried differently, for that camera only)}.
A rung may also carry "far_feet": {"E": [fore, hind], "W": [...]} (tiles forward (+) or back): that frame's far feet in
that view, so a far leg shows beside the near one, or goes behind it, where the Tibia look's leg count says so.

rungs.json: [{"rung": "A", "kind": "tilt", "elevation": 35}, {"rung": "F", "kind": "oblique", "shear": 0.71}, ...]
A rung may also carry (the turn ladder, Jay 2026-12-11: "the lift on the camera is right but it needs to shift a little
now. you can see 3 legs in the tibian horse and only 2 on ours"):
  "turn": degrees the creature is turned about the upright axis in its east and west views, positive = the head comes
          toward the viewer (south and north are not turned by it; "turn_sn" turns those, clockwise from above);
  "stagger": [fore, hind] in strides: in the east and west views the far fore and far hind feet stand that far
          forward (+) or back (-) of where the model puts them, so a far leg is not hidden exactly behind a near one;
  "like": the rung whose per_rung body settings it uses; "dirs": the directions to render (default all four).
  "t": a walk frame, 0..1 through the stride (the model's own walk), instead of the standing pose; the stagger is
          then left to the walk, the body's far shoulder setting stays.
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
from mathutils import Matrix, Vector  # noqa: E402

import rig  # noqa: E402
from shapes import Model  # noqa: E402


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    name, out, rungs = argv[0], Path(argv[1]), json.loads(Path(argv[2]).read_text())
    out.mkdir(parents=True, exist_ok=True)
    creature = importlib.import_module(name)
    body_all = json.loads(Path(argv[3]).read_text()) if len(argv) > 3 and argv[3] else {}
    base_spec, base_size = dict(creature.SPEC), getattr(creature, "SIZE", 1.0)

    def settings_for(rung):
        """The base settings with that rung's own overrides on top ("per_rung": {"G": {...}}); its "spec" merges."""
        b_ = {k: v for k, v in body_all.items() if k != "per_rung"}
        extra = body_all.get("per_rung", {}).get(rung, {})
        spec_ = dict(b_.get("spec", {}), **extra.get("spec", {}))
        b_.update({k: v for k, v in extra.items() if k != "spec"})
        b_["spec"] = spec_
        return b_

    def apply(body):
        sp = dict(base_spec)
        d = float(body.get("drop", 0.0))
        if d:
            for key in ("hip", "chest", "head", "snout_tip"):
                x, z = sp[key]
                sp[key] = (x, z - d)
            sp["leg_top_z"] = sp["leg_top_z"] - d
            sp["upper"], sp["lower"] = sp["upper"] - 0.52 * d, sp["lower"] - 0.48 * d
        L = float(body.get("length_scale", 1.0))
        if L != 1.0:                                       # a shorter, more compact body (front to back)
            for key in ("hip", "chest", "head", "snout_tip"):
                x, z = sp[key]
                sp[key] = (x * L, z)
            for key in ("front_x", "hind_x"):
                sp[key] = sp[key] * L
            for key in ("hip_r", "chest_r", "belly_r"):
                rx, ry, rz = sp[key]
                sp[key] = (rx * L, ry, rz)
        k = float(body.get("barrel_scale", 1.0))
        if k != 1.0:
            for key in ("hip_r", "chest_r", "belly_r"):
                rx, ry, rz = sp[key]
                sp[key] = (rx, ry * k, rz * k)
        k = float(body.get("leg_scale", 1.0))
        if k != 1.0:
            sp["leg_r"] = sp["leg_r"] * k
            sp["paw_r"] = tuple(v * k for v in sp["paw_r"])
            for key in ("shoulder_r", "haunch_r"):
                sp[key] = tuple(v * k for v in sp[key])
        sp.update({k_: tuple(v) if isinstance(v, list) else v for k_, v in body.get("spec", {}).items()})
        creature.SPEC = sp
        creature.SIZE = float(body.get("size", base_size))
        return float(body.get("neck_scale", 1.0))
    rig.VIEW_TILES, rig.CAM_SHIFT_X, rig.CAM_SHIFT_Y = 4.0, 0.0, 0.0
    meta = {"model": name, "body": body_all, "parts": creature.PARTS, "supersample": rig.SUPERSAMPLE, "view_tiles": rig.VIEW_TILES,
            "rungs": {}}
    for r in rungs:
        body_now = settings_for(r.get("like", r["rung"]))
        neck_k = apply(body_now)
        far_sh = body_now.get("far_shoulder") or [0.0, 0.0]
        turn, stagger = float(r.get("turn", 0.0)), r.get("stagger") or [0.0, 0.0]
        t_walk = r.get("t")                                 # a walk frame (0..1 through the stride), else standing
        if t_walk is not None:
            stagger = [0.0, 0.0]                            # the walk sets the feet itself; the far shoulder stays
        Q = getattr(creature, "Q", None)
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
        for oname, sc in (body_now.get("scale_objects") or {}).items():
            if oname in model.objects:
                o_ = model.objects[oname]                 # times the size the model gave it
                o_.scale = tuple(v * k_ for v, k_ in zip(o_.scale, sc))
        hind_k = float(body_now.get("hind_scale", 1.0))     # "hind_scale": the hind legs' thickness (gaskin and cannon)
        throat_k = float(body_now.get("throat_scale", 1.0))  # "throat_scale": the neck's head end against its base (a throat)
        if neck_k != 1.0 or hind_k != 1.0 or throat_k != 1.0:  # thicken the neck (or hind legs) where the model poses them
            orig = model.put_segment

            def put_segment(nm, a, b, r0, r1=None, *rest, _orig=orig, **kw):
                k_seg = neck_k if nm.startswith("neck") else hind_k if nm[:3] in ("hl_", "hr_") else 1.0
                if k_seg != 1.0:
                    r0 = r0 * k_seg
                    r1 = r1 * k_seg if r1 is not None else r1
                if nm == "neck2" and throat_k != 1.0 and r1 is not None:
                    r0, r1 = r0 * (1 + throat_k) / 2, r1 * throat_k      # the taper runs along the upper neck
                if nm == "neck" and throat_k != 1.0 and r1 is not None:
                    r1 = r1 * (1 + throat_k) / 2
                return _orig(nm, a, b, r0, r1, *rest, **kw) if r1 is not None else _orig(nm, a, b, r0, *rest, **kw)
            model.put_segment = put_segment
        mat_normal = rig.normal_material()
        layer = scene.view_layers[0]
        for d in r.get("dirs") or rig.ORDER:
            rig.set_direction(facing, d, 0.0)
            if turn and d in "EW":                              # east: clockwise from above brings the head south
                facing.rotation_euler.z += math.radians(-turn if d == "E" else turn)
            if r.get("turn_sn") and d in "SN":                  # south and north: "turn_sn" degrees, positive = clockwise
                facing.rotation_euler.z += math.radians(-float(r["turn_sn"]))   # from above, so a flank shows
            if Q is not None and (any(stagger) or any(far_sh)) and d in "EW":
                rot = facing.rotation_euler.to_matrix()          # the far side is the one further north on the ground
                stride, orig_leg = creature.SPEC.get("stride", 0.1), Q._leg

                def _leg(m_, s_, leg, top, foot, front, _o=orig_leg, _rot=rot, _st=stride, _fs=far_sh):
                    if (_rot @ Vector((0.0, top.y, 0.0))).y > 0:
                        foot = foot.copy()
                        foot.x += (stagger[0] if front else stagger[1]) * _st
                        ff = (r.get("far_feet") or {}).get(d)   # this frame's far feet in this view, tiles forward (+):
                        if ff:                               # [fore, hind], so a far leg shows beside the near one or not
                            foot.x += float(ff[0] if front else ff[1])
                        if front and t_walk is None:         # a view's own standing far forefoot, forward (+) or back
                            foot.x += float((body_now.get("far_fore_stand") or {}).get(d, 0.0))
                        if front and any(_fs):               # the far shoulder set forward and out (a body setting)
                            side = 1.0 if top.y > 0 else -1.0
                            top, foot = top.copy(), foot
                            top.x += _fs[0]
                            top.y += side * _fs[1]
                            foot.x += _fs[0]
                            foot.y += side * _fs[1]
                    return _o(m_, s_, leg, top, foot, front)
                Q._leg = _leg
                try:
                    creature.pose(model, t_walk)
                finally:
                    Q._leg = orig_leg
            else:
                creature.pose(model, t_walk)
            bpy.context.view_layer.update()
            # near and far legs by HORIZONTAL distance along the way the camera looks (the model's own rule uses depth
            # from the camera, which turns every leg "far" once the camera looks steeply down: leg tops sit lower)
            if r["kind"] == "tilt":
                creature.assign_depth_parts(model, lambda p: p.y)                  # looking north
            else:
                creature.assign_depth_parts(model, lambda p: (p.y - p.x) * 0.7071)  # seen from the south-east
            if Q is not None and d in "EW" and (turn or any(far_sh)):
                # in a turned side view the far legs are the pair on the far side of the spine, wherever the far
                # shoulder setting has moved their tops (a leg pulled in under the chest is still the far leg)
                rot_ = facing.rotation_euler.to_matrix()
                for leg in getattr(creature, "LEGS", ()):
                    far = (rot_ @ Vector((0.0, -1.0 if leg[1] == "l" else 1.0, 0.0))).y > 0
                    for piece, near_p, far_p in (("up", "leg_near", "leg_far"), ("lo", "sock_mid", "leg_far"),
                                                 ("paw", "paw_near", "paw_far"), ("fetlock", "sock_near", "sock_far"),
                                                 ("joint", "leg_near", "leg_far"), ("bar0", "bar", "sock_far"),
                                                 ("bar1", "bar", "sock_far")):
                        if f"{leg}_{piece}" in model.objects:
                            model.set_part(f"{leg}_{piece}", far_p if far else near_p)
            for pname, mat in (("id", None), ("normal", mat_normal)):
                layer.material_override = mat
                scene.render.filepath = str(out / f"{r['rung']}_{d}_{pname}.png")
                bpy.ops.render.render(write_still=True)
            layer.material_override = None
        meta["rungs"][r["rung"]] = dict(r, linear=linear)
        print(f"rendered rung {r['rung']}")
    (out / "meta.json").write_text(json.dumps(meta, indent=1))


main()
