"""Lap of Luxury Multiball, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import jackpot_on, mode_slide, super_jackpot_on
from ..shared.theme import PURPLE


@scene
def luxury():
    return mode_slide("luxury", "Lap of Luxury Multiball")


@scene
def luxury_jackpot():
    return jackpot_on(PURPLE, "luxury-shot")


@scene
def luxury_super_jackpot():
    return super_jackpot_on(PURPLE)
