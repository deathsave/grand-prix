"""The Racing Gods' gifts, on the apron, as each is given."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated


@scene
def safety_car():
    return Scene(pixelated("mystery-safety-car"))


@scene
def safety_car_save():
    """The safety car brings a drained ball back."""
    return Scene(pixelated("safety-car-ball-save"))


@scene
def heart():
    return Scene(pixelated("mystery-heart"))


@scene
def sponsor():
    return Scene(pixelated("mystery-sponsor"))


@scene
def smooth_sailing():
    return Scene(pixelated("mystery-smooth"))


@scene
def slipstream():
    return Scene(pixelated("mystery-slipstream"))


@scene
def fuel():
    return Scene(pixelated("mystery-fuel"))


@scene
def lube():
    return Scene(pixelated("mystery-lube"))


@scene
def tires():
    return Scene(pixelated("mystery-tires"))


@scene
def wear():
    return Scene(pixelated("mystery-wear"))


@scene
def bad_luck():
    return Scene(pixelated("mystery-wreck"))
