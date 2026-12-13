"""The outlane save: the heart on the driver's chest, lit by completing GRAND.

While it's lit, a ball down either outlane kicks out another one right away, and its drain doesn't
count. It stays lit, across balls, until it's used. A center drain doesn't use it, and neither does
an outlane while something else would give the ball back.
"""

from typing import Any

from vukery import Mode, on

from ..multiballs.running import ball_will_return, is_running

FIRST = 2000                  # before the ball saves and the game count a drain


class OutlaneSave(Mode):
    priority = 2500
    start_on = "mode_pit_started"

    player_vars = {"is_outlane_save_lit": 0}

    def mode_start(self, **_: Any) -> None:
        self.saved = False    # an outlaned ball is on its way down, already replaced

    @on.switch("s_outlane1")
    def left_outlane(self) -> None:
        if self.machine.variables.get("is_left_lanes_working"):
            self.outlane()

    @on.switch("s_outlane2")
    def outlane(self) -> None:
        returns = ball_will_return(self.machine)
        lit = self.player.is_outlane_save_lit == 1

        racing = is_running(self.machine, "green_flag")
        if racing and not is_running(self.machine, "red_line"):
            self.play_sound("whoosh" if returns or lit else "welp")
        if lit and not returns and not self.saved:
            self.redeem()

    def redeem(self) -> None:
        self.saved = True
        self.player.is_outlane_save_lit = 0
        self.machine.playfield.add_ball(balls=1, player_controlled=False)
        self.post("outlane_save_redeemed")
        self.play_sound("ball_saves", max_queue_time=1)

    @on.event("ball_drain", priority=FIRST)
    def swallow_drain(self, balls: int = 0, **_: Any) -> dict[str, int]:
        if not self.saved or balls <= 0:
            return {"balls": balls}
        self.saved = False
        return {"balls": balls - 1}
