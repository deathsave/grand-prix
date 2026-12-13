"""Grooveline Multiball, on the apron."""

from vukery.media.scenes import scene

from ..multiballs.scenes import jackpot_on, super_jackpot_on
from ..pit.scenes import mode_slide
from ..pit.theme import CYAN


@scene
def grooveline():
    return mode_slide("grooveline", "Grooveline Multiball")


@scene
def grooveline_jackpot():
    return jackpot_on(CYAN, "grooveline-shot")


@scene
def grooveline_super_jackpot():
    return super_jackpot_on(CYAN)
