#!/usr/bin/env python3
"""Rebuild the website's images from the Android repo's real assets (needs Pillow with WebP).

    python3 tools/images.py [path/to/widget-app-android]

Sources (all real, nothing mocked):
  store/v1.0.0/graphics/phone-screenshots/app-ui-series/art/0721/*.png   StoreArtExporter widget renders
  store/v1.0.0/graphics/phone-screenshots/app-ui-series/source/*.jpg     app captures from the owner's phone
  store/v1.0.0/graphics/phone-screenshots/app-ui-series/0*-1080x1920.png the Play screenshots
  store/v1.0.0/graphics/phone-screenshots/home-series/feature-graphic-4096x2000.png
Outputs go to assets/img/. Re-run after new renders; the build script reads the files it finds there.
"""
import json
import pathlib
import sys

from PIL import Image

WEB = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else WEB.parent / "widget-app-android")
SHOTS = APP / "store/v1.0.0/graphics/phone-screenshots"
ART = SHOTS / "app-ui-series/art/0721"
OUT = WEB / "assets/img"

# Renders are drawn at 4 px per dp (one launcher cell ≈ 76 dp). The site shows them at 2× density.
RENDER_SCALE = 0.5


def save_webp(im, path, q=82):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "WEBP", quality=q, method=6)
    return path


def renders():
    meta = {}
    for f in sorted(ART.glob("*.png")):
        if f.name.startswith("h_"):
            continue  # hero-density duplicates
        im = Image.open(f).convert("RGBA")
        w, h = round(im.width * RENDER_SCALE), round(im.height * RENDER_SCALE)
        im = im.resize((w, h), Image.LANCZOS)
        save_webp(im, OUT / "w" / (f.stem + ".webp"))
        meta[f.stem] = [w, h]
    (OUT / "w" / "sizes.json").write_text(json.dumps(meta, indent=0, sort_keys=True))
    print("renders", len(meta))


def captures():
    for f in sorted((SHOTS / "app-ui-series/source").glob("0*.jpg")):
        im = Image.open(f).convert("RGB")
        save_webp(im, OUT / "app" / (f.stem + ".webp"), q=80)
        small = im.resize((380, round(im.height * 380 / im.width)), Image.LANCZOS)
        save_webp(small, OUT / "app" / (f.stem + "-380.webp"), q=80)
    s = Image.open(SHOTS / "app-ui-series/source/11-studio.jpg").convert("RGB")
    save_webp(s, OUT / "app/11-studio.webp", q=80)
    print("captures ok")


def store_shots():
    for f in sorted((SHOTS / "app-ui-series").glob("0*-1080x1920.png")):
        name = f.name.replace("-1080x1920.png", "")
        im = Image.open(f).convert("RGB")
        for w in (720, 360):
            save_webp(im.resize((w, w * 16 // 9), Image.LANCZOS), OUT / "play" / f"{name}-{w}.webp", q=80)
    print("play shots ok")


def og_image():
    src = Image.open(SHOTS / "home-series/feature-graphic-4096x2000.png").convert("RGB")
    # 1200×630 is 1.905:1; the feature graphic is 2.048:1 — crop the sides evenly.
    target_w = round(src.height * 1200 / 630)
    left = (src.width - target_w) // 2
    og = src.crop((left, 0, left + target_w, src.height)).resize((1200, 630), Image.LANCZOS)
    og.save(WEB / "assets/og-image.jpg", quality=86, optimize=True, progressive=True)
    save_webp(src.resize((1024, 500), Image.LANCZOS), OUT / "feature.webp", q=82)
    print("og ok")


if __name__ == "__main__":
    renders()
    captures()
    store_shots()
    og_image()
