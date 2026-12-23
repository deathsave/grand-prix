"""The multiplier going up, on the apron: a band across the bottom, over whatever's there."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import GOLD, WHITE

BAND_HEIGHT = 0.3             # of the display: under a jackpot's words


@scene
def multiplier_raised():
    words = Text("{multiplier.times}X MULTIPLIER!", size=0.6, color=WHITE)
    band = Scene(words.blinks(every=0.25, will_fade=True), background=GOLD)

    return Scene(band.placed(y=BAND_HEIGHT / 2, height=BAND_HEIGHT))
