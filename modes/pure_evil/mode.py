"""Pure Evil: it shows up on a lap picked at random, and eats 1% of your score a second.

The drop target comes up (the self-dropping `disqualifier`, config/playfield.yaml, raises it as
Pure Evil enters and drops it as it leaves, trying again until it moves). Knock it down to stop
the bleeding, at the cost of a level of fuel, lube or tires (wear and tear's), or last 40
seconds. If the target won't come up, there's nothing to hit, so it's over in a quarter of that.
Each ball has its own evil lap. It stays out of Red Line, which has a mood of its own.
"""

from vukery import BLOCK, Mode, on
from vukery.shows import flash

from ..shared.arrivals import arrive
from ..shared.score_displays import SCORE_DISPLAYS
from ..shared.theme import RED
from .scenes import ARRIVES_WITH, pure_evil

LASTS = 40
LASTS_WITHOUT_TARGET = LASTS * 0.25
FIRST_TAUNT = 5
TAUNT_EVERY = 10
TARGET = "s_disqualifier"     # active while the target's down

EVIL = ("    666", "666 666", "666    ")          # on the score displays that aren't the player's
EVIL_EVERY = (0.37, 0.43, 0.5)                    # each at its own pace, so they're never in step
CUE_LAP = 12                                      # seconds: an ordinary lap, in its cue


class PureEvil(Mode):
    priority = 5000
    start_on = "pure_evil_enters"
    stop_on = ("pure_evil_exits", "ball_will_end")     # no laughing through the bonus
    scenes = (pure_evil,)

    def cue(self, cue):         # the lap Pure Evil is waiting for is the next one
        cue.mode("green_flag")
        cue.player(evil_number=0)
        cue.switch("s_spinner")
        cue.wait(CUE_LAP / 2)
        cue.switch("s_grooveline")
        cue.wait(CUE_LAP / 2)
        cue.switch("s_spinner")

    def mode_start(self):
        self.started_at = self.machine.now()
        self.target = self.machine.drop_targets["disqualifier"]

        self.enter()
        self.every("bleed", 1, self.bleed)
        self.delay("taunt", FIRST_TAUNT, self.taunt)
        # a quarter of the time, until the target's up
        lasts = LASTS_WITHOUT_TARGET if self.target.is_complete else LASTS
        self.delay("over", lasts, self.leave)

    def enter(self):
        """The apron, the lights, the siren, and the other players' score displays."""
        arrive(self, pure_evil, ARRIVES_WITH)
        self.play_show(flash("tag_rgb", RED, every=0.125))
        self.play_sound("pure_evil_enters")
        self.play_sound("civil_siren", loops=-1)

        others = [number for number in SCORE_DISPLAYS if number != self.player.number]
        for step, number in enumerate(others):
            self.possess(number, step, EVIL_EVERY[step])

    # --- the drop target

    @on.event("drop_target_disqualifier_up")
    def target_up(self):
        self.delay("over", LASTS - self.machine.now() + self.started_at, self.leave)

    @on.switch(TARGET)
    def target_hit(self):
        if self.target.is_complete:
            return BLOCK              # down, as far as it's read: it bounced, or never came up
        self.post("pure_evil_beaten")               # the car pays for it
        self.leave()
        return None

    def leave(self):
        self.post("pure_evil_exits")                # the target goes back down

    # --- what it does to you

    def bleed(self):
        self.player.score -= self.player.score // 100

    def possess(self, number, step, every):
        """666 wanders across another player's score."""
        text = EVIL[step % len(EVIL)]
        self.segment_display(SCORE_DISPLAYS[number], text)
        self.delay(f"evil{number}", every, lambda: self.possess(number, step + 1, every))

    def taunt(self):
        self.play_sound("pure_evil_taunt")
        self.delay("taunt", TAUNT_EVERY, self.taunt)
