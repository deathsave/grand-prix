"""The multiplier: 1X, 2X or 5X on switches, laps and jackpots, for 30 seconds or until the pit.

Two quick laps make it 2X (`green_flag`), and so do 5 swerves during a multiball. Backfire Pops and
the super jackpots step it up. Grooveline's super jackpot holds its step until that multiball ends.
"""

from typing import Any

from vukery import Mode, on

from ..multiballs.running import multiball_running

LASTS = 30
SWERVES = 5
NEXT = {1: 2, 2: 5, 5: 5}


class Multiplier(Mode):
    priority = 100
    start_on = "mode_pit_started"

    player_vars = {
        "multiplier": 1,
        "is_grooveline_boosted": 0,       # Grooveline's super jackpot is holding it
    }

    def mode_start(self, **_: Any) -> None:
        self.swerves = 0

    @on.event("player_multiplier")
    def changed(self, value: int = 1, prev_value: int = 1, **_: Any) -> None:
        if value > 1:
            self.run_timer()
        else:
            self.cancel_delay("over")
            if prev_value == 2 and not self.player.is_grooveline_boosted:
                self.play_sound("multiplier_lost")

    def run_timer(self) -> None:
        if not self.player.is_grooveline_boosted:
            self.delay("over", LASTS, self.reset)

    @on.event("multiplier_step")
    @on.event("backfire_complete")
    @on.event("luxury_super_jackpot")
    @on.event("grand_prix_super_jackpot")
    @on.event("red_line_checkered_flag")
    def step_up(self, **_: Any) -> None:
        if self.player.multiplier == 1:
            self.play_sound("multiplier_2x", delay=1)
        self.player.multiplier = NEXT[self.player.multiplier]

    @on.event("racing_gods_slipstream")
    def slipstream(self, **_: Any) -> None:
        if self.player.multiplier == 1:
            self.player.multiplier = 2
        else:
            self.run_timer()

    @on.switch("s_swerve1")
    @on.switch("s_swerve2")
    def swerve(self) -> None:
        if not multiball_running(self.machine):
            return
        self.swerves += 1
        if self.swerves == SWERVES and self.player.multiplier == 1:
            self.player.multiplier = 2

    @on.event("multiball_stopped")
    def forget_swerves(self, **_: Any) -> None:
        self.swerves = 0

    @on.event("mode_green_flag_stopped")
    def reset(self, **_: Any) -> None:
        if not self.player.is_grooveline_boosted:
            self.player.multiplier = 1

    # --- Grooveline's super jackpot holds it

    @on.event("grooveline_super_jackpot")
    def hold(self, **_: Any) -> None:
        self.player.is_grooveline_boosted = 1
        self.cancel_delay("over")
        self.player.multiplier = NEXT[self.player.multiplier]

    @on.event("mode_grooveline_stopped")
    def let_go(self, **_: Any) -> None:
        if self.player.is_grooveline_boosted:
            self.player.multiplier = 1
            self.player.is_grooveline_boosted = 0
