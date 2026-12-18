"""Pure Evil: it shows up on a lap picked at random, and eats 1% of your score a second.

The drop target comes up. Knock it down to stop the bleeding, or last 40 seconds, and it goes back
down by itself. If the target won't come up, there's nothing to hit, so it's over in a quarter of
that. Each ball has its own evil lap. It stays out of Red Line, which has a mood of its own.
"""

from vukery import BLOCK, Mode, on
from vukery.shows import flash

from ..shared.score_displays import SCORE_DISPLAYS
from ..shared.theme import RED
from .scenes import pure_evil

LASTS = 40
LASTS_WITHOUT_TARGET = LASTS * 0.25
FIRST_TAUNT = 5
TAUNT_EVERY = 10
TARGET = "s_disqualifier"     # closed while the target's down
TRIES = 3                     # to raise it
TRY_FOR = 1                   # seconds before looking: the switch bounces as it comes up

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
        self.raising = True
        self.raise_target(1)

        self.show_scene(pure_evil)
        self.play_show(flash("tag_rgb", RED, every=0.125))
        self.play_sound("pure_evil_enters")
        self.play_sound("civil_siren", loops=-1)

        others = [number for number in SCORE_DISPLAYS if number != self.player.number]
        for step, number in enumerate(others):
            self.possess(number, step, EVIL_EVERY[step])

        self.every("bleed", 1, self.bleed)
        self.delay("taunt", FIRST_TAUNT, self.taunt)
        self.delay("over", LASTS, self.leave)

    def mode_stop(self):
        self.stop_sound("civil_siren")

    # --- the drop target

    def raise_target(self, attempt):
        self.machine.coils["c_disqualifier_up"].pulse()
        self.delay("target", TRY_FOR, lambda: self.check_target(attempt))

    def check_target(self, attempt):
        is_down = self.machine.switches[TARGET].state
        if is_down and attempt < TRIES:
            self.raise_target(attempt + 1)
            return

        self.raising = False
        if is_down:
            self.warning_log("The drop target didn't come up in %s tries", TRIES)
            so_far = self.machine.now() - self.started_at
            self.delay("over", LASTS_WITHOUT_TARGET - so_far, self.leave)

    @on.switch(TARGET)
    def target_hit(self):
        if self.raising:
            return BLOCK              # it fell back down, or bounced: nobody hit it
        self.leave()
        return None

    def leave(self):
        if not self.machine.switches.is_active(TARGET):
            self.machine.coils["c_disqualifier_down"].pulse()      # outlasted: it goes back down
        self.post("pure_evil_exits")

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
