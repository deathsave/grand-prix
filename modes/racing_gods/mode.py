"""The Racing Gods: every third time around, they decide your fate.

Usually something wears out. One time in five they're kind. Now and then there's a wreck, and very
rarely it's plain bad luck, which kills the flippers.
"""

from vukery import BallSave, Mode, Mystery, Prize, on
from vukery.shows import lit, sound

from ..shared.theme import RED
from . import scenes
from .scenes import safety_car_save

SAVE_SHOWN_FOR = 2            # seconds
EVERY = 3                     # times around
EVERY_ON_SOFTS = 2            # softs are harder on the car (`tire_change`)
SPONSOR_MONEY = 25000
BAD_LUCK = ("bad_luck_blow_out", "bad_luck_seized_up", "bad_luck_fuel_line")


def heart_is_out(mode):
    """The heart on the driver's chest (the outlane save) isn't lit yet."""
    return not mode.player.is_outlane_save_lit


class RacingGods(Mode):
    priority = 2100
    start_on = "mode_pit_started"

    fate = Mystery(           # weights in 100
        # kind: 20
        Prize(
            None,
            "green_flag_smooth_sailing",
            show=sound("smooth_sailing"),
            scene=scenes.smooth_sailing,
            weight=8,
        ),
        Prize(
            None,
            "racing_gods_safety_car",
            show=sound("racing_gods_safety_car"),
            scene=scenes.safety_car,
            weight=3,
        ),
        # with the heart lit already, the next one's given: sponsor money
        Prize(
            None,
            "racing_gods_heart",
            show=sound("racing_gods_heart"),
            scene=scenes.heart,
            weight=3,
            can_award=heart_is_out,
        ),
        Prize(
            SPONSOR_MONEY,
            "racing_gods_sponsor",
            show=sound("racing_gods_sponsor"),
            scene=scenes.sponsor,
            weight=3,
        ),
        Prize(
            None,
            "racing_gods_slipstream",
            show=sound("racing_gods_slipstream"),
            scene=scenes.slipstream,
            weight=3,
        ),
        # wear and tear: 74
        Prize(None, "green_flag_degrade_fuel", scene=scenes.fuel, weight=20),
        Prize(None, "green_flag_degrade_lube", scene=scenes.lube, weight=20),
        Prize(None, "green_flag_degrade_tires", scene=scenes.tires, weight=20),
        Prize(None, "green_flag_degrade_all", scene=scenes.wear, weight=14),
        # a multi-car wreck
        Prize(None, "green_flag_under_red", weight=5),
        # the ball is over
        Prize(None, "green_flag_bad_luck", scene=scenes.bad_luck, weight=1),
    )

    ball_save = BallSave(
        name="safety_car",
        active_time=15,
        hurry_up_time=5,
        grace_period=2,
        will_start_with_mode=False,
    )
    scenes = (safety_car_save,)      # the gifts' scenes are their prizes'

    @on.event("went_around")
    def decide(self, times=0):
        every = EVERY_ON_SOFTS if self.player.is_on_softs else EVERY
        if times % every == 0:
            self.fate.spin()

    # --- their kindnesses. Slipstream's multiplier is the multiplier mode's

    @on.event("racing_gods_safety_car")
    def safety_car(self):
        self.ball_save.enable()

    @on.event("ball_save_safety_car_saving_ball")
    def safety_car_saved(self):
        self.show_scene(safety_car_save, seconds=SAVE_SHOWN_FOR)

    @on.event("racing_gods_sponsor")
    def sponsor(self):
        self.play_sound("cash_register")

    @on.event("racing_gods_heart")              # Heart of a Champion
    def heart(self):
        self.player.is_outlane_save_lit = 1

    # --- their wrath

    @on.event("green_flag_under_red")
    def wreck(self):
        if not self.is_running("multiball"):
            self.post("red_flag")

    @on.event("green_flag_bad_luck")             # the flippers die on it too (coils.yaml)
    def bad_luck(self):
        self.play_sound(self.machine.random.choice(BAD_LUCK))
        self.play_show(lit("tag_rgb", RED), priority=10000)
