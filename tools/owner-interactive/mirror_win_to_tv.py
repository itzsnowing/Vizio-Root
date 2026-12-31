#!/usr/bin/env python3
"""Live Windows screen mirroring to Vizio Alpine TV web remote.
Usage: py mirror_win_to_tv.py [--host 192.168.1.95] [--fps 5]
Ctrl+C stops and returns TV to Wall Dashboard.
"""
import argparse
import io
import time
import urllib.request

from PIL import Image, ImageGrab


def post(url, data=None, ctype="application/octet-stream"):
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=5) as r:
        return r.status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="192.168.1.95")
    ap.add_argument("--fps", type=float, default=5.0)
    args = ap.parse_args()
    base = f"http://{args.host}:8080"
    interval = 1.0 / max(0.2, args.fps)
    print(f"Mirroring Windows screen -> {base} ({args.fps:.1f} fps, Ctrl+C to stop)...")
    frames = 0
    start = time.time()
    try:
        while True:
            t0 = time.time()
            img = ImageGrab.grab()
            img = img.convert("RGB")
            img.thumbnail((1920, 1080), Image.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, "JPEG", quality=72)
            post(f"{base}/api/mirror-frame", buf.getvalue(), "image/jpeg")
            frames += 1
            if frames % 25 == 0:
                print(f"  frame #{frames} avg {frames/max(0.1,time.time()-start):.2f} fps")
            dt = time.time() - t0
            if dt < interval:
                time.sleep(interval - dt)
    except KeyboardInterrupt:
        print("\nStopping mirror, returning TV to Wall Dashboard...")
        try:
            post(f"{base}/api/mode", b'{"mode":"dashboard"}', "application/json")
        except Exception:
            pass


if __name__ == "__main__":
    main()
