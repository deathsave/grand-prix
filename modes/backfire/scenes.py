"""Backfire Pops, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import mode_slide, slide_pictures

PICTURE = "backfire"
ARRIVES_WITH = slide_pictures(PICTURE)


@scene
def backfire():
    return mode_slide(PICTURE, "Backfire Pops, Alright!")
