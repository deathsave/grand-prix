"""Awareness: the extra ball.

With PRIX lit, hit its target 4 more times without falling into the Oil Slick beside it. Each hit
puts a PRIX light out, and the hole lights them all again. That lights the extra ball, at the right
inlane. One a game.
"""

from vukery import Mode, on
from vukery.shows import flash, lit

from ..shared.chains import empty, is_full, step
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

    def mode_start(self):
        self.show_lit()

    # before Green Flag lights the last letter of PRIX: that hit isn't awareness yet
    @on.switch("s_target_bonus")
    def target(self):
        racing = self.is_running("green_flag")
        if not racing or not is_full(self.player, "prix"):
            return
        if not step(self.player, "awareness"):
            return

        empty(self.player, "awareness")
        if not (self.player.is_extra_ball_collected or self.player.is_extra_ball_lit):
            self.light_extra_ball()

    def light_extra_ball(self):
        self.player.is_extra_ball_lit = 1
        self.post("extra_ball_awareness_lit")
        self.play_sound("extra_ball_lit", delay=2)
        self.show_lit()
        self.show_scene(extra_ball, seconds=LIT_FOR)

    @on.switch("s_hole_prix")
    @on.event("mode_grand_prix_started")
    def fell_in(self):
        empty(self.player, "awareness")

    @on.switch("s_inlane2")
    def collect(self):
        if not self.player.is_extra_ball_lit:
            return
        self.player.is_extra_ball_lit = 0
        self.player.is_extra_ball_collected = 1
        self.player.extra_balls += 1
        self.post("extra_ball_awarded")
        self.play_sound("extra_ball")
        self.show_lit()

        self.remove_scene(extra_ball)             # if it's still up
        self.show_scene(extra_ball_collected, seconds=COLLECTED_FOR)

    def show_lit(self):
        if self.player.is_extra_ball_lit:
            self.play_show(lit("l_outlane_top2"))
            self.play_show(flash("tag_lights_prix"))
        else:
            self.stop_show(lit)
            self.stop_show(flash)
