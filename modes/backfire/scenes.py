"""Backfire Pops, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import mode_slide


@scene
def backfire():
    return mode_slide("backfire", "Backfire Pops, Alright!")
