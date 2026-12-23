"""How vuk me's mode list, and game.cue in specs, get to a mode: the steps several share."""


def fuel_up(cue):
    """Fuel up from the pit: Green Flag, and what runs with it."""
    cue.mode("pit_stop")
    cue.switch("s_pit_fuel")
