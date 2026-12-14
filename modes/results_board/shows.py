"""The bonus's lights and chimes."""

from vukery.shows import HOLD, show, step

# one insert's second, as the 1976 game's: five quick chimes, then a breath
BEAT = (0.15, 0.15, 0.15, 0.15, 0.4)


@show
def luxury_countdown(inserts: int):
    """The inserts come on, and from the top, one goes out each second, to five chimes."""
    chain = [f"l_bonus{number:02}" for number in range(1, inserts + 1)]
    for lit in range(inserts - 1, -1, -1):
        lights = {light: "on" if place < lit else "off" for place, light in enumerate(chain)}
        for seconds in BEAT:
            yield step(seconds, lights=lights, coils="c_chime1")
    yield step(HOLD)
