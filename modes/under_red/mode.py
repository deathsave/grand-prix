"""Under Red: a multi-car wreck stops the race.

The switches score like the pit's, and filling up (or Backfire) doesn't get you out. The Pot Hole
does, with a fresh green flag, or a drain: the next ball starts in the pit.

A red flag is rare (5 in 100 of the Racing Gods' draws), so its restart is a hurry-up: 100,000,
counting down to 10,000 over 20 seconds, with GRAND flashing faster as it drops. After that the Pot
Hole still restarts the race, for nothing.
"""

from vukery import Mode, on

from .scenes import under_red
from .shows import grand_flash, pit_chase

REMIND_EVERY = 20
WORTH = 100000
LEAST = 10000                 # what it's worth as the time runs out
LASTS = 20
TICK = 0.1                    # seconds between the countdown's steps
FLASHES = ((0, 0.35), (7, 0.2), (14, 0.1))      # from so many seconds in, GRAND flashes this fast


class UnderRed(Mode):
    priority = 2500
    start_on = ("red_flag", "debug_under_red")
    stop_on = "under_red_cleared"
    scenes = (under_red,)

    def cue(self, cue):
        cue.mode("green_flag")
        cue.post("green_flag_under_red")

    def mode_start(self):
        self.started_at = self.machine.now()
        self.is_hurrying = True

        self.publish(worth=f"{WORTH:,}")
        self.show_scene(under_red)
        self.play_show(pit_chase)             # up the pit's inserts, toward the Pot Hole…
        for seconds, every in FLASHES:        # …where GRAND flashes, faster and faster
            self.delay(f"flash{seconds}", seconds, lambda every=every: self.flash(every))

        self.play_sound("crash")
        self.play_sound("red_flag", delay=3)
        self.every("remind", REMIND_EVERY, lambda: self.play_sound("red_flag_reminder"))
        self.every("tick", TICK, self.tick)
        self.delay("over", LASTS, self.too_late)

    def flash(self, every):
        self.stop_show("grand")
        self.play_show(grand_flash(every), key="grand")

    def worth(self):
        """Down from WORTH to LEAST over LASTS seconds, in tens."""
        left = max(LASTS - (self.machine.now() - self.started_at), 0)
        worth = LEAST + (WORTH - LEAST) * left / LASTS
        return int(worth) // 10 * 10

    def tick(self):
        self.publish(worth=f"{self.worth():,}")

    def too_late(self):
        self.is_hurrying = False
        self.cancel_delay("tick")
        self.publish(worth="")
        self.flash(FLASHES[0][1])

    @on.switch("s_hole_grand")
    def pot_hole(self):
        if self.is_hurrying:
            worth = self.worth()
            self.score(worth, "red_flag_restart")
            self.play_sound("compliment")
            self.post("red_flag_restart", points=worth)
        self.post("under_red_cleared")        # Green Flag starts on it
