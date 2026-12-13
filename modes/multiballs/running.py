"""Which multiballs there are, and whether one is on."""

from typing import Any

MULTIBALLS = ("grooveline", "luxury", "grand_prix", "red_line")


def is_running(machine: Any, name: str) -> bool:
    mode = machine.modes[name]
    return mode.active and not mode.stopping


def multiball_running(machine: Any) -> bool:
    return any(is_running(machine, name) for name in MULTIBALLS)


def ball_will_return(machine: Any) -> bool:
    """A ball that drains now comes back: a ball save is on, or a multiball's shoot again."""
    saves = machine.ball_saves.values()
    multiballs = machine.multiballs.values()
    return any(save.enabled for save in saves) or any(each.shoot_again for each in multiballs)
