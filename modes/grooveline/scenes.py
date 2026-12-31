"""Grooveline Multiball, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import a_jackpot, a_super_jackpot, mode_slide, slide_pictures

PICTURE = "grooveline"
ARRIVES_WITH = slide_pictures(PICTURE)


@scene
def grooveline():
    return mode_slide(PICTURE, "Grooveline Multiball")


@scene
def grooveline_jackpot():
    return a_jackpot("grooveline")


@scene
def grooveline_super_jackpot():
    return a_super_jackpot("grooveline")
