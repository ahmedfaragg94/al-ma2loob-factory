"""Send a video to Telegram for review. Secrets come from environment only.

Env: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
Usage: python factory/send_telegram.py VIDEO.mp4 "caption text"

The token and chat id are never printed (the repo is public, logs are public).
"""
import json
import os
import subprocess
import sys

import requests

LIMIT = 50 * 1024 * 1024  # Bot API upload limit


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,duration",
        "-of", "json", path,
    ])
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"]), float(s.get("duration") or 0)


def main():
    video, caption = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID secret")
        sys.exit(2)

    size = os.path.getsize(video)
    if size > LIMIT:
        print(f"Video is {size/1e6:.1f} MB, over the 50 MB Telegram limit")
        sys.exit(3)

    w, h, d = probe(video)
    print(f"Sending video {w}x{h} {d:.1f}s {size/1e6:.2f} MB")

    url = f"https://api.telegram.org/bot{token}/sendVideo"
    try:
        with open(video, "rb") as fh:
            r = requests.post(
                url,
                data={
                    "chat_id": chat,
                    "caption": caption[:1000],
                    "supports_streaming": "true",
                    "width": w,
                    "height": h,
                    "duration": int(round(d)),
                },
                files={"video": fh},
                timeout=300,
            )
    except requests.RequestException as e:
        # do not print the exception text: it can contain the URL with the token
        print(f"Network error while sending ({type(e).__name__})")
        sys.exit(4)

    if r.status_code != 200:
        try:
            desc = r.json().get("description", "")
        except Exception:
            desc = ""
        print(f"Telegram refused the request: HTTP {r.status_code} {desc}")
        sys.exit(5)
    print("Sent OK")


main()
