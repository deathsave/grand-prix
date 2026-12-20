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
    return Scene(words.blinks(every=0.25, does_fade=True), background="000000")


FLAGS_FADE = 1                # seconds: a flag fades into the next over the second between numbers
OVER_THE_FLAG = "00000080"    # 80: half black, so the flag shows through
OUTLINE = 5                   # pixels of black around the numbers, to read over the flag


@scene
def countdown():
    """3, 2, 1, Race!, each over its flag picture (flag-3 to flag-0), dimmed, fading from one flag
    into the next."""
    flag = Image("flag-{green_flag.flag}", crossfade=FLAGS_FADE)
    dimmed = Scene(background=OVER_THE_FLAG).placed()
    # one of these says something at a time
    number = Text(
        "{green_flag.countdown}",
        size=0.625,
        color="{green_flag.countdown_color}",
        outline_width=OUTLINE,
    )
    race = Text("{green_flag.race}", size=0.42, color=LIME, outline_width=OUTLINE)

    return Scene(flag, dimmed, number, race)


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
        words.blinks(every=0.25, does_fade=True),
        time,
    )
