"""Pure Evil: it shows up on a lap picked at random, and eats 1% of your score a second.

The drop target comes up. Knock it down to stop the bleeding, or last 40 seconds. If the target
won't come up, there's nothing to hit, so it's over in a quarter of that. Each ball has its own evil
lap. It stays out of Red Line, which has a mood of its own.
"""

from typing import Any

from vukery import BLOCK, Mode, on
from vukery.shows import flash

from ..pit.theme import RED
from .scenes import pure_evil

LASTS = 40
LASTS_WITHOUT_TARGET = LASTS * 0.25
FIRST_TAUNT = 5
TAUNT_EVERY = 10
TARGET = "s_disqualifier"     # closed while the target's down
TRIES = 3                     # to raise it
TRY_FOR = 1                   # seconds before looking: the switch bounces as it comes up


class PureEvil(Mode):
    priority = 5000
    start_on = "pure_evil_enters"
    stop_on = ("pure_evil_exits", "ball_will_end")     # no laughing through the bonus
    scenes = (pure_evil,)

    def mode_start(self, **_: Any) -> None:
        self.started_at = self.machine.clock.now()
        self.raising = True
        self.raise_target(1)

        self.show_scene(pure_evil)
        self.play_show(flash("tag_rgb", RED, every=0.125))
        self.play_sound("pure_evil_enters")
        self.play_sound("civil_siren", loops=-1)

        self.delay("bleed", 1, self.bleed)
        self.delay("taunt", FIRST_TAUNT, self.taunt)
        self.delay("over", LASTS, self.leave)

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("civil_siren")

    # --- the drop target

    def raise_target(self, attempt: int) -> None:
        self.machine.coils["c_disqualifier_up"].pulse()
        self.delay("target", TRY_FOR, lambda: self.check_target(attempt))

    def check_target(self, attempt: int) -> None:
        is_down = self.machine.switches[TARGET].state
        if is_down and attempt < TRIES:
            self.raise_target(attempt + 1)
            return

        self.raising = False
        if is_down:
            self.warning_log("The drop target didn't come up in %s tries", TRIES)
            so_far = self.machine.clock.now() - self.started_at
            self.delay("over", LASTS_WITHOUT_TARGET - so_far, self.leave)

    @on.switch(TARGET)
    def target_hit(self) -> Any:
        if self.raising:
            return BLOCK              # it fell back down, or bounced: nobody hit it
        self.leave()
        return None

    def leave(self) -> None:
        self.post("pure_evil_exits")

    # --- what it does to you

    def bleed(self) -> None:
        self.player.score -= self.player.score // 100
        self.delay("bleed", 1, self.bleed)

    def taunt(self) -> None:
        self.play_sound("pure_evil_taunt")
        self.delay("taunt", TAUNT_EVERY, self.taunt)
