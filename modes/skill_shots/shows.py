"""The skill shots' lights and chimes."""

from vukery.shows import show, step

TOP = ("l_swerve1", "l_backfire", "l_swerve2")
CHIMES = ("c_chime1", "c_chime2", "c_chime3")


@show
def swerve():
    """The lights at the top swing across to the Backfire Hole, and back."""
    for light, seconds in (
        ("l_swerve1", 0.2),
        ("l_backfire", 1),
        ("l_swerve2", 0.2),
        ("l_backfire", 1),
    ):
        yield step(seconds, lights=dict.fromkeys(TOP, "off") | {light: "on"})


@show
def off_the_line_chimes():
    """Up the chimes, twice."""
    for rest in (0.25, 0.4):
        for chime, seconds in zip(CHIMES, (0.1, 0.1, rest), strict=True):
            yield step(seconds, coils=chime)
