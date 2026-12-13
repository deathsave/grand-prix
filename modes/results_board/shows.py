"""The bonus's lights and chimes."""

from vukery.shows import HOLD, show, step

CHIMES = 5                    # a second


@show
def luxury_countdown(inserts: int):
    """The inserts come on, and from the top, one goes out each second."""
    chain = [f"l_bonus{number:02}" for number in range(1, inserts + 1)]
    for lit in range(inserts - 1, -1, -1):
        lights = {light: "on" if place < lit else "off" for place, light in enumerate(chain)}
        yield step(1 / CHIMES, lights=lights, coils="c_chime1")
        for _ in range(CHIMES - 1):
            yield step(1 / CHIMES, coils="c_chime1")
    yield step(HOLD)
