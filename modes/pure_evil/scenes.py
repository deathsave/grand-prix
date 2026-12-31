"""Pure Evil, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated

PICTURE = "pure-evil"
ARRIVES_WITH = (PICTURE,)


@scene
def pure_evil():
    return Scene(pixelated(PICTURE).blinks(every=0.5, will_fade=True))
