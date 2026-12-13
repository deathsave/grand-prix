"""The extra ball's lit, on the apron."""

from vukery.media.scenes import Image, Scene, scene


@scene
def extra_ball():
    return Scene(Image("extra-ball"))
