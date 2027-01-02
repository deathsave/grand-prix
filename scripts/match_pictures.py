# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""Draw the match's tach, each reading of it (misc/image-originals/match-*.png), from
misc/rev-match-blank.png: the tach with every bar lit. A reading of 30 lights three bars, 00 all
ten, and none of them none; the rest are grey.

"Rev Match" isn't in them: the scene draws it, sharp over the picture in blocks.

  uv run scripts/match_pictures.py
  uv run scripts/pixelate_images.py match     # then into assets/images, in blocks
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BLANK = ROOT / "misc" / "rev-match-blank.png"
ORIGINALS = ROOT / "misc" / "image-originals"

PANEL = (31, 1, 81)             # the tach's face, between the bars
UNLIT = (141, 125, 166)
MIDDLES = (104, 157, 213, 279, 343.5, 410, 477.5, 545.5, 613.5, 674)   # each bar's, across y=200
MIDDLE_Y = 200
SLANT = -0.3                    # pixels across for each one down
HALF_WIDTH = 26                 # each side of a bar's middle: past its edge, short of the next's
TOP, BOTTOM = 140, 260
READINGS = {"none": 0, "00": 10, **{f"{tens}0": tens for tens in range(1, 10)}}


def bar_at(x, y):
    """Which bar a pixel of the tach is in, if any."""
    for bar, middle in enumerate(MIDDLES):
        if abs(x - (middle + SLANT * (y - MIDDLE_Y))) < HALF_WIDTH:
            return bar
    return None


def greyed(pixel, lit):
    """A pixel of a lit bar, as much of the unlit grey as it had of the bar's color: its smooth
    edge stays smooth."""
    along = [color - face for color, face in zip(lit, PANEL)]
    share = sum((p - face) * a for p, face, a in zip(pixel, PANEL, along)) / sum(a * a for a in along)
    share = max(0.0, min(1.0, share))
    return tuple(round(face + share * (grey - face)) for face, grey in zip(PANEL, UNLIT))


def reading(blank, lit):
    """The tach with its first `lit` bars lit."""
    picture = blank.copy()
    pixels = picture.load()
    colors = [blank.getpixel((round(middle), MIDDLE_Y)) for middle in MIDDLES]
    for y in range(TOP, BOTTOM):
        for x in range(round(MIDDLES[0]) - 50, round(MIDDLES[-1]) + 50):
            bar = bar_at(x, y)
            if bar is not None and bar >= lit:
                pixels[x, y] = greyed(pixels[x, y], colors[bar])
    return picture


def main():
    blank = Image.open(BLANK).convert("RGB")
    for name, lit in READINGS.items():
        reading(blank, lit).save(ORIGINALS / f"match-{name}.png")
        print(f"match-{name}: {lit} lit")


if __name__ == "__main__":
    main()
