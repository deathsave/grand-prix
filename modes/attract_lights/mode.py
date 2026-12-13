"""The light show between games. Its acts are in `acts.py`."""

from typing import Any

from vukery import Mode

from .lamps import lamps
from .shows import attract


class AttractLights(Mode):
    priority = 100
    start_on = "mode_attract_started"
    stop_on = "mode_attract_will_stop"
    game_mode = False         # it runs between games
    stop_on_ball_end = False

    def __init__(self, machine: Any) -> None:
        super().__init__(machine)
        self.show = attract(lamps(machine))       # 42 seconds of frames: worked out once

    def mode_start(self, **_: Any) -> None:
        self.play_show(self.show)
