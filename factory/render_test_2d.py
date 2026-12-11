"""AL-MA2LOOB 2D pipeline proof. Uses Pillow only; no Blender/3D assets.

The drawn character is an explicitly marked TECHNICAL PLACEHOLDER.
Replace it with approved transparent character artwork before judging visual fidelity.
"""
import argparse
import math
import os
import time
from PIL import Image, ImageDraw, ImageFont


def args():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="out/frames")
    p.add_argument("--frames", type=int, default=120)
    p.add_argument("--width", type=int, default=720)
    p.add_argument("--height", type=int, default=1280)
    p.add_argument("--metrics", default="out/metrics_2d.json")
    return p.parse_args()


def font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default()


def draw_frame(a, frame):
    w, h = a.width, a.height
    t = frame / max(1, a.frames - 1)
    im = Image.new("RGB", (w, h), (117, 190, 232))
    d = ImageDraw.Draw(im)

    # Bright, simple storybook environment.
    d.ellipse((w-190, 100, w-70, 220), fill=(255, 224, 116))
    for cx, cy, r in [(100, 220, 55), (540, 330, 42), (190, 410, 30)]:
        d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(255, 255, 255))
        d.ellipse((cx-r+35, cy-r+12, cx+r+55, cy+r+20), fill=(117, 190, 232))
    d.rectangle((0, 820, w, h), fill=(104, 190, 112))
    d.ellipse((-100, 760, 360, 940), fill=(128, 207, 123))
    d.ellipse((380, 750, 850, 960), fill=(128, 207, 123))
    d.rounded_rectangle((60, 1010, w-60, 1095), radius=34, fill=(68, 130, 82), outline=(39, 95, 59), width=7)

    # One clean loop: crouch -> jump -> hang -> land -> settle.
    jump = math.sin(math.pi * t) ** 1.6
    bob = 150 * jump
    squash = 1.0 - 0.18 * math.exp(-((t - 0.08) / 0.07) ** 2) - 0.22 * math.exp(-((t - 0.84) / 0.06) ** 2)
    cx = w // 2
    base_y = 1000 - bob
    body_h = int(260 * squash)
    body_w = int(205 / squash)
    top = int(base_y - body_h - 220)

    # Shadow responds to jump height.
    shadow_w = int(170 - 55 * jump)
    d.ellipse((cx-shadow_w, 995, cx+shadow_w, 1030), fill=(75, 145, 87))

    # Legs and shoes.
    leg_y = int(base_y - 55)
    d.rounded_rectangle((cx-78, leg_y, cx-25, int(base_y+5)), radius=22, fill=(40, 83, 160))
    d.rounded_rectangle((cx+25, leg_y, cx+78, int(base_y+5)), radius=22, fill=(40, 83, 160))
    d.ellipse((cx-100, int(base_y-5), cx-15, int(base_y+35)), fill=(53, 47, 55))
    d.ellipse((cx+15, int(base_y-5), cx+100, int(base_y+35)), fill=(53, 47, 55))

    # Red hoodie body, arms.
    d.rounded_rectangle((cx-body_w//2, int(base_y-body_h), cx+body_w//2, int(base_y-45)), radius=58, fill=(220, 55, 55), outline=(139, 38, 44), width=8)
    arm_y = int(base_y-body_h+75)
    d.line((cx-body_w//2+10, arm_y, cx-155, arm_y-70-45*jump), fill=(220, 55, 55), width=48)
    d.line((cx+body_w//2-10, arm_y, cx+155, arm_y-70-45*jump), fill=(220, 55, 55), width=48)
    d.ellipse((cx-180, arm_y-95-45*jump, cx-135, arm_y-50-45*jump), fill=(240, 190, 151))
    d.ellipse((cx+135, arm_y-95-45*jump, cx+180, arm_y-50-45*jump), fill=(240, 190, 151))

    # Head and hair: intentionally generic placeholder, not approved final model.
    head_cy = top + 110
    d.ellipse((cx-105, head_cy-110, cx+105, head_cy+120), fill=(240, 190, 151), outline=(133, 83, 57), width=7)
    for ox, oy, rr in [(-85,-80,42),(-45,-125,44),(0,-140,46),(48,-125,44),(88,-75,40),(-105,-35,30)]:
        d.ellipse((cx+ox-rr, head_cy+oy-rr, cx+ox+rr, head_cy+oy+rr), fill=(103, 62, 42))
    blink = (0.10 < t < 0.13) or (0.61 < t < 0.64)
    for ex in (-42, 42):
        ey = head_cy+8
        if blink:
            d.line((cx+ex-13, ey, cx+ex+13, ey), fill=(55, 45, 42), width=8)
        else:
            d.ellipse((cx+ex-13, ey-17, cx+ex+13, ey+17), fill=(255,255,255))
            d.ellipse((cx+ex-6, ey-8, cx+ex+7, ey+10), fill=(45,45,55))
    d.arc((cx-28, head_cy+25, cx+28, head_cy+72), start=10, end=170, fill=(125, 48, 48), width=7)

    # Persistent, clear disclosure so the placeholder cannot be mistaken for final art.
    d.rounded_rectangle((24, 24, w-24, 92), radius=20, fill=(28, 43, 62))
    d.text((44, 43), "2D TECH TEST  |  PLACEHOLDER CHARACTER", font=font(25), fill=(255,255,255))
    d.text((w//2, h-80), "AL-MA2LOOB • INTERNAL TEST • NOT FOR PUBLISHING",
           font=font(18), fill=(255,255,255), anchor="mm")
    return im


def main():
    a = args()
    if a.frames < 2 or a.frames > 360:
        raise SystemExit("--frames must be between 2 and 360")
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(os.path.dirname(a.metrics) or ".", exist_ok=True)
    start = time.time()
    for i in range(1, a.frames + 1):
        frame = draw_frame(a, i - 1)
        frame.save(os.path.join(a.out, f"frame_{i:04d}.png"), optimize=True)
        if i % 20 == 0:
            print(f"[2d-test] rendered {i}/{a.frames}", flush=True)
    elapsed = round(time.time() - start, 2)
    import json
    data = {
        "engine": "Pillow 2D compositor",
        "frames_rendered": a.frames,
        "resolution": [a.width, a.height],
        "seconds": elapsed,
        "avg_seconds_per_frame": round(elapsed / a.frames, 4),
        "art_status": "TECHNICAL PLACEHOLDER - approved character artwork not present",
    }
    with open(a.metrics, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(json.dumps(data), flush=True)


if __name__ == "__main__":
    main()
