"""The match, on the apron, with the tach and the number from `rev_match`."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import CYAN, pixel_text, title_text


@scene
def rev_match():
    words = title_text("Rev Match", x=0.49, y=0.82, size=0.17, color=CYAN)      # over the tach
    number = pixel_text("{rev_match.number}", y=0.15, size=0.31, color=CYAN)
    return Scene(pixelated("match-{rev_match.reading}"), words, number)
