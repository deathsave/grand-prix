"""Pit Stop: the first ball's hurry-up. Plunged from the pit on ball 1, before the driver has
raced, a pit stop's worth counts down from 50,000 for 30 seconds: fill up and get under green
before it's gone, and it pays what's left. After the first race, Backfire Pops is the way back.
"""

from vukery import Mode, on

from .scenes import pit_stop, pit_stop_clock

WORTH = 50000
LEAST = 5000                  # what it's worth as the time runs out
LASTS = 30
TICK = 0.1                    # seconds between the countdown's steps
SHOWN_FOR = 2                 # seconds its slide is up, before the clock in the corner
LATE_WITH = 5                 # seconds left


class PitStop(Mode):
    priority = 2800           # over the pit's scene
    start_on = "pit_stop_hurry_up"
    stop_on = (
        "mode_under_red_started",
        "pit_stop_over",
        "ball_will_end",
    )
    scenes = (pit_stop, pit_stop_clock)

    def cue(self, cue):         # the first plunge of the game
        cue.start_game()
        cue.plunge()

    def mode_start(self):
        self.started_at = self.machine.now()

        self.publish(worth=WORTH)
        self.show_scene(pit_stop, seconds=SHOWN_FOR)
        self.show_scene(pit_stop_clock, overlay=True)
        self.play_sound("pit_stop", max_queue_time=1)

        self.every("tick", TICK, self.tick)
        self.delay("late", LASTS - LATE_WITH, lambda: self.play_sound("late"))
        self.delay("over", LASTS, lambda: self.post("pit_stop_over"))

    def worth(self):
        """Down from WORTH to LEAST over LASTS seconds, in tens."""
        left = max(LASTS - (self.machine.now() - self.started_at), 0)
        worth = LEAST + (WORTH - LEAST) * left / LASTS
        return int(worth) // 10 * 10

    def tick(self):
        self.publish(worth=self.worth())

    @on.event("skill_backfire_hit")    # it starts Green Flag, with its own award
    def skill_shot(self):
        self.stop()

    @on.event("mode_green_flag_started")
    def made_it(self):
        """Green Flag's countdown has the apron: the pit crew says it, and the points go up."""
        if self.stopping:
            return
        worth = self.worth()

        self.score(worth, "pit_stop_made")
        self.play_sound("pit_done", max_queue_time=1)
        self.post("pit_stop_made", points=worth)
        self.stop()
