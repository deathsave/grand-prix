"""Every light, and where it is, so a show can sweep across the machine.

The places are the dashboard's (`config/dashboard.yaml`): drag a light there in `vuk me` and the
show follows. Its picture has the backbox on the left and the playfield on the right.
"""

import re
from dataclasses import dataclass
from typing import Any

PLAYFIELD = (0.5375, 0.0, 1.0, 1.0)               # left, bottom, right, top, in the picture
BACKBOX = (0.025, 0.454, 0.525, 0.973)

# these mean something between games too, so the show leaves them alone
NOT_IN_THE_SHOW = {
    "l_backbox_game_over",
    "l_backbox_tilt",
    "l_backbox_shoot_again",
    "l_shoot_again",
}


@dataclass(frozen=True)
class Lamp:
    name: str
    x: float                  # 0 is the left side, 1 the right
    y: float                  # 0 is the flippers, 1 the back; the backbox is above it, up to 1.6
    in_color: bool            # an LED. The others are only on or off
    in_backbox: bool
    group: str                # "l_loop07" is number 7 of "loop"
    number: int


def lamps(machine: Any) -> list[Lamp]:
    places = machine.config.section("dashboard")["playfield"]
    leds = {light.name for light in machine.light_groups["tag_rgb"]}
    leds |= {light.name for light in machine.light_groups["tag_lights_player_up"]}
    return [
        _lamp(name, places[name], name in leds)
        for name in sorted(machine.lights)
        if name in places and name not in NOT_IN_THE_SHOW
    ]


def _lamp(name: str, place: tuple[float, float], in_color: bool) -> Lamp:
    in_backbox = place[0] < PLAYFIELD[0]
    left, bottom, right, top = BACKBOX if in_backbox else PLAYFIELD
    x = (place[0] - left) / (right - left)
    y = (place[1] - bottom) / (top - bottom)

    numbered = re.fullmatch(r"l_(.*?)_?(\d+)", name)
    group, number = numbered.groups() if numbered else (name.removeprefix("l_"), 0)
    return Lamp(
        name,
        x,
        1.05 + y * 0.55 if in_backbox else y,
        in_color,
        in_backbox,
        group,
        int(number),
    )
