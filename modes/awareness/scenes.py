"""The extra ball, on the apron: it's lit, then it's collected."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import GOLD, WHITE, title_text

PICTURE = "extra-ball"
ARRIVES_WITH = (PICTURE,)


@scene
def extra_ball():
    return Scene(pixelated(PICTURE))


@scene
def extra_ball_collected():
    words = title_text("Extra Ball!", size=0.34, color=WHITE)
    return Scene(words.blinks(every=0.25, will_fade=True), background=GOLD)
