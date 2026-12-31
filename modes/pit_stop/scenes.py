"""Pit Stop on the apron: its slide, then its clock over the pit's gauges."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import AQUA, DIMMED, WHITE, pixel_text, title_text

PICTURE = "mystery-fuel"          # the tank running low
ARRIVES_WITH = (PICTURE,)

CLOCK_WIDTH = 0.34            # of the display
CLOCK_HEIGHT = 0.11


@scene
def pit_stop():
    title = title_text("Pit Stop!", y=0.66, size=0.22, color=AQUA)
    worth = pixel_text("{pit_stop.worth}", y=0.38, size=0.2, color=WHITE)
    hint = pixel_text("Fill up and get under green!", y=0.16, size=0.07, color=WHITE)
    shade = Scene(background=DIMMED)

    return Scene(
        pixelated(PICTURE),
        shade.placed(),
        title.blinks(every=0.25, will_fade=True),
        worth,
        hint,
    )


@scene
def pit_stop_clock():
    """At the top, between the lube gauge and the tip's hint: what the pit stop's still worth."""
    worth = pixel_text(
        "PIT STOP  {pit_stop.worth}",
        size=0.45,
        color=AQUA,
    )
    box = Scene(
        worth,
        background="000000aa",    # aa: two thirds black, so the pit shows a little
        corner_radius=0.3,
        corners=("bottom_left", "bottom_right"),
    )
    top = box.placed(
        x=0.5,
        y=1 - CLOCK_HEIGHT / 2,
        width=CLOCK_WIDTH,
        height=CLOCK_HEIGHT,
    )

    return Scene(top)
