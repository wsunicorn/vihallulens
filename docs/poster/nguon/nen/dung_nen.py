"""Render the glass ribbons behind the second poster (index.html, dai_lua.js) to nen.jpg.

    uv run --no-project --with playwright --with pillow python docs/poster/nguon/nen/dung_nen.py \\
        --three <folder>/node_modules/three [--k 6]
"""

import argparse
import base64
import io
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "slides" / "nguon" / "hinh3d"))
from dung_hinh import serve  # noqa: E402

TILES = 4


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--three", type=Path, required=True)
    ap.add_argument("--k", type=float, default=6, help="pixels per mm")
    ap.add_argument("--out", type=Path, default=HERE / "nen.jpg")
    args = ap.parse_args()
    server = serve(args.three.resolve())
    url = f"http://127.0.0.1:{server.server_port}/docs/poster/nguon/nen/index.html"
    parts = []
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--use-angle=d3d11", "--ignore-gpu-blocklist"])
        for i in range(TILES):
            page = browser.new_page()
            page.on("pageerror", lambda e: print(e))
            page.on("console", lambda m: print(m.text[:600]) if m.type in ("error", "warning") else None)
            page.goto(f"{url}?k={args.k}&t={i}&n={TILES}")
            page.wait_for_function("document.title=='ok'", timeout=90_000)
            data = page.evaluate("document.querySelector('canvas').toDataURL('image/png').split(',')[1]")
            parts.append(Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB"))
            page.close()
        browser.close()
    server.shutdown()
    w, h = round(841 * args.k), round(1189 * args.k)
    out, y = Image.new("RGB", (w, h)), 0
    for im in parts:
        out.paste(im, (0, y))
        y += im.height
    out.save(args.out, quality=93)
    print(args.out, out.size)


if __name__ == "__main__":
    main()
