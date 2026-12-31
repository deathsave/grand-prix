"""Green Flag on the apron: the view from the driver's seat, out on the track."""

from vukery.media.scenes import Scene, Shader, scene

from ..shared.pixels import PIXEL
from ..shared.scenes import drivers_seat
from ..shared.theme import DIMMED, LIME, WHITE, pixel_text, title_text


def track():
    """The track ahead at speed: streaked toward the far end, surging, shaken by the road."""
    return Shader("track", picture="green-flag-background", values={"block": PIXEL})


@scene
def green_flag():
    # at speed: the car behind shakes, drifts and goes in and out of focus
    mirror = Shader("rear_view", picture="green-flag-mirror", values={"block": PIXEL})
    return drivers_seat(track(), mirror)


@scene
def turn():
    """Turn 1 at the spinner, turn 2 in the Grooveline lane, then the lap, each for a second."""
    words = title_text("{green_flag.turn}", size=0.2, color=LIME)
    shade = Scene(background=DIMMED)

    return Scene(track(), shade.placed(), words)


@scene
def good_lap():
    words = title_text("Good lap!", y=0.62, size=0.25, color=LIME)
    time = pixel_text(
        "{green_flag.lap_time} s   {green_flag.lap_bonus:,}",
        y=0.32,
        size=0.12,
        color=WHITE,
    )
    shade = Scene(background=DIMMED)

    return Scene(
        track(),
        shade.placed(),
        words.blinks(every=0.25, will_fade=True),
        time,
    )
