"""Tune Up: in the pit, the left inlane fills a low resource, picked at random (`tune_up`, which
the pit fills). Not while the left lanes are bridged (`is_left_lanes_working`).
"""

from vukery import Mode, on

from ..shared.resources import FULL, RESOURCES, level


class TuneUp(Mode):
    priority = 100            # with the pit
    start_on = "mode_pit_started"

    @on.switch("s_inlane1")
    def tune_up(self):
        if not self.machine.variables.get("is_left_lanes_working"):
            return
        low = [resource for resource in RESOURCES if level(self.player, resource) < FULL]
        if not low or self.is_running("green_flag"):
            return

        self.play_sound("tune_up")
        self.post("tune_up", resource=self.machine.random.choice(low))
