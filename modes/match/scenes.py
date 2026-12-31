"""The match, on the apron, with the tach and the number from `rev_match`."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import CYAN, pixel_text


@scene
def rev_match():
    number = pixel_text("{rev_match.number}", y=0.15, size=0.31, color=CYAN)
    return Scene(pixelated("match-{rev_match.reading}"), number)
