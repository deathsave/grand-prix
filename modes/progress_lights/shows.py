"""The progress lights' shows."""

from vukery.shows import show, step

SWEEP_EVERY = 0.07            # seconds an insert, on the way up
FLASH_EVERY = 0.15            # then the ones lit, off and on
FLASHES = 2


def sweep_seconds(inserts):
    return SWEEP_EVERY * inserts + FLASH_EVERY * 2 * FLASHES


@show
def luxury_sweep(inserts):
    """Up the Luxury inserts that are lit, one by one from the first, then they flash: how far the
    game's Luxury has got, after a bonus has counted this ball's out."""
    for lit in range(1, len(inserts) + 1):
        lights = {light: "on" if place < lit else "off" for place, light in enumerate(inserts)}
        yield step(SWEEP_EVERY, lights=lights)

    for _ in range(FLASHES):
        yield step(FLASH_EVERY, lights=dict.fromkeys(inserts, "off"))
        yield step(FLASH_EVERY, lights=dict.fromkeys(inserts, "on"))
