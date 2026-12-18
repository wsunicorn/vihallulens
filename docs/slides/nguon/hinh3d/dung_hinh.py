"""Render the 3D scenes of canh.js to transparent PNG files for the deck and the poster.

    npm install --prefix <folder> three@0.170.0
    uv run --no-project --with playwright --with pillow python docs/slides/nguon/hinh3d/dung_hinh.py \\
        --three <folder>/node_modules/three [scene ...]

Each group of a scene (one click of the remote) becomes one picture, cropped to its content.
hinh/vi_tri.json keeps the crop box and the label anchors, in pixels of the scene.
"""

import argparse
import functools
import http.server
import io
import json
import re
import threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "hinh"
INDEX = OUT / "vi_tri.json"
SCALE = {"s": 1.5, "m": 1.5, "b": 1.5, "p": 2.5}  # output pixels per scene pixel: deck 216 dpi, poster 152 dpi


def serve(three):
    class Handler(http.server.SimpleHTTPRequestHandler):
        def translate_path(self, path):
            if path.startswith("/three/"):
                return str(three / path[len("/three/"):].split("?")[0])
            return super().translate_path(path)

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def render(browser, url, scene, group, scale):
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.on("pageerror", lambda e: print(scene, e))
    page.goto(f"{url}?s={scene}&k={scale}" + ("" if group is None else f"&g={group}"))
    page.wait_for_function("document.title=='ok'", timeout=60_000)
    data = page.evaluate("document.querySelector('canvas').toDataURL('image/png').split(',')[1]")
    info = page.evaluate("({anchors: window.ANCHORS, groups: window.GROUPS})")
    page.close()
    return Image.open(io.BytesIO(__import__("base64").b64decode(data))).convert("RGBA"), info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--three", type=Path, required=True)
    ap.add_argument("scenes", nargs="*")
    args = ap.parse_args()
    names = args.scenes or re.findall(r"^  (s\d+|p_\w+): \{", (HERE / "canh.js").read_text("utf8"), re.M)
    OUT.mkdir(exist_ok=True)
    index = json.loads(INDEX.read_text("utf8")) if INDEX.exists() else {}
    server = serve(args.three.resolve())
    url = f"http://127.0.0.1:{server.server_port}/docs/slides/nguon/hinh3d/index.html"
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--use-angle=d3d11", "--ignore-gpu-blocklist"])
        for name in names:
            scale = SCALE[name[0]]
            im, info = render(browser, url, name, 0, scale)
            boxes = []
            for g in range(info["groups"]):
                if g:
                    im, _ = render(browser, url, name, g, scale)
                a = im.getchannel("A").point(lambda v: 255 if v > 2 else 0)
                box = a.getbbox()
                im.crop(box).save(OUT / f"{name}_{g}.png", optimize=True)
                boxes.append([round(v / scale, 2) for v in box])
            index[name] = {"boxes": boxes, "anchors": {k: [round(x, 1) for x in v] for k, v in info["anchors"].items()}}
            print(name, info["groups"], boxes)
        browser.close()
    server.shutdown()
    INDEX.write_text(json.dumps(index, ensure_ascii=False, indent=1), "utf8")


if __name__ == "__main__":
    main()
