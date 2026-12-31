"""The red flag, on the apron, with what the restart is still worth."""

from vukery.media.scenes import Scene, scene

from ..shared.scenes import mode_slide, slide_pictures
from ..shared.theme import WHITE, pixel_text

PICTURE = "red-flag"
ARRIVES_WITH = slide_pictures(PICTURE)


@scene
def under_red():
    """Blank once the restart's hurry-up has run out."""
    worth = pixel_text("{under_red.worth}", x=0.7, y=0.24, size=0.12, color=WHITE)

    return Scene(mode_slide(PICTURE, "Red Flag"), worth)
