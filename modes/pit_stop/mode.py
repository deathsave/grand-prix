"""Pit Stop: the first ball's hurry-up. Plunged from the pit on ball 1, before the driver has
raced, a pit stop's worth counts down from 50,000 for 30 seconds: fill up and get under green
before it's gone, and it pays what's left. Drain, even into a ball save, and it's gone. The
Backfire skill shot is the fastest pit stop of all: it pays what's left too, on top of its own
award. After the first race, Backfire Pops is the way back.
"""

from vukery import Mode, on

from ..shared.arrivals import arrive
from .scenes import ARRIVES_WITH, pit_stop, pit_stop_clock

WORTH = 50000
LEAST = 5000                  # what it's worth as the time runs out
LASTS = 30
SHOWN_FOR = 2                 # seconds its slide is up, before the clock in the corner
LATE_WITH = 5                 # seconds left
BEFORE_SAVES = 1500           # a drain, before a ball save claims it (and after ball search's)


class PitStop(Mode):
    priority = 2800           # over the pit's scene
    start_on = "pit_stop_hurry_up"
    stop_on = ("mode_under_red_started", "ball_will_end", "outlane_save_redeemed")
    stop_after = LASTS
    scenes = (pit_stop, pit_stop_clock)

    def cue(self, cue):         # the first plunge of the game
        cue.start_game()
        cue.plunge()

    def mode_start(self):
        self.worth = self.count_from("worth", WORTH, to=LEAST, seconds=LASTS)

        arrive(self, pit_stop, ARRIVES_WITH, is_dimmed=True, seconds=SHOWN_FOR)
        self.show_scene(pit_stop_clock, is_overlay=True)
        self.play_sound("pit_stop", max_queue_time=1)

        self.delay("late", LASTS - LATE_WITH, lambda: self.play_sound("late"))

    @on.event("mode_green_flag_started")
    def made_it(self):
        """Green Flag's countdown has the apron: the pit crew says it, and the points go up."""
        if self.is_stopping:
            return
        worth = self.worth.value

        self.score(worth, "pit_stop_made")
        self.play_sound("pit_done", max_queue_time=1)
        self.post("pit_stop_made", points=worth)
        self.stop()

    @on.event("ball_drain", priority=BEFORE_SAVES)
    def drained(self, balls=0):
        """A drain loses it, even one a ball save puts back."""
        if balls > 0:
            self.stop()
