"""The apron display in the pit, and what other modes' scenes are made of."""

from vukery.media.scenes import Image, Scene, Text, scene

from .theme import CYAN, PINK, WHITE


@scene
def pit():
    return drivers_seat("pit-background", "pit-mirror")


def drivers_seat(background: str, mirror: str) -> Scene:
    """The view from the driver's seat: the gauges, the laps and the ball (MPF: pit_slide)."""
    driver = Text("{player.name}", x=0.545, y=0.095, size=0.11, color=CYAN)
    laps = Text("Laps: {player.lap_count}", x=0.61, y=0.16, size=0.07, color=PINK, anchor="left")
    ball = Text("Ball: {player.ball}", x=0.61, y=0.088, size=0.07, color=WHITE, anchor="left")

    # The gauges: a picture for each level, 0 (empty) to 2 (full)
    lube = Image("lube-{player.level_lube}", x=0.09, y=0.86, width=0.2625)
    tires = Image("tires-{player.level_tires}", x=0.3, y=0.57, width=0.3)
    fuel = Image("fuel-{player.level_fuel}", x=0.12, y=0.14, width=0.35)

    return Scene(
        Image(background),
        Image(mirror),
        Image("rear-view"),
        lube,
        tires,
        fuel,
        laps,
        ball,
        driver,
    )


def mode_slide(image: str, name: str) -> Scene:
    """A special mode: its picture, with its name pulsing in the corner."""
    title = Text(name, x=0.7, y=0.09, size=0.108, color=WHITE)
    return Scene(Image(image), Image("overlay-right"), title.blinks(every=0.25, fade=True))
