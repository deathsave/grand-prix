"""Lap of Luxury Multiball: two balls, and six shots to collect, in any order.

Each blinking insert is a jackpot. The sixth is the super jackpot instead, and ends the multiball.
It's played once a game.
"""

from typing import Any

from vukery import Multiball, Score, on
from vukery.shows import flash, lit, unlit

from ..multiballs.base import MultiballMode
from ..multiballs.running import is_running
from ..pit.theme import PURPLE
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
    music = "million_dollars"
    music_after = 1

    multiball = Multiball(ball_count=2, shoot_again=10)

    # the shots only pay their jackpots
    scoring = dict.fromkeys(SHOTS, Score(0, block=True))

    def mode_start(self, **_: Any) -> None:
        self.collected: set[str] = set()
        super().mode_start()
        self.play_sound("luxury_start")
        self.play_sound("luxury_starting")             # the voice track waits for the first to end
        self.play_show(unlit("tag_lights_state"))
        self.play_show(lit("l_luxury"), key="sign")
        for insert in SHOTS.values():
            self.play_show(flash(insert, every=1), key=insert, priority=20)

    @on.switch("s_target_bonus")
    def bonus_target(self) -> None:
        self.collect("s_target_bonus")

    @on.switch("s_hole_prix")
    def oil_slick(self) -> None:
        self.collect("s_hole_prix")

    @on.switch("s_spinner")
    def spinner(self) -> None:
        self.collect("s_spinner")

    @on.switch("s_grooveline")
    def grooveline_lane(self) -> None:
        self.collect("s_grooveline")

    @on.switch("s_hole_grand")
    def pot_hole(self) -> None:
        self.collect("s_hole_grand")

    @on.switch("s_target_save")
    def save_target(self) -> None:
        self.collect("s_target_save")

    def collect(self, shot: str) -> None:
        if shot in self.collected:
            return
        self.collected.add(shot)
        insert = SHOTS[shot]
        self.play_show(collected(insert), key=insert, priority=20)
        self.play_sound("cash_register")

        if len(self.collected) < len(SHOTS):
            self.score(JACKPOT * self.player.multiplier, "luxury_jackpot")
            self.post("luxury_jackpot")
            self.call_jackpot()
        else:
            self.complete()

    def complete(self) -> None:
        self.multiball.stop()                          # no more ball save
        self.score(SUPER_JACKPOT, "luxury_super_jackpot")
        self.player.is_luxury_super = 1
        self.post("luxury_super_jackpot")              # the multiplier steps up
        self.show_super_jackpot()
        self.delay("finished", FINISHED_AFTER, lambda: self.post("luxury_finished"))

    @on.event("super_jackpot_callout_stopped")
    def say_completed(self, **_: Any) -> None:
        if len(self.collected) == len(SHOTS):          # not another multiball's
            self.play_sound("luxury_completed")

    @on.event("sw_tag_pops")
    def coins(self, **_: Any) -> None:
        if not is_running(self.machine, "backfire"):   # which has its own sound
            self.play_sound("coins")
