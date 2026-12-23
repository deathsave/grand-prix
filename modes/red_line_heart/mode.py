"""Red Line's heart: there's no music in Red Line, but breathing, a heartbeat (in the shaker too)
and the crowd. The breathing gets a little louder with every step closer to a shift
(`red_line_closer`), and settles down after it.
"""

from vukery import Mode, on

# The heartbeat's loop: six beats, each a lub and then a lighter dub
BEAT_EVERY = 1.4286
FIRST_LUB = 0.5714
DUB_AFTER = 0.22
LUB_MS = 60
DUB_MS = 35

BREATHING = 0.65              # how loud it is in a new gear
LOUDER_BY = 0.02              # with each step closer to the next one


class RedLineHeart(Mode):
    priority = 4000           # with Red Line
    start_on = "mode_red_line_started"
    stop_on = "mode_red_line_stopped"

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs
        cue.mode("red_line")

    def mode_start(self):
        self.steps = 0                                 # since the last shift
        self.play_sound("red_line_breathing", loops=-1, volume=BREATHING)
        for sound in ("red_line_heartbeat", "red_line_at_the_track"):
            self.play_sound(sound, loops=-1)

        self.started_at = self.machine.now()
        self.next_beat(0)

    # --- the breathing

    @on.event("red_line_closer")
    def closer(self):
        self.breathe(self.steps + 1)

    @on.event("red_line_shift", "red_line_checkered_flag")
    def calm(self):
        self.breathe(0)

    def breathe(self, steps):
        """As loud as it is this many steps after a shift. The tach losing one doesn't calm it."""
        self.steps = steps
        volume = min(BREATHING + LOUDER_BY * steps, 1.0)
        self.set_sound_volume("red_line_breathing", volume)

    # --- the heartbeat, in the shaker

    def next_beat(self, beat):
        """Timed from the start, so it stays with the sound."""
        lub_at = self.started_at + FIRST_LUB + beat * BEAT_EVERY
        wait = lub_at - self.machine.now()
        self.delay("lub", wait, lambda: self.lub(beat))

    def lub(self, beat):
        self.pulse("c_shaker_motor", LUB_MS)
        self.delay("dub", DUB_AFTER, self.dub)
        self.next_beat(beat + 1)

    def dub(self):
        self.pulse("c_shaker_motor", DUB_MS)
