"""Under Red: a multi-car wreck stops the race.

The switches score like the pit's, and filling up (or Backfire) doesn't get you out. The Pot Hole
does, with a fresh green flag, or a drain: the next ball starts in the pit.
"""

from typing import Any

from vukery import Mode, on

from .scenes import under_red
from .shows import grand_flash, pit_chase

REMIND_EVERY = 20


class UnderRed(Mode):
    priority = 2500
    start_on = ("red_flag", "debug_under_red")
    stop_on = "under_red_cleared"
    scenes = (under_red,)

    def mode_start(self, **_: Any) -> None:
        self.show_scene(under_red)
        self.play_show(pit_chase)             # up the pit's inserts, toward the Pot Hole…
        self.play_show(grand_flash)           # …where GRAND flashes

        self.play_sound("crash")
        self.play_sound("red_flag", delay=3)
        self.delay("remind", REMIND_EVERY, self.remind)

    def remind(self) -> None:
        self.play_sound("red_flag_reminder")
        self.delay("remind", REMIND_EVERY, self.remind)

    @on.switch("s_hole_grand")
    def pot_hole(self) -> None:
        self.post("under_red_cleared")        # Green Flag starts on it
