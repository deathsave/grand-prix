"""The way into Backfire Pops, for 15 seconds after leaving Green Flag.

Hit the spinner, then get into the Backfire Hole, which holds the ball while the mode introduces
itself.
"""

from vukery import Mode, on

LASTS = 15
REMIND_WITH = 10              # seconds left
LATE_WITH = 1


class BackfireHurryUp(Mode):
    priority = 2900
    start_on = "start_backfire_qualification"
    stop_on = (
        "mode_green_flag_started",
        "mode_backfire_started",
        "mode_under_red_started",
        "backfire_hurry_up_over",
    )

    def cue(self, cue):         # back to the pit from the race
        cue.mode("green_flag")
        cue.post("pit_required_lube")

    def mode_start(self):
        self.spun = False
        self.delay("remind", LASTS - REMIND_WITH, lambda: self.play_sound("backfire_reminder"))
        self.delay("late", LASTS - LATE_WITH, lambda: self.play_sound("late"))
        self.delay("over", LASTS, lambda: self.post("backfire_hurry_up_over"))

    @on.switch("s_spinner")
    def spinner(self):
        self.spun = True

    @on.switch("s_hole_backfire")
    def hole(self):
        if self.spun:
            self.post("backfire_qualified")
