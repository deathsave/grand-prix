"""Red Line, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.scenes import a_jackpot, a_super_jackpot, mode_slide, slide_pictures
from ..shared.theme import OUTLINE, RED, title_text

PICTURE = "red-line"
ARRIVES_WITH = slide_pictures(PICTURE)
AT_THE_RED_LINE = "red-line-shot"         # the tach in the red, and the ball to shift with
SHIFT_WITH = slide_pictures(AT_THE_RED_LINE)


@scene
def red_line():
    shift = title_text("{red_line.shift}", y=0.7, size=0.25, color=RED)    # "SHIFT!" at red line
    return Scene(mode_slide(PICTURE, "Red Line"), shift.blinks(every=0.25, will_fade=True))


@scene
def red_line_shift():
    """At the red line, until it shifts."""
    shift = title_text("SHIFT!", y=0.7, size=0.25, color=RED, outline_width=OUTLINE)
    return Scene(mode_slide(AT_THE_RED_LINE, "Red Line"), shift.blinks(every=0.25, will_fade=True))


@scene
def red_line_jackpot():
    return a_jackpot("red_line")


@scene
def red_line_super_jackpot():
    return a_super_jackpot("red_line")
