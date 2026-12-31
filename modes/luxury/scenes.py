"""Lap of Luxury Multiball, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import a_jackpot, a_super_jackpot, mode_slide, slide_pictures

PICTURE = "luxury"
ARRIVES_WITH = slide_pictures(PICTURE)


@scene
def luxury():
    return mode_slide(PICTURE, "Lap of Luxury Multiball")


@scene
def luxury_jackpot():
    return a_jackpot("luxury")


@scene
def luxury_super_jackpot():
    return a_super_jackpot("luxury")
