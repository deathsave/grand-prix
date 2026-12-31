"""The multiplier going up, on the apron: its picture, over whatever's there."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import WHITE, pixel_text

OUTLINE = 4                   # pixels, so the words read over the picture


def going_up(picture):
    words = pixel_text(
        "MULTIPLIER!",
        y=0.88,
        size=0.16,
        color=WHITE,
        outline_width=OUTLINE,
    )
    return Scene(pixelated(picture), words.blinks(every=0.25, will_fade=True))


@scene
def multiplier_2x():
    return going_up("multiplier-2x")


@scene
def multiplier_5x():
    return going_up("multiplier-5x")
