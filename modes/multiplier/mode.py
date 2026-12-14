"""The multiplier: 1X, 2X or 5X on switches, laps and jackpots, for 30 seconds or until the pit.

Two quick laps make it 2X (`green_flag`), and so do 5 swerves during a multiball. Backfire Pops and
the super jackpots step it up. Grooveline's super jackpot holds its step until that multiball ends.
"""

from vukery import Mode, on

from ..shared.multiballs import MULTIBALLS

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

    def mode_start(self):
        self.swerves = 0

    @on.event("player_multiplier")
    def changed(self, value=1, prev_value=1):
        if value > 1:
            self.run_timer()
        else:
            self.cancel_delay("over")
            if prev_value == 2 and not self.player.is_grooveline_boosted:
                self.play_sound("multiplier_lost")

    def run_timer(self):
        if not self.player.is_grooveline_boosted:
            self.delay("over", LASTS, self.reset)

    @on.event(
        "multiplier_step",
        "backfire_complete",
        "luxury_super_jackpot",
        "grand_prix_super_jackpot",
        "red_line_checkered_flag",
    )
    def step_up(self):
        if self.player.multiplier == 1:
            self.play_sound("multiplier_2x", delay=1)
        self.player.multiplier = NEXT[self.player.multiplier]

    @on.event("racing_gods_slipstream")
    def slipstream(self):
        if self.player.multiplier == 1:
            self.player.multiplier = 2
        else:
            self.run_timer()

    @on.switch("s_swerve1", "s_swerve2")
    def swerve(self):
        if not self.is_running(*MULTIBALLS):
            return
        self.swerves += 1
        if self.swerves == SWERVES and self.player.multiplier == 1:
            self.player.multiplier = 2

    @on.event("multiball_stopped")
    def forget_swerves(self):
        self.swerves = 0

    @on.event("mode_green_flag_stopped")
    def reset(self):
        if not self.player.is_grooveline_boosted:
            self.player.multiplier = 1

    # --- Grooveline's super jackpot holds it

    @on.event("grooveline_super_jackpot")
    def hold(self):
        self.player.is_grooveline_boosted = 1
        self.cancel_delay("over")
        self.player.multiplier = NEXT[self.player.multiplier]

    @on.event("mode_grooveline_stopped")
    def let_go(self):
        if self.player.is_grooveline_boosted:
            self.player.multiplier = 1
            self.player.is_grooveline_boosted = 0
