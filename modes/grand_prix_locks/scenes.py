"""A ball locked, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated

PICTURE = "ball-locked"
ARRIVES_WITH = (PICTURE,)


@scene
def ball_locked():
    return Scene(pixelated(PICTURE))
