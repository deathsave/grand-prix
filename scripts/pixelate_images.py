# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""Put the apron's whole-display pictures (800 × 480) in blocks, in their files: the backgrounds,
the mirrors, the mirror's frame, the corner and the countdown's flags.

The backgrounds are put in blocks as they're drawn too (`pixelated()` in modes/shared/pixels.py, by
assets/shaders/pixelate.frag), on the same grid, `PIXEL` across, so the files are what the apron
shows, and a picture drawn plain (the frame, the corner, the flags) lines up with them. The gauges
stay sharp, and so does the game's name: it's a picture of its own (grand-prix-logo), drawn over the
frame and the splash, whose originals have it painted out.

Each block is the picture's color at its middle, as the shader's are, so edges go blocky too.

Processes each picture from an untouched copy of the same name in misc/image-originals (made
automatically the first time a file is seen), so running it again starts from the originals
instead of stacking the effect.

Examples:

  uv run scripts/pixelate_images.py                  # all of them
  uv run scripts/pixelate_images.py flag             # only matching files
  uv run scripts/pixelate_images.py --restore        # put the originals back

Then scripts/optimize-images.sh, to compress them again.
"""

import argparse
import ast
import math
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "assets" / "images"
ORIGINALS = ROOT / "misc" / "image-originals"
PIXELS = ROOT / "modes" / "shared" / "pixels.py"

BACKGROUNDS = (
    "backfire",
    "ball-locked",
    "extra-ball",
    "grand-prix",
    "grand-prix-shot",
    "green-flag-background",
    "grooveline",
    "grooveline-shot",
    "jackpot",
    "leader-bonus",
    "luxury",
    "luxury-shot",
    *(f"match-{reading}" for reading in ("none", *(f"{tens}0" for tens in range(10)))),
    "multiplier-2x",
    "multiplier-5x",
    *(
        f"mystery-{fate}"
        for fate in (
            "fuel",
            "heart",
            "lube",
            "safety-car",
            "slipstream",
            "smooth",
            "sponsor",
            "tires",
            "wear",
            "wreck",
        )
    ),
    "off-the-line",
    "pit-background",
    "pure-evil",
    "red-flag",
    "red-line",
    "red-line-shot",
    "safety-car-ball-save",
    "splash",
    "super-jackpot",
    "tire-change",
)
MIRRORS = ("green-flag-mirror", "pit-mirror")
DRAWN_PLAIN = ("rear-view", "overlay-right", "flag-0", "flag-1", "flag-2", "flag-3")
PICTURES = (*BACKGROUNDS, *MIRRORS, *DRAWN_PLAIN)


def backgrounds_block():
    """`PIXEL`, as the game has it: read, not imported, so this runs without vukery."""
    for node in ast.parse(PIXELS.read_text()).body:
        if isinstance(node, ast.Assign) and node.targets[0].id == "PIXEL":
            return ast.literal_eval(node.value)
    raise SystemExit(f"No PIXEL in {PIXELS}")


def in_blocks(picture, block):
    """Each block the color at its middle. The grid starts at the bottom left, as the shader's
    does, so the picture's blocks fall on the backgrounds'."""
    width, height = picture.size
    across, up = math.ceil(width / block), math.ceil(height / block)
    over = up * block - height             # rows of the top blocks above the picture

    small = Image.new(picture.mode, (across, up))
    for x in range(across):
        for y in range(up):
            middle_x = min(x * block + block // 2, width - 1)
            middle_y = min(max(y * block + block // 2 - over, 0), height - 1)
            small.putpixel((x, y), picture.getpixel((middle_x, middle_y)))

    big = small.resize((across * block, up * block), Image.NEAREST)
    return big.crop((0, over, width, over + height))


def originals(names):
    """Each picture's untouched copy, made from its file the first time (a .png, or a .jpg)."""
    ORIGINALS.mkdir(parents=True, exist_ok=True)
    for name in names:
        original = next(ORIGINALS.glob(f"{name}.*"), None)
        if original is None:
            original = ORIGINALS / next(IMAGES.glob(f"{name}.*")).name
            shutil.copy2(IMAGES / original.name, original)
        yield name, original


def build_parser():
    parser = argparse.ArgumentParser(
        description="Put the apron's whole-display pictures in blocks.",
        epilog="Originals are kept in misc/image-originals.",
    )
    parser.add_argument("only", nargs="*", help="only pictures whose names contain these")
    parser.add_argument("--restore", action="store_true", help="put the originals back")
    return parser


def main():
    args = build_parser().parse_args()
    block = backgrounds_block()
    names = [n for n in PICTURES if not args.only or any(part in n for part in args.only)]

    for name, original in originals(names):
        for old in IMAGES.glob(f"{name}.*"):
            old.unlink()
        if args.restore:
            shutil.copy2(original, IMAGES / original.name)
            print(f"restored {name}")
            continue

        with Image.open(original) as picture:
            mode = "RGBA" if picture.has_transparency_data else "RGB"
            # a PNG, whatever it was: a JPEG's blocks wouldn't stay flat
            in_blocks(picture.convert(mode), block).save(IMAGES / f"{name}.png")
        print(f"{name}: {block} px blocks")


if __name__ == "__main__":
    main()
