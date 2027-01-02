"""Red Line: the wizard mode, once Grooveline, Luxury and Grand Prix have all been played. Three
balls, and a minute of ball save.

- **Rev it up:** every switch lights one more of the backbox's ten Rev Match lights, the tach. It
  loses one every ten seconds.
- **At the red line** (all ten) the tach stays full, for as long as it takes to shift. Until then
  everything else scores like the pit.
- **Shift** in the Backfire Hole: a jackpot worth more in each gear. Then it's the next gear.
- **Fifth gear:** the Grooveline lane, the Pot Hole and the Oil Slick are the checkered flag. Then
  it's first gear again.

There's no music: an engine, and its heart (`red_line_heart`). Green Flag keeps its sounds to
itself while this runs.
"""

from vukery import Award, Multiball, Music, Score, on

from ..shared.arrivals import arrive, leave
from ..shared.multiballs import OVER, GrandPrixMultiball
from ..shared.theme import RED
from .lights import TACH, Dashboard
from .scenes import (
    ARRIVES_WITH,
    SHIFT_WITH,
    red_line,
    red_line_jackpot,
    red_line_shift,
    red_line_super_jackpot,
)

JACKPOT = 250000              # x the gear
CHECKERED_FLAG = 2000000
TOP_GEAR = 5
DRAINS_EVERY = 10

SHIFT = "s_hole_backfire"
FINAL_RUN = {
    "s_grooveline": "l_grooveline01",
    "s_hole_grand": "l_grand1",
    "s_hole_prix": "l_prix4",
}

PIT_SCORE = 10


def at_the_red_line(points):
    """Only this many points at the red line. Below it, whatever the race pays."""
    return Score(
        lambda mode: points if mode.at_red_line else 0,
        will_block=lambda mode: mode.at_red_line,
    )


SCORING = {
    "race_switches": at_the_red_line(PIT_SCORE),
    "sw_tag_pops": at_the_red_line(PIT_SCORE),
    "s_hole_backfire": 0,        # whatever the race pays for these
    "s_pit_fuel": 0,
    "s_pit_lube": 0,
    "s_pit_tires": 0,
    "lap_complete": at_the_red_line(0),
    "red_line_shift": Award(shift_count=1),
}


class RedLine(GrandPrixMultiball):
    priority = 4000
    start_on = ("red_line_qualifier_hit", "debug_red_line")
    scenes = (red_line, red_line_jackpot, red_line_super_jackpot, red_line_shift)
    arrives_with = ARRIVES_WITH
    color = RED
    flash_every = 0.1

    player_vars = {"shift_count": 0}              # this game, for the Shift Champ
    multiball = Multiball(balls=3, shoot_again=60)
    music = Music()                              # none: the race's is quiet too
    sounds = {                                   # nor are the track's: it makes its own
        "race_switches": None,
        "chain_complete": None,
    }

    scoring = SCORING

    def cue(self, cue):         # the other three played, then any hole
        cue.mode("green_flag")
        cue.player(is_grooveline_played=1, is_luxury_played=1, is_grand_prix_played=1)
        cue.switch("s_hole_grand", state="active")

    def mode_start(self):
        self.gear = 1
        self.tach = 0
        self.at_red_line = False
        self.run = set()                               # the final run's shots made
        self.dashboard = Dashboard(self)

        super().mode_start()
        self.publish(shift="")
        self.every("drain", DRAINS_EVERY, self.drain)
        self.update_lights()

    # after the scoring: what a switch pays is what was lit when it was hit
    @on.switch("race_switches", priority=-1)
    def hit(self, switch):
        if self.gear == TOP_GEAR:
            self.final_run(switch)
        elif self.at_red_line and switch == SHIFT:
            self.shift()
        elif self.at_red_line:
            self.play_sound("bell")
            self.post("red_line_bell")
        else:
            self.rev()
        self.update_lights()

    # --- the tach

    def rev(self):
        self.tach += 1
        self.post("red_line_closer")                   # its heart beats faster
        self.play_sound("rev")
        self.post("red_line_rev", tach=self.tach)
        if self.tach < len(TACH):
            return

        self.at_red_line = True
        self.publish(shift="SHIFT!")
        arrive(self, red_line_shift, SHIFT_WITH, priority=OVER - 1)   # under its jackpots
        self.play_sound("red_line_drums", loops=-1)
        self.post("red_line_redline", gear=self.gear)

    def drain(self):
        if self.tach and not self.at_red_line and self.gear < TOP_GEAR:
            self.tach -= 1
            self.update_lights()

    # --- the gears

    def shift(self):
        self.at_red_line = False
        self.publish(shift="")
        leave(self, red_line_shift)
        self.stop_sound("red_line_drums")

        self.shift_jackpot()
        self.next_gear()

    def shift_jackpot(self):
        """Worth more in each gear."""
        value = JACKPOT * self.gear
        self.score(value * self.player.multiplier, "red_line_shift")
        self.post("red_line_shift", gear=self.gear, value=value)
        for sound in ("max_rev_end", "backfire"):
            self.play_sound(sound)
        self.call_jackpot()

    def next_gear(self):
        self.gear += 1
        self.tach = 0
        if self.gear == TOP_GEAR:
            self.run = set()
            self.post("red_line_final_run")

    def final_run(self, switch):
        self.play_sound("rev")
        self.post("red_line_rev", tach=len(TACH))
        if switch in FINAL_RUN and switch not in self.run:
            self.run.add(switch)
            self.post("red_line_closer")
        if len(self.run) == len(FINAL_RUN):
            self.checkered_flag()

    def checkered_flag(self):
        self.score(CHECKERED_FLAG, "red_line_checkered_flag")
        self.player.is_red_line_super = 1
        self.post("red_line_checkered_flag")           # the multiplier steps up
        self.show_super_jackpot()

        self.gear = 1
        self.tach = 0
        self.run = set()

    # --- the lights

    def update_lights(self):
        final = self.gear == TOP_GEAR
        self.dashboard.show(len(TACH) if final else self.tach, self.gear, self.at_red_line)
        self.dashboard.show_run(FINAL_RUN, self.run, final)
