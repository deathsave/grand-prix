"""Pure Evil: it shows up on a lap picked at random, and eats 1% of your score a second.

The drop target comes up. Knock it down to stop the bleeding, or last 40 seconds. Each ball has its
own evil lap. It stays out of Red Line, which has a mood of its own.
"""

from typing import Any

from vukery import Mode, on

from ..pit.theme import RED
from .scenes import pure_evil

LASTS = 40
FIRST_TAUNT = 5
TAUNT_EVERY = 10
TARGET_IGNORED_FOR = 1        # its own coil closes the switch as it comes up


class PureEvil(Mode):
    priority = 5000
    start_on = "pure_evil_enters"
    stop_on = ("pure_evil_exits", "ball_will_end")     # no laughing through the bonus
    scenes = (pure_evil,)

    def mode_start(self, **_: Any) -> None:
        self.machine.coils["c_disqualifier_up"].pulse()
        self.target_is_up = False

        self.show_scene(pure_evil)
        self.play_show("flash_color", speed=8, show_tokens={"lights": "tag_rgb", "color": RED})
        self.play_sound("pure_evil_enters")
        self.play_sound("civil_siren", loops=-1)

        self.delay("target", TARGET_IGNORED_FOR, self.target_up)
        self.delay("bleed", 1, self.bleed)
        self.delay("taunt", FIRST_TAUNT, self.taunt)
        self.delay("over", LASTS, lambda: self.post("pure_evil_exits"))

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("civil_siren")

    def target_up(self) -> None:
        self.target_is_up = True

    def bleed(self) -> None:
        self.player.score -= self.player.score // 100
        self.delay("bleed", 1, self.bleed)

    def taunt(self) -> None:
        self.play_sound("pure_evil_taunt")
        self.delay("taunt", TAUNT_EVERY, self.taunt)

    @on.switch("s_disqualifier")
    def target_hit(self) -> None:
        if self.target_is_up:
            self.post("pure_evil_exits")
