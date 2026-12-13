"""Backfire Pops: ten pops in 30 seconds skip the pit stop.

They pay 1,000, 2,000, up to 10,000, times the multiplier. The tenth fills everything, steps up the
multiplier and puts the car back under green.
"""

from typing import Any

from vukery import Mode, Score, on

from ..green_flag.chains import step
from ..pit.theme import ORANGE
from .scenes import backfire

INTRO = 5                     # the hole holds the ball
LASTS = INTRO + 30
POPS = 10


class Backfire(Mode):
    priority = 3000
    start_on = "backfire_qualified"
    stop_on = ("mode_green_flag_started", "backfire_over")
    scenes = (backfire,)

    scoring = {
        "sw_tag_pops": Score(
            lambda mode: 1000 * mode.player.backfire_counter_count * mode.player.multiplier,
            block=True,
        ),
    }

    def mode_start(self, **_: Any) -> None:
        self.player.backfire_counter_count = 1           # what the next pop pays, in thousands

        self.show_scene(backfire)
        self.play_show(
            "flash_color",
            speed=5,
            show_tokens={"lights": "tag_lights_mode", "color": ORANGE},
        )
        self.play_sound("backfire_starting")
        self.delay("music", 1, lambda: self.play_sound("everybody", loops=-1))

        self.delay("kick_out", INTRO, self.kick_out)
        self.delay("over", LASTS, lambda: self.post("backfire_over"))

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("everybody")
        self.kick_out()

    def kick_out(self) -> None:
        self.machine.ball_holds["backfire_hole"].release_all()

    # the scoring table counts after this, so the count moves last
    @on.event("sw_tag_pops", priority=-1)
    def pop(self, **_: Any) -> None:
        pops = self.player.backfire_counter_count
        self.play_sound("backfire")
        self.machine.coils["c_shaker_motor"].pulse(self.kick_ms(pops))

        if pops >= POPS:
            self.complete()
        else:
            self.player.backfire_counter_count = pops + 1

    @staticmethod
    def kick_ms(pops: int) -> int:
        """The shaker kicks harder as they climb."""
        match pops:
            case 1 | 2 | 3:
                return 80
            case 4 | 5 | 6 | 7:
                return 160
            case _:
                return 255

    def complete(self) -> None:
        for resource in ("fuel", "lube", "tires"):
            setattr(self.player, f"level_{resource}", 2)
        step(self.player, "luxury")
        self.play_sound("compliment")
        self.post("backfire_complete")                   # Green Flag starts on it
