"""What the modes' scenes are made of, on the apron."""

from vukery.media.scenes import Image, Scene, Text

from .theme import CYAN, PINK, READABLE, WHITE

TINT = "99"                   # how solid a jackpot's color is over its picture: 60%


def drivers_seat(background, mirror):
    """The view from the driver's seat: the gauges, the laps and the ball (MPF: pit_slide)."""
    driver = Text("{player.name}", x=0.545, y=0.095, size=0.11, color=CYAN)
    # in the same font as the tires' compound
    laps = Text(
        "Laps: {player.lap_count}",
        x=0.61,
        y=0.16,
        size=0.057,
        color=PINK,
        anchor="left",
        font=READABLE,
    )
    ball = Text(
        "Ball: {player.ball}",
        x=0.61,
        y=0.088,
        size=0.057,
        color=WHITE,
        anchor="left",
        font=READABLE,
    )

    # The gauges: a picture for each level, 0 (empty) to 2 (full)
    lube = Image("lube-{player.level_lube}", x=0.09, y=0.86, width=0.2625)
    tires = Image("tires-{player.level_tires}", x=0.3, y=0.57, width=0.3)
    # hards or softs (`tire_change`), as the pit says: it runs as long as the ball's in play
    compound = Text(
        "{pit_gauges.tires}",
        x=0.3,
        y=0.425,
        size=0.0375,
        color="{pit_gauges.tires_color}",
        font=READABLE,
    )
    fuel = Image("fuel-{player.level_fuel}", x=0.12, y=0.14, width=0.35)

    return Scene(
        Image(background),
        Image(mirror),
        Image("rear-view"),
        lube,
        tires,
        compound,
        fuel,
        laps,
        ball,
        driver,
    )


def mode_slide(image, name):
    """A special mode: its picture, with its name pulsing in the corner."""
    title = Text(name, x=0.7, y=0.09, size=0.108, color=WHITE)
    return Scene(Image(image), Image("overlay-right"), title.blinks(every=0.25, will_fade=True))


# --- the jackpots, over a multiball's scene, on its color


def jackpot_on(color, picture=None):
    """On the color, or with a picture (the mode's `-shot`) showing through it."""
    words = Text("Jackpot!", size=0.27, color=WHITE).blinks(every=0.25, will_fade=True)
    if picture is None:
        return Scene(words, background=color)

    tint = Scene(background=color + TINT)
    return Scene(Image(picture), tint.placed(), words)


def super_jackpot_on(color):
    words = Text("SUPER JACKPOT!", size=0.2, color=WHITE)
    return Scene(words.blinks(every=0.25, will_fade=True), background=color)
