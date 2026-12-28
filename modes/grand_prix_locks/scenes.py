"""A ball locked, on the apron."""

from vukery.media.scenes import Image, Scene, scene


@scene
def ball_locked():
    return Scene(Image("ball-locked"))
