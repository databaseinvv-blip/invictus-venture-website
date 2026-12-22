"""Make small web copies of the photos in assets/ and save them in assets/web/.

Run from the website folder after adding or changing a photo:
    python tools/optimize-images.py
Needs Pillow (pip install pillow). Originals are never changed.
"""
from pathlib import Path
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "assets", ROOT / "assets" / "web"
WIDTHS = (640, 1280, 1920)
# Wide banners that come from a portrait photo: keep only the middle band.
CROP_RATIO = {"skyscrapers-from-low-angle-view": 1.5}

OUT.mkdir(exist_ok=True)
for path in sorted(SRC.iterdir()):
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
        continue
    name = path.stem.lower().replace(" ", "-")
    image = Image.open(path)
    if "logo" in name:
        image = image.convert("RGBA")
        image.thumbnail((480, 480), Image.LANCZOS)
        image.save(OUT / f"{name}.webp", quality=90, method=6)
        continue
    image = ImageOps.exif_transpose(image).convert("RGB")
    if path.stem in CROP_RATIO:
        height = round(image.width / CROP_RATIO[path.stem])
        top = (image.height - height) // 2
        image = image.crop((0, top, image.width, top + height))
    for width in WIDTHS:
        if width > image.width:
            continue
        size = (width, round(image.height * width / image.width))
        image.resize(size, Image.LANCZOS).save(
            OUT / f"{name}-{width}.webp", quality=76, method=6)
    print("done", name)
