"""Render the glass ribbon backgrounds of the defence deck (index.html, dai.js) to nen_<set>.jpg.

    uv run --no-project --with playwright --with pillow python docs/slides/nguon/nen/dung_nen.py \\
        --three <folder>/node_modules/three [--k 2] [set ...]
"""

import argparse
import base64
import io
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "hinh3d"))
from dung_hinh import serve  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--three", type=Path, required=True)
    ap.add_argument("--k", type=float, default=2, help="output pixels per page pixel")
    ap.add_argument("sets", nargs="*")
    args = ap.parse_args()
    names = args.sets or re.findall(r"^  (\w+): \{", (HERE / "dai.js").read_text("utf8"), re.M)
    server = serve(args.three.resolve())
    url = f"http://127.0.0.1:{server.server_port}/docs/slides/nguon/nen/index.html"
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--use-angle=d3d11", "--ignore-gpu-blocklist"])
        for name in names:
            page = browser.new_page()
            page.on("pageerror", lambda e: print(e))
            page.goto(f"{url}?k={args.k}&set={name}")
            page.wait_for_function("document.title=='ok'", timeout=90_000)
            data = page.evaluate("document.querySelector('canvas').toDataURL('image/png').split(',')[1]")
            page.close()
            out = HERE / f"nen_{name}.jpg"
            Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB").save(out, quality=92)
            print(out.name, Image.open(out).size)
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
