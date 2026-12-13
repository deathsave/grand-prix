"""Red Line, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..multiballs.scenes import jackpot_on, super_jackpot_on
from ..pit.scenes import mode_slide
from ..pit.theme import RED


@scene
def red_line():
    shift = Text("{red_line.shift}", y=0.7, size=0.25, color=RED)    # "SHIFT!" at the red line
    return Scene(mode_slide("red-line", "Red Line"), shift.blinks(every=0.25, fade=True))


@scene
def red_line_jackpot():
    return jackpot_on(RED)


@scene
def red_line_super_jackpot():
    return super_jackpot_on(RED)
