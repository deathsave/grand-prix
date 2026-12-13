"""Lap of Luxury's inserts."""

from vukery.shows import HOLD, show, step

BLINK = 0.3


@show
def collected(insert):
    """It blinks twice, then stays on."""
    for _ in range(2):
        yield step(BLINK, lights={insert: "on"})
        yield step(BLINK, lights={insert: "off"})
    yield step(HOLD, lights={insert: "on"})
