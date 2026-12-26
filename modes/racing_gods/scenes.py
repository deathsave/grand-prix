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


@scene
def smooth_sailing():
    return Scene(Image("mystery-smooth"))


@scene
def slipstream():
    return Scene(Image("mystery-slipstream"))


@scene
def wear():
    return Scene(Image("mystery-wear"))


@scene
def bad_luck():
    return Scene(Image("red-flag"))
