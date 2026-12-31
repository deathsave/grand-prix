"""A quarter dropping in, or the lack of one, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.scenes import the_car
from ..shared.theme import CYAN, DIMMED, PINK, WHITE, YELLOW, pixel_text, title_text


@scene
def credits_added():
    start = pixel_text("Press Start", y=0.13, size=0.09, color=PINK)

    return _over_the_car(
        pixel_text("Credits", y=0.82, size=0.15, color=CYAN),
        pixel_text("{credits.value}", y=0.52, size=0.3, color=YELLOW),
        pixel_text("{credits.pricing}", y=0.27, size=0.065, color=WHITE),
        start.blinks(every=0.25, will_fade=True),
    )


@scene
def credits_needed():
    insert = title_text("Insert Coins", y=0.6, size=0.2, color=YELLOW)

    return _over_the_car(
        insert.blinks(every=0.25, will_fade=True),
        pixel_text("{credits.pricing}", y=0.35, size=0.075, color=WHITE),
    )


def _over_the_car(*words):
    shade = Scene(background=DIMMED)
    return Scene(the_car(), shade.placed(), *words)
