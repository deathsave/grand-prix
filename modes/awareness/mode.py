"""Awareness: the extra ball.

With PRIX lit, hit its target 4 more times without falling into the Oil Slick beside it. Each hit
puts a PRIX light out, and the hole lights them all again. That lights the extra ball, at the right
inlane. One a game.
"""

from vukery import ExtraBall, Mode, on

from ..shared.arrivals import arrive, leave
from ..shared.chains import empty, is_full, step
from .scenes import ARRIVES_WITH, extra_ball, extra_ball_collected
from .shows import extra_ball_lit

LIT_FOR = 10                  # seconds on the display
COLLECTED_FOR = 3


class Awareness(Mode):
    priority = 5000           # the extra ball's scene goes over a multiball's
    start_on = "mode_pit_started"
    scenes = (extra_ball, extra_ball_collected)

    # one a game, its show playing while it's lit, ball to ball
    extra = ExtraBall("s_inlane2", show=extra_ball_lit, name="awareness")

    # before Green Flag lights the last letter of PRIX: that hit isn't awareness yet
    @on.switch("s_target_bonus")
    def target(self):
        racing = self.is_running("green_flag")
        if not racing or not is_full(self.player, "prix"):
            return
        if not step(self.player, "awareness"):
            return

        empty(self.player, "awareness")
        self.extra.light()

    @on.event("extra_ball_awareness_lit")
    def lit(self):
        self.play_sound("extra_ball_lit", delay=2)
        arrive(self, extra_ball, ARRIVES_WITH, seconds=LIT_FOR)

    @on.switch("s_hole_prix")
    @on.event("mode_grand_prix_started")
    def fell_in(self):
        empty(self.player, "awareness")

    @on.event("extra_ball_awareness_awarded")
    def collected(self):
        self.play_sound("extra_ball")
        leave(self, extra_ball)                   # if it's still up, or on its way
        self.show_scene(extra_ball_collected, seconds=COLLECTED_FOR)
