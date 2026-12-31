"""A scene's pictures arriving, over the apron's scene and its other overlays."""

from vukery.media.scenes import Scene, Shader, scene

from ..shared.arrivals import ARRIVES_IN, LAYERS
from ..shared.pixels import PIXEL


@scene
def arriving():
    """Up to three pictures, by name; a layer without one isn't drawn. The first, the background,
    dissolves in; what goes over it (a mirror, a frame, a corner) is there from the start."""
    return Scene(*(_layer(number) for number in range(LAYERS)))


def _layer(number):
    values = {
        "seconds": ARRIVES_IN if number == 0 else 0,       # 0: there already
        "resting": PIXEL,
        "brightness": "{arrivals.brightness}",
    }
    return Shader("pixelate", picture=f"{{arrivals.layer{number}}}", values=values)
