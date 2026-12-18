"""Green Flag on the apron: the view from the driver's seat, out on the track, and the countdown."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..shared.scenes import drivers_seat
from ..shared.theme import DIMMED, LIME, READABLE, WHITE


@scene
def green_flag():
    return drivers_seat("green-flag-background", "green-flag-mirror")


@scene
def get_ready():
    words = Text("Get Ready", size=0.25, color=WHITE)
    return Scene(words.blinks(every=0.25, fade=True), background="000000")


def _over_the_flag(number, words):
    """The flag picture for a number of the countdown (0: they're off), dimmed, with words over
    it."""
    dimmed = Scene(background=DIMMED).placed()

    return Scene(Image(f"flag-{number}"), dimmed, words)


@scene
def countdown():
    number = Text("{green_flag.countdown}", size=0.625, color="{green_flag.countdown_color}")
    return _over_the_flag("{green_flag.countdown}", number)


@scene
def race():
    return _over_the_flag(0, Text("Race!", size=0.42, color=LIME))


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
        words.blinks(every=0.25, fade=True),
        time,
    )
