"""The way out of a red flag, in lights: up the pit's inserts, to the Pot Hole by GRAND."""

from vukery.shows import frames, show

from ..shared.theme import RED, WHITE

PIT = ("l_pit_arrow2", "l_pit_arrow1", "l_pit_fuel", "l_pit_lube", "l_pit_tires")


@show
def pit_chase():
    """Red runs up, then a beat of dark before the next run."""
    return frames(
        """
        R....
        .R...
        ..R..
        ...R.
        ....R
        .....
        .....
        """,
        lights=PIT,
        every=0.12,
        colors={"R": RED},
    )


@show
def grand_flash(every=0.35):
    """Its first two lights take turns: faster as the restart's worth drops (`under_red`)."""
    return frames(
        """
        W.
        .W
        """,
        lights=("l_grand1", "l_grand2"),
        every=every,
        colors={"W": WHITE},
    )
