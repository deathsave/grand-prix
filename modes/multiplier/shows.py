"""The multiplier going up, on its inserts and the chimes."""

from vukery.shows import show, step

CHIMES = ("c_chime1", "c_chime2", "c_chime3")     # low to high
CLIMB_EVERY = 0.15            # seconds an insert, on the way up
FLASH_EVERY = 0.12            # then the one that's lit, off and on
FLASHES = 4


@show
def multiplier_climb(inserts):
    """Up the inserts to the one now lit, a chime each, higher each time; then it flashes."""
    for lit, chime in enumerate(CHIMES[: len(inserts)], start=1):
        lights = {light: "on" if place < lit else "off" for place, light in enumerate(inserts)}
        yield step(CLIMB_EVERY, lights=lights, coils=chime)

    top = inserts[-1]
    for _ in range(FLASHES):
        yield step(FLASH_EVERY, lights={top: "off"})
        yield step(FLASH_EVERY, lights={top: "on"})
