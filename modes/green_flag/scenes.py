"""Green Flag on the apron: the view from the driver's seat, out on the track."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..shared.scenes import drivers_seat
from ..shared.theme import DIMMED, LIME, READABLE, WHITE


@scene
def green_flag():
    return drivers_seat("green-flag-background", "green-flag-mirror")


@scene
def turn():
    """Turn 1 at the spinner, turn 2 in the Grooveline lane, then the lap, each for a second."""
    words = Text("{green_flag.turn}", size=0.2, color=LIME)
    shade = Scene(background=DIMMED)

    return Scene(Image("green-flag-background"), shade.placed(), words)


@scene
def good_lap():
    words = Text("Good lap!", y=0.62, size=0.25, color=LIME)
    time = Text(
        "{green_flag.lap_time} s   {green_flag.lap_bonus:,}",
        y=0.32,
        size=0.12,
        color=WHITE,
        font=READABLE,
    )
    shade = Scene(background=DIMMED)

    return Scene(
        Image("green-flag-background"),
        shade.placed(),
        words.blinks(every=0.25, will_fade=True),
        time,
    )
