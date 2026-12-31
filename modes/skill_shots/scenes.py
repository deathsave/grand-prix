"""The Off the Line skill shot, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.theme import GOLD, WHITE, pixel_text, title_text


@scene
def off_the_line():
    words = title_text("Off the line!", y=0.6, size=0.25, color=WHITE)
    worth = pixel_text("SKILL SHOT  25,000", y=0.32, size=0.12, color=WHITE)
    return Scene(words.blinks(every=0.25, will_fade=True), worth, background=GOLD)
