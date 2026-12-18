"""Tire Change: a hit of the tires target in the pit asks the driver, for 5 seconds, whether to
change tires ("Hold both flippers to switch to softs!"). Holding both flippers for a second does:
the air guns, then "Softs installed!".

Hards are the race as it always was. Softs are faster and harder on the car: laps are worth twice
as much (`green_flag`), and the Racing Gods decide every 2nd time around, not every 3rd
(`racing_gods`). The choice stays from ball to ball, until it's changed in the pit again.
"""

from vukery import Mode, on

from ..shared.theme import HARDS, SOFTS
from .scenes import tire_question, tires_on

ASKS_FOR = 5                  # seconds
HOLD_FOR = 1                  # seconds, both flippers
SHOWN_FOR = 2                 # seconds the new tires are on the apron
INSTALLED_AFTER = 1.6         # seconds: once pit_tires' air guns are done
OTHER = {"Hards": "Softs", "Softs": "Hards"}
COLORS = {"Hards": HARDS, "Softs": SOFTS}


class TireChange(Mode):
    priority = 5000           # over the pit's and the race's scenes, under the Pit Crew's tips
    start_on = "tire_change_offered"
    stop_on = "ball_will_end"
    scenes = (tire_question, tires_on)

    player_vars = {
        "tires": "Hards",     # every driver starts on hards
        "tires_color": HARDS,
    }

    def cue(self, cue):
        cue.start_game()
        cue.plunge()
        cue.switch("s_pit_tires")

    def mode_start(self):
        other = OTHER[self.player.tires]

        self.publish(other=other, other_color=COLORS[other])
        self.show_scene(tire_question)
        self.play_sound(f"switch_to_{other.lower()}")
        self.delay("ask", ASKS_FOR, self.stop)

    @on.event("flipper_cancel")       # both flippers down
    def both_down(self):
        self.delay("hold", HOLD_FOR, self.change)

    @on.event("sw_left_flipper_inactive", "sw_right_flipper_inactive")
    def let_go(self):
        self.cancel_delay("hold")

    def change(self):
        asked = f"switch_to_{OTHER[self.player.tires].lower()}"
        self.player.tires = OTHER[self.player.tires]
        self.player.tires_color = COLORS[self.player.tires]

        self.cancel_delay("ask")
        self.stop_sound(asked)                   # a quick driver doesn't wait for the question
        self.remove_scene(tire_question)
        self.show_scene(tires_on)
        self.play_sound("pit_tires")
        self.delay("installed", INSTALLED_AFTER, self.installed)
        self.post("tires_changed", tires=self.player.tires)
        self.delay("shown", SHOWN_FOR, self.stop)

    def installed(self):
        self.play_sound(f"{self.player.tires.lower()}_installed")
