"""AL-MA2LOOB phase 1: render test scene with Blender (headless).

Run:
  blender -b -P factory/render_test.py -- --out out/frames --samples 16

Builds a simple "Adam" placeholder character from primitives, animates a jump
with squash and stretch and a blink, renders N unique frames (to be shown
"on twos" by FFmpeg) and writes timing data to metrics JSON.
"""
import argparse
import json
import math
import sys
import time

import bpy


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="out/frames")
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--frames", type=int, default=60)
    p.add_argument("--only", default="", help="comma list of frame numbers (benchmark)")
    p.add_argument("--width", type=int, default=720)
    p.add_argument("--height", type=int, default=1280)
    p.add_argument("--engine", default="cycles", choices=["cycles", "eevee"])
    p.add_argument("--metrics", default="out/metrics.json")
    p.add_argument("--label", default="run")
    return p.parse_args(argv)


def mat(name, rgba, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    return m


def add_sphere(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    if parent is not None:
        o.parent = parent
    return o


def build_scene(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x = a.width
    sc.render.resolution_y = a.height
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.frame_start = 1
    sc.frame_end = a.frames
    sc.render.fps = 12

    if a.engine == "cycles":
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = a.samples
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = False
        try:
            sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
    else:
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                sc.render.engine = name
                break
            except TypeError:
                continue

    # world + floor
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.75, 1.0, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sc.world = world

    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    floor = bpy.context.active_object
    floor.data.materials.append(mat("floor", (0.45, 0.85, 0.5, 1), 0.9))

    # character: Adam placeholder (root empty moves; parts squash on body)
    skin = mat("skin", (1.0, 0.78, 0.6, 1))
    shirt = mat("shirt", (0.95, 0.35, 0.2, 1))
    white = mat("white", (1, 1, 1, 1), 0.2)
    black = mat("black", (0.02, 0.02, 0.02, 1), 0.2)
    mouthm = mat("mouth", (0.5, 0.05, 0.1, 1))

    root = bpy.data.objects.new("adam_root", None)
    sc.collection.objects.link(root)

    body = add_sphere("body", (0, 0, 0.9), (0.55, 0.45, 0.65), shirt, root)
    head = add_sphere("head", (0, 0, 1.95), (0.6, 0.55, 0.58), skin, root)
    eyes = []
    for sx in (-0.2, 0.2):
        w = add_sphere("eye_w", (sx, -0.45, 2.05), (0.15, 0.08, 0.17), white, root)
        p = add_sphere("pupil", (sx, -0.52, 2.05), (0.07, 0.04, 0.09), black, root)
        eyes.append(w)
    mouth = add_sphere("mouth", (0, -0.5, 1.78), (0.13, 0.05, 0.03), mouthm, root)

    # lights
    bpy.ops.object.light_add(type="SUN", location=(3, -4, 8))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))

    # camera (portrait)
    bpy.ops.object.camera_add(location=(0, -9.5, 2.6))
    cam = bpy.context.active_object
    cam.rotation_euler = (math.radians(86), 0, 0)
    cam.data.lens = 45
    sc.camera = cam

    return sc, root, body, head, eyes, mouth, cam


def animate(a, root, body, head, eyes, mouth, cam):
    n = a.frames

    def f(t):  # fraction -> frame
        return 1 + int(round(t * (n - 1)))

    # jump: crouch, launch, hang, land, settle
    pts = [
        (0.00, 0.00, (1.00, 1.00, 1.00)),
        (0.20, 0.00, (1.15, 1.15, 0.75)),  # anticipation squash
        (0.35, 1.60, (0.85, 0.85, 1.25)),  # stretch up
        (0.55, 2.00, (0.95, 0.95, 1.05)),  # apex
        (0.75, 0.00, (0.85, 0.85, 1.25)),  # about to land
        (0.82, 0.00, (1.25, 1.25, 0.70)),  # landing squash
        (0.92, 0.00, (0.97, 0.97, 1.05)),
        (1.00, 0.00, (1.00, 1.00, 1.00)),
    ]
    for t, z, s in pts:
        root.location = (0, 0, z)
        root.scale = s
        root.keyframe_insert(data_path="location", frame=f(t))
        root.keyframe_insert(data_path="scale", frame=f(t))

    # blink
    for t, sz in ((0.00, 1), (0.08, 0.1), (0.12, 1), (0.60, 1), (0.64, 0.1), (0.68, 1)):
        for e in eyes:
            e.scale[2] = 0.17 * sz
            e.keyframe_insert(data_path="scale", frame=f(t))

    # mouth: opens on the jump, wide on landing
    for t, s in ((0.0, (0.13, 0.05, 0.03)), (0.35, (0.16, 0.05, 0.14)),
                 (0.82, (0.22, 0.05, 0.10)), (1.0, (0.13, 0.05, 0.03))):
        mouth.scale = s
        mouth.keyframe_insert(data_path="scale", frame=f(t))

    # slight camera push
    for t, y in ((0.0, -9.5), (1.0, -8.8)):
        cam.location[1] = y
        cam.keyframe_insert(data_path="location", frame=f(t))

    # linear-ish interpolation keeps it predictable
    for ob in (root, mouth, cam, *eyes):
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"


def main():
    a = parse_args()
    sc, root, body, head, eyes, mouth, cam = build_scene(a)
    animate(a, root, body, head, eyes, mouth, cam)

    frames = [int(x) for x in a.only.split(",") if x] or list(range(1, a.frames + 1))
    per_frame = []
    t_all = time.time()
    for fr in frames:
        sc.frame_set(fr)
        sc.render.filepath = f"{a.out}/frame_{fr:04d}.png"
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        per_frame.append(round(dt, 2))
        print(f"[{a.label}] frame {fr} {dt:.1f}s", flush=True)
    total = time.time() - t_all

    data = {
        "label": a.label,
        "engine": a.engine,
        "samples": a.samples,
        "resolution": [a.width, a.height],
        "frames_rendered": len(frames),
        "total_seconds": round(total, 1),
        "avg_seconds_per_frame": round(total / max(1, len(frames)), 2),
        "per_frame": per_frame,
        "blender": bpy.app.version_string,
    }
    import os
    os.makedirs(os.path.dirname(a.metrics) or ".", exist_ok=True)
    with open(a.metrics, "w") as fh:
        json.dump(data, fh, indent=2)
    print(json.dumps({k: v for k, v in data.items() if k != "per_frame"}), flush=True)


main()
