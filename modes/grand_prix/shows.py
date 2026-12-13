"""Grand Prix Multiball's lights: chases toward the three holes, at about the music's beat."""

from vukery.shows import show, step

BEAT = 0.43

GRAND = [f"l_grand{number}" for number in range(5, 0, -1)]      # from the D
PRIX = [f"l_prix{number}" for number in range(1, 5)]


@show
def grand_chase():
    """GRAND lights up and stays on, then it all goes out and starts over."""
    yield step(BEAT, lights={"tag_lights_grand": "off"})
    for light in GRAND:
        yield step(BEAT, lights={light: "on"})


@show
def prix_chase():
    yield step(BEAT, lights={"tag_lights_prix": "off"})
    for light in PRIX:
        yield step(BEAT, lights={light: "on"})


@show
def swerves():
    """The two take turns."""
    yield step(BEAT, lights={"l_swerve1": "on", "l_swerve2": "off"})
    yield step(BEAT, lights={"l_swerve1": "off", "l_swerve2": "on"})
