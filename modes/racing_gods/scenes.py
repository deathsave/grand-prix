"""The Racing Gods' gifts, on the apron, as each is given."""

from vukery.media.scenes import Image, Scene, scene


@scene
def safety_car():
    return Scene(Image("mystery-safety-car"))


@scene
def heart():
    return Scene(Image("mystery-heart"))


@scene
def sponsor():
    return Scene(Image("mystery-sponsor"))
