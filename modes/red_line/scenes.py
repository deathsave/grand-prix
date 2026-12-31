"""Red Line, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.scenes import a_jackpot, a_super_jackpot, mode_slide, slide_pictures
from ..shared.theme import RED, title_text

PICTURE = "red-line"
ARRIVES_WITH = slide_pictures(PICTURE)


@scene
def red_line():
    shift = title_text("{red_line.shift}", y=0.7, size=0.25, color=RED)    # "SHIFT!" at red line
    return Scene(mode_slide(PICTURE, "Red Line"), shift.blinks(every=0.25, will_fade=True))


@scene
def red_line_jackpot():
    return a_jackpot("red_line")


@scene
def red_line_super_jackpot():
    return a_super_jackpot("red_line")
