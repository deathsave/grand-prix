"""The first plunge: ball 1, out of the pit before ever racing, starts Pit Stop, a pit stop's
worth counting down (`pit_stop`). After that, Backfire Pops is the way back under green.
"""

from vukery import Mode, on


class FirstPlunge(Mode):
    priority = 100            # with the pit
    start_on = "mode_pit_started"

    def mode_start(self):
        self.plunged = False

    @on.event("ball_plunged")
    def first_plunge(self):
        first_time = self.player.ball == 1 and not self.player.is_green_flag_completed
        if first_time and not self.plunged and not self.is_running("green_flag"):
            self.post("pit_stop_hurry_up")
        self.plunged = True
