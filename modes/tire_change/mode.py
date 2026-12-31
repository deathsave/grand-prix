"""Tire Change: a hit of the tires target in the pit asks the driver, for 5 seconds, whether to
change tires ("Hold both flippers to switch to softs!"). Holding both flippers for a second does:
the air guns, then "Softs installed!".

Hards are the race as it always was. Softs are faster and harder on the car: laps are worth twice
as much (`green_flag`), and the Racing Gods decide every 2nd time around, not every 3rd
(`racing_gods`). The choice stays from ball to ball, until it's changed in the pit again.
"""

from vukery import Mode, on

from ..shared.arrivals import arrive, leave
from ..shared.tires import COLORS, NAMES, compound
from .scenes import ARRIVES_WITH, tire_question, tires_on

ASKS_FOR = 5                  # seconds
HOLD_FOR = 1                  # seconds, both flippers
SHOWN_FOR = 2                 # seconds the new tires are on the apron
INSTALLED_AFTER = 1.6         # seconds: once pit_tires' air guns are done


class TireChange(Mode):
    priority = 5000           # over the pit's and the race's scenes, under the Pit Crew's tips
    start_on = "tire_change_offered"
    stop_on = "ball_will_end"
    scenes = (tire_question, tires_on)

    player_vars = {
        "is_on_softs": 0,     # every driver starts on hards
    }

    def cue(self, cue):         # the tires target, in the pit
        cue.mode("pit_stop")
        cue.switch("s_pit_tires")

    def mode_start(self):
        other = 1 - self.player.is_on_softs

        self.publish(other=NAMES[other], other_color=COLORS[other])
        arrive(self, tire_question, ARRIVES_WITH, is_dimmed=True)
        self.play_sound(f"switch_to_{NAMES[other].lower()}")
        self.stop(after=ASKS_FOR)

    @on.event("flipper_cancel")       # both flippers down
    def both_down(self):
        self.delay("hold", HOLD_FOR, self.change)

    @on.event("sw_left_flipper_inactive", "sw_right_flipper_inactive")
    def let_go(self):
        self.cancel_delay("hold")

    def change(self):
        self.player.is_on_softs = 1 - self.player.is_on_softs
        tires = NAMES[self.player.is_on_softs]

        # a quick driver doesn't wait for the question
        self.stop_sound(f"switch_to_{tires.lower()}")
        self.publish(**compound(self.player.is_on_softs))
        leave(self, tire_question)
        self.show_scene(tires_on)
        self.play_sound("pit_tires")
        self.delay("installed", INSTALLED_AFTER, self.installed)
        self.post("tires_changed", tires=tires)
        self.stop(after=SHOWN_FOR)                # instead of when the question's over

    def installed(self):
        self.play_sound(f"{NAMES[self.player.is_on_softs].lower()}_installed")
