"""The tilt warnings, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import ORANGE, RED


@scene
def danger():
    return Scene(Text("Danger", size=0.29, color=ORANGE))


@scene
def danger_danger():
    words = Text("Danger, Danger", size=0.21, color=ORANGE)
    return Scene(words.blinks(every=0.25, will_fade=True))


@scene
def tilted_out():
    words = Text("TILT", size=0.375, color=RED)
    return Scene(words.blinks(every=0.5, will_fade=True))
