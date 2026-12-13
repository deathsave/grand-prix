"""The Racing Gods: every third time around, they decide your fate.

Usually something wears out. One time in five they're kind. Now and then there's a wreck, and very
rarely it's plain bad luck, which kills the flippers.
"""

from typing import Any

from vukery import BallSave, Mode, on
from vukery.shows import lit

from ..multiballs.running import multiball_running
from ..pit.theme import RED

EVERY = 3                     # times around
SPONSOR_MONEY = 25000

FATES = {                     # in 100
    # kind: 20
    "green_flag_smooth_sailing": 8,
    "racing_gods_safety_car": 3,
    "racing_gods_sponsor": 3,
    "racing_gods_slipstream": 3,
    "racing_gods_lucky_charm": 3,
    # wear and tear: 74
    "green_flag_degrade_fuel": 20,
    "green_flag_degrade_lube": 20,
    "green_flag_degrade_tires": 20,
    "green_flag_degrade_all": 14,
    # a multi-car wreck
    "green_flag_under_red": 5,
    # the ball is over
    "green_flag_bad_luck": 1,
}
DRAW = [fate for fate, odds in FATES.items() for _ in range(odds)]      # one ticket per 1%
BAD_LUCK = ("bad_luck_blow_out", "bad_luck_seized_up", "bad_luck_fuel_line")


class RacingGods(Mode):
    priority = 2100
    start_on = "mode_pit_started"

    scoring = {"racing_gods_sponsor": SPONSOR_MONEY}

    ball_save = BallSave(
        name="safety_car",
        active_time=15,
        hurry_up_time=5,
        grace_period=2,
        with_mode=False,
    )

    @on.event("went_around")
    def decide(self, times: int = 0, **_: Any) -> None:
        if times % EVERY == 0:
            self.post(self.machine.random.choice(DRAW))

    # --- their kindnesses. Slipstream's multiplier is the multiplier mode's

    @on.event("green_flag_smooth_sailing")
    def smooth_sailing(self, **_: Any) -> None:
        self.play_sound("smooth_sailing")

    @on.event("racing_gods_safety_car")
    def safety_car(self, **_: Any) -> None:
        self.ball_save.enable()
        self.play_sound("racing_gods_safety_car")

    @on.event("racing_gods_sponsor")
    def sponsor(self, **_: Any) -> None:
        self.play_sound("racing_gods_sponsor")
        self.play_sound("cash_register")

    @on.event("racing_gods_slipstream")
    def slipstream(self, **_: Any) -> None:
        self.play_sound("racing_gods_slipstream")

    @on.event("racing_gods_lucky_charm")
    def lucky_charm(self, **_: Any) -> None:
        self.player.is_outlane_save_lit = 1
        self.play_sound("racing_gods_lucky_charm")

    # --- their wrath

    @on.event("green_flag_under_red")
    def wreck(self, **_: Any) -> None:
        if not multiball_running(self.machine):
            self.post("red_flag")

    @on.event("green_flag_bad_luck")             # the flippers die on it too (coils.yaml)
    def bad_luck(self, **_: Any) -> None:
        self.play_sound(self.machine.random.choice(BAD_LUCK))
        self.play_show(lit("tag_rgb", RED), priority=10000)
