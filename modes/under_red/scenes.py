"""The red flag, on the apron, with what the restart is still worth."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.scenes import mode_slide
from ..shared.theme import READABLE, WHITE


@scene
def under_red():
    """Blank once the restart's hurry-up has run out."""
    worth = Text("{under_red.worth}", x=0.7, y=0.24, size=0.12, color=WHITE, font=READABLE)

    return Scene(mode_slide("red-flag", "Red Flag"), worth)
