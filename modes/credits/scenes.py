"""A quarter dropping in, or the lack of one, on the apron."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..shared.theme import CYAN, DIMMED, PINK, READABLE, WHITE, YELLOW


@scene
def credits_added():
    start = Text("Press Start", y=0.13, size=0.09, color=PINK)

    return _over_the_car(
        Text("Credits", y=0.82, size=0.15, color=CYAN),
        Text("{credits.value}", y=0.52, size=0.3, color=YELLOW, font=READABLE),
        Text("{credits.pricing}", y=0.27, size=0.065, color=WHITE, font=READABLE),
        start.blinks(every=0.25, will_fade=True),
    )


@scene
def credits_needed():
    insert = Text("Insert Coins", y=0.6, size=0.2, color=YELLOW)

    return _over_the_car(
        insert.blinks(every=0.25, will_fade=True),
        Text("{credits.pricing}", y=0.35, size=0.075, color=WHITE, font=READABLE),
    )


def _over_the_car(*words):
    shade = Scene(background=DIMMED)
    return Scene(Image("splash"), shade.placed(), *words)
