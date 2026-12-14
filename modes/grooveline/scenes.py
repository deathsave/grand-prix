"""Grooveline Multiball, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import jackpot_on, mode_slide, super_jackpot_on
from ..shared.theme import CYAN


@scene
def grooveline():
    return mode_slide("grooveline", "Grooveline Multiball")


@scene
def grooveline_jackpot():
    return jackpot_on(CYAN, "grooveline-shot")


@scene
def grooveline_super_jackpot():
    return super_jackpot_on(CYAN)
