"""Red Line, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.scenes import jackpot_on, mode_slide, super_jackpot_on
from ..shared.theme import RED


@scene
def red_line():
    shift = Text("{red_line.shift}", y=0.7, size=0.25, color=RED)    # "SHIFT!" at the red line
    return Scene(mode_slide("red-line", "Red Line"), shift.blinks(every=0.25, does_fade=True))


@scene
def red_line_jackpot():
    return jackpot_on(RED)


@scene
def red_line_super_jackpot():
    return super_jackpot_on(RED)
