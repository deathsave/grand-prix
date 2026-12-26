"""The multiplier: 1X, 2X or 5X on switches, laps and jackpots, for 30 seconds or until the pit.

Two good laps in a row make it 2X (`green_flag`), and so do 5 swerves during a multiball. Backfire
Pops and the super jackpots step it up. Grooveline's super jackpot holds its step until that
multiball ends.

Each time it goes up, the apron shows its picture (2X's or 5X's), its inserts climb to the one
now lit with a chime each, and it's called out. One that came with a super jackpot waits for the
super jackpot's chimes and callout.
"""

from vukery import Mode, on

from .scenes import multiplier_2x, multiplier_5x
from .shows import multiplier_climb

LASTS = 30
SWERVES = 5
NEXT = {1: 2, 2: 5, 5: 5}
LEVELS = (1, 2, 5)
INSERTS = ("l_multiplier1", "l_multiplier2", "l_multiplier3")     # 1X, 2X and 5X
SHOWN_FOR = 3                 # seconds, its picture on the apron
CALLOUTS = {2: "multiplier_2x", 5: "multiplier_5x"}
SCENES = {2: multiplier_2x, 5: multiplier_5x}


class Multiplier(Mode):
    priority = 100
    start_on = "mode_pit_started"
    scenes = (multiplier_2x, multiplier_5x)

    player_vars = {
        "multiplier": 1,
        "is_grooveline_boosted": 0,       # Grooveline's super jackpot is holding it
    }

    def mode_start(self):
        self.swerves = 0
        self.is_after_super_jackpot = False
        self.is_held_back = False

    @on.event("player_multiplier")
    def changed(self, value=1, prev_value=1):
        if value > prev_value and self.is_after_super_jackpot:
            self.is_held_back = True
        elif value > prev_value:
            self.celebrate(value)

        if value > 1:
            self.run_timer()
        else:
            self.cancel_delay("over")
            if prev_value == 2 and not self.player.is_grooveline_boosted:
                self.play_sound("multiplier_lost")

    def run_timer(self):
        if not self.player.is_grooveline_boosted:
            self.delay("over", LASTS, self.reset)

    @on.event("multiplier_step", "backfire_complete")
    def step_up(self):
        self.player.multiplier = NEXT[self.player.multiplier]

    @on.event("luxury_super_jackpot", "grand_prix_super_jackpot", "red_line_checkered_flag")
    def super_jackpot(self):
        self.is_after_super_jackpot = True
        self.step_up()

    @on.event("racing_gods_slipstream")
    def slipstream(self):
        if self.player.multiplier == 1:
            self.player.multiplier = 2
        else:
            self.run_timer()

    @on.switch("s_swerve1", "s_swerve2")
    def swerve(self):
        if not self.is_running("multiball"):
            return
        self.swerves += 1
        if self.swerves == SWERVES and self.player.multiplier == 1:
            self.player.multiplier = 2

    @on.event("mode_multiball_stopped")
    def forget_swerves(self):
        self.swerves = 0

    @on.event("mode_green_flag_stopped")
    def reset(self):
        if not self.player.is_grooveline_boosted:
            self.player.multiplier = 1

    # --- Grooveline's super jackpot holds it

    @on.event("grooveline_super_jackpot")
    def hold(self):
        self.is_after_super_jackpot = True
        self.player.is_grooveline_boosted = 1
        self.cancel_delay("over")
        self.player.multiplier = NEXT[self.player.multiplier]

    @on.event("mode_grooveline_stopped")
    def let_go(self):
        if self.player.is_grooveline_boosted:
            self.player.multiplier = 1
            self.player.is_grooveline_boosted = 0

    # --- going up

    @on.event("super_jackpot_callout_stopped")
    def after_super_jackpot(self):
        """Its turn, once a super jackpot that raised it has had its own."""
        if self.is_held_back and self.player.multiplier > 1:
            self.celebrate(self.player.multiplier)

        self.is_after_super_jackpot = False
        self.is_held_back = False

    def celebrate(self, times):
        self.show_scene(SCENES[times], is_overlay=True, seconds=SHOWN_FOR)

        inserts = INSERTS[: LEVELS.index(times) + 1]
        self.play_show(multiplier_climb(inserts), loops=0, priority=1)   # over the steady one
        self.play_sound(CALLOUTS[times])
