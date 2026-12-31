"""The tilt warnings, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.theme import ORANGE, RED, title_text


@scene
def danger():
    return Scene(title_text("Danger", size=0.29, color=ORANGE))


@scene
def danger_danger():
    words = title_text("Danger, Danger", size=0.21, color=ORANGE)
    return Scene(words.blinks(every=0.25, will_fade=True))


@scene
def tilted_out():
    words = title_text("TILT", size=0.375, color=RED)
    return Scene(words.blinks(every=0.5, will_fade=True))
