"""The apron display in the pit: the view from the driver's seat (MPF: pit_slide)."""

from vukery.media.scenes import Image, Scene, Text, scene

from .theme import CYAN, PINK, WHITE


@scene
def pit():
    driver = Text("{player.name}", x=0.545, y=0.095, size=0.11, color=CYAN)
    laps = Text("Laps: {player.lap_count}", x=0.61, y=0.16, size=0.07, color=PINK, anchor="left")
    ball = Text("Ball: {player.ball}", x=0.61, y=0.088, size=0.07, color=WHITE, anchor="left")

    # Stand-ins for MPF's gauge pictures (fuel-0 to tires-2): an image can't follow a value yet
    lube = Text("LUBE", x=0.09, y=0.86, size=0.08, color="{pit.lube_color}")
    tires = Text("TIRES", x=0.3, y=0.57, size=0.08, color="{pit.tires_color}")
    fuel = Text("FUEL", x=0.12, y=0.14, size=0.08, color="{pit.fuel_color}")

    return Scene(
        Image("pit-background"),
        Image("pit-mirror"),
        Image("rear-view"),
        fuel,
        lube,
        tires,
        laps,
        ball,
        driver,
    )
