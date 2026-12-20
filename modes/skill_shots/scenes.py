"""The Off the Line skill shot, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import GOLD, WHITE


@scene
def off_the_line():
    words = Text("Off the line!", y=0.6, size=0.25, color=WHITE)
    worth = Text("SKILL SHOT  25,000", y=0.32, size=0.12, color=WHITE)
    return Scene(words.blinks(every=0.25, will_fade=True), worth, background=GOLD)
