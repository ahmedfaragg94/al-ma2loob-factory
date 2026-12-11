"""Layered 2D character compositor for AL-MA2LOOB.

Requires approved transparent PNG layers and a rig.json manifest.
All layer images use the same 720x1280 canvas so pivot coordinates are stable.
No fallback character is generated: missing approved artwork is a hard error.
"""
import argparse
import json
import math
import os
import time
from PIL import Image


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--assets", default="assets/characters/adam")
    p.add_argument("--out", default="out/frames")
    p.add_argument("--frames", type=int, default=120)
    p.add_argument("--width", type=int, default=720)
    p.add_argument("--height", type=int, default=1280)
    p.add_argument("--metrics", default="out/metrics_2d.json")
    return p.parse_args()


def load_rig(folder, width, height):
    manifest_path = os.path.join(folder, "rig.json")
    if not os.path.isfile(manifest_path):
        raise SystemExit(
            "Approved Adam artwork is not installed. Add transparent layer PNGs "
            "and rig.json using assets/characters/README.md. No placeholder will be rendered."
        )
    with open(manifest_path, encoding="utf-8") as f:
        rig = json.load(f)
    if rig.get("approved_artwork") is not True:
        raise SystemExit("rig.json must explicitly set approved_artwork=true after owner approval.")
    canvas = rig.get("canvas", {})
    if canvas.get("width") != width or canvas.get("height") != height:
        raise SystemExit(f"rig canvas must be {width}x{height}.")
    layers = rig.get("layers")
    if not isinstance(layers, list) or not layers:
        raise SystemExit("rig.json must contain a non-empty layers array.")
    loaded = []
    for item in layers:
        name = item["name"]
        path = os.path.join(folder, item["file"])
        if not os.path.isfile(path):
            raise SystemExit(f"Missing character layer: {path}")
        im = Image.open(path).convert("RGBA")
        if im.size != (width, height):
            raise SystemExit(f"{item['file']} must be exactly {width}x{height}; got {im.size}.")
        pivot = item.get("pivot", [width // 2, height // 2])
        if len(pivot) != 2:
            raise SystemExit(f"Invalid pivot for layer {name}.")
        loaded.append({"name": name, "image": im, "pivot": tuple(pivot),
                       "z": int(item.get("z", 0)), "motion": item.get("motion", "body")})
    return sorted(loaded, key=lambda x: x["z"]), rig


def compose(layers, rig, frame, total, width, height):
    t = frame / max(1, total - 1)
    jump = math.sin(math.pi * t)
    bob = -int(44 * jump)
    # Small anticipatory dip and landing settle; keep motion restrained.
    settle = int(9 * math.sin(6 * math.pi * t) * (1 - t))
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for layer in layers:
        im = layer["image"]
        motion = layer["motion"]
        angle = 0.0
        dy = bob + settle
        if motion == "left_arm":
            angle = -18 * math.sin(2 * math.pi * t)
        elif motion == "right_arm":
            angle = 18 * math.sin(2 * math.pi * t)
        elif motion == "left_leg":
            angle = 7 * math.sin(2 * math.pi * t)
        elif motion == "right_leg":
            angle = -7 * math.sin(2 * math.pi * t)
        if angle:
            im = im.rotate(angle, resample=Image.Resampling.BICUBIC,
                           center=layer["pivot"], expand=False)
        if dy:
            shifted = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            shifted.alpha_composite(im, (0, dy))
            im = shifted
        canvas.alpha_composite(im)
    return canvas


def main():
    a = parse_args()
    if not 2 <= a.frames <= 360:
        raise SystemExit("--frames must be between 2 and 360")
    layers, rig = load_rig(a.assets, a.width, a.height)
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(os.path.dirname(a.metrics) or ".", exist_ok=True)
    start = time.time()
    for frame in range(a.frames):
        image = compose(layers, rig, frame, a.frames, a.width, a.height)
        image.save(os.path.join(a.out, f"frame_{frame+1:04d}.png"), optimize=True)
        if (frame + 1) % 20 == 0:
            print(f"[2d-character] rendered {frame+1}/{a.frames}", flush=True)
    elapsed = round(time.time() - start, 2)
    data = {
        "engine": "Pillow layered 2D compositor",
        "frames_rendered": a.frames,
        "resolution": [a.width, a.height],
        "seconds": elapsed,
        "avg_seconds_per_frame": round(elapsed / a.frames, 4),
        "art_status": "approved layered artwork loaded",
        "character": rig.get("character", "Adam"),
    }
    with open(a.metrics, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(json.dumps(data), flush=True)


if __name__ == "__main__":
    main()
