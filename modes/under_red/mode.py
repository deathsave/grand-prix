"""Under Red: a multi-car wreck stops the race.

The switches score like the pit's, and filling up (or Backfire) doesn't get you out. The Pot Hole
does, with a fresh green flag, or a drain: the next ball starts in the pit.
"""

from vukery import Mode, on

from .scenes import under_red
from .shows import grand_flash, pit_chase

REMIND_EVERY = 20


class UnderRed(Mode):
    priority = 2500
    start_on = ("red_flag", "debug_under_red")
    stop_on = "under_red_cleared"
    scenes = (under_red,)

    def cue(self, cue):
        cue.mode("green_flag")
        cue.post("green_flag_under_red")

    def mode_start(self):
        self.show_scene(under_red)
        self.play_show(pit_chase)             # up the pit's inserts, toward the Pot Hole…
        self.play_show(grand_flash)           # …where GRAND flashes

        self.play_sound("crash")
        self.play_sound("red_flag", delay=3)
        self.every("remind", REMIND_EVERY, lambda: self.play_sound("red_flag_reminder"))

    @on.switch("s_hole_grand")
    def pot_hole(self):
        self.post("under_red_cleared")        # Green Flag starts on it
