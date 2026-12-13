"""Awareness: the extra ball.

With PRIX lit, hit its target 4 more times without falling into the Oil Slick beside it. Each hit
puts a PRIX light out, and the hole lights them all again. That lights the extra ball, at the right
inlane. One a game.
"""

from typing import Any

from vukery import Mode, on
from vukery.shows import flash, lit

from ..green_flag.chains import empty, is_full, step
from ..multiballs.running import is_running
from .scenes import extra_ball, extra_ball_collected

LIT_FOR = 10                  # seconds on the display
COLLECTED_FOR = 3


class Awareness(Mode):
    priority = 5000           # the extra ball's scene goes over a multiball's
    start_on = "mode_pit_started"
    scenes = (extra_ball, extra_ball_collected)

    player_vars = {
        "is_extra_ball_lit": 0,
        "is_extra_ball_collected": 0,     # one a game
    }

    def mode_start(self, **_: Any) -> None:
        self.show_lit()

    # before Green Flag lights the last letter of PRIX: that hit isn't awareness yet
    @on.switch("s_target_bonus")
    def target(self) -> None:
        racing = is_running(self.machine, "green_flag")
        if not racing or not is_full(self.player, "prix"):
            return
        if not step(self.player, "awareness"):
            return

        empty(self.player, "awareness")
        if self.player.is_extra_ball_collected or self.player.is_extra_ball_lit:
            return
        self.player.is_extra_ball_lit = 1
        self.post("extra_ball_awareness_lit")
        self.play_sound("extra_ball_lit", delay=2)
        self.show_lit()
        self.show_scene(extra_ball)
        self.delay("scene", LIT_FOR, lambda: self.remove_scene(extra_ball))

    @on.switch("s_hole_prix")
    @on.event("mode_grand_prix_started")
    def fell_in(self, **_: Any) -> None:
        empty(self.player, "awareness")

    @on.switch("s_inlane2")
    def collect(self) -> None:
        if not self.player.is_extra_ball_lit:
            return
        self.player.is_extra_ball_lit = 0
        self.player.is_extra_ball_collected = 1
        self.player.extra_balls += 1
        self.post("extra_ball_awarded")
        self.play_sound("extra_ball")
        self.show_lit()
        self.show_collected()

    def show_collected(self) -> None:
        """It replaces the lit one, if that's still up."""
        self.cancel_delay("scene")
        self.remove_scene(extra_ball)
        self.show_scene(extra_ball_collected)
        self.delay("scene", COLLECTED_FOR, lambda: self.remove_scene(extra_ball_collected))

    def show_lit(self) -> None:
        if self.player.is_extra_ball_lit:
            self.play_show(lit("l_outlane_top2"))
            self.play_show(flash("tag_lights_prix"))
        else:
            self.stop_show(lit)
            self.stop_show(flash)
