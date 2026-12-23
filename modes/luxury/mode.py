"""Lap of Luxury Multiball: two balls, and six shots to collect, in any order.

Each blinking insert is a jackpot. The sixth is the super jackpot instead, and ends the multiball.
It's played once a game.
"""

from vukery import Multiball, Music, Score, on
from vukery.shows import flash, lit, unlit

from ..shared.chains import FULL
from ..shared.multiballs import MultiballMode
from ..shared.theme import PURPLE
from .scenes import luxury, luxury_jackpot, luxury_super_jackpot
from .shows import collected

JACKPOT = 75000
SUPER_JACKPOT = 300000
FINISHED_AFTER = 5            # the super jackpot, so its callouts can finish

SHOTS = {                     # and the insert that blinks for each
    "s_target_bonus": "l_prix1",
    "s_hole_prix": "l_prix4",
    "s_spinner": "l_bonus01",
    "s_grooveline": "l_grooveline01",
    "s_hole_grand": "l_grand1",
    "s_target_save": "l_grand5",
}


class Luxury(MultiballMode):
    priority = 3001
    start_on = "luxury_qualifier_hit"
    stop_on = ("multiball_luxury_ended", "luxury_finished")
    scenes = (luxury, luxury_jackpot, luxury_super_jackpot)
    color = PURPLE
    music = Music("million_dollars", after=1)

    multiball = Multiball(balls=2, shoot_again=10)

    # the shots only pay their jackpots
    scoring = dict.fromkeys(SHOTS, Score(0, will_block=True))

    # it rains coins, unless Backfire Pops makes its own sound (quiet: not the race's either)
    sounds = {"sw_tag_pops": lambda mode: None if mode.is_running("backfire") else "coins"}

    def cue(self, cue):
        cue.mode("green_flag")
        cue.player(luxury_chain=FULL["luxury"])
        cue.switch("s_target_multiball")

    def mode_start(self):
        self.collected = set()
        super().mode_start()
        self.play_sound("luxury_start")
        self.play_sound("luxury_starting")             # the voice track waits for the first to end
        self.play_show(unlit("tag_lights_state"))
        self.play_show(lit("l_luxury"), key="sign")
        for insert in SHOTS.values():
            self.play_show(flash(insert, every=1), key=insert, priority=20)

    @on.switch(*SHOTS)
    def collect(self, switch):
        if switch in self.collected:
            return
        self.collected.add(switch)
        insert = SHOTS[switch]
        self.play_show(collected(insert), key=insert, priority=20)
        self.play_sound("cash_register")

        if len(self.collected) < len(SHOTS):
            self.jackpot()
        else:
            self.complete()

    def jackpot(self):
        self.score(JACKPOT * self.player.multiplier, "luxury_jackpot")
        self.post("luxury_jackpot")
        self.call_jackpot()

    def complete(self):
        self.multiball.stop()                          # no more ball save
        self.score(SUPER_JACKPOT, "luxury_super_jackpot")
        self.player.is_luxury_super = 1
        self.post("luxury_super_jackpot")              # the multiplier steps up
        self.show_super_jackpot()
        self.delay("finished", FINISHED_AFTER, lambda: self.post("luxury_finished"))

    @on.event("super_jackpot_callout_stopped")
    def say_completed(self):
        if len(self.collected) == len(SHOTS):          # not another multiball's
            self.play_sound("luxury_completed")
