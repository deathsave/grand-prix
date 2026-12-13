"""Grooveline Multiball: two balls, and everything on the left side of the playfield.

The Grooveline lane, the multiball target and the Pot Hole (or the target below it) each pay a
jackpot, worth more every time, and light the next Grooveline insert from the bottom up. The tenth
is the super jackpot instead, and holds a step of the multiplier until the multiball ends.
"""

from typing import Any

from vukery import on

from ..multiballs.base import MultiballMode
from ..pit.theme import CYAN
from .scenes import grooveline, grooveline_jackpot, grooveline_super_jackpot

JACKPOT = 30000
GROWS_BY = 5000
SUPER_JACKPOT = 250000

SHOTS = ("l_grooveline01", "l_multiball", "l_grand1")
INSERTS = [f"l_grooveline{number:02}" for number in range(10, 0, -1)]      # from the bottom up
KEY = "grooveline"


class Grooveline(MultiballMode):
    priority = 3000
    start_on = "grooveline_qualifier_hit"
    stop_on = "multiball_grooveline_ended"
    scenes = (grooveline, grooveline_jackpot, grooveline_super_jackpot)
    color = CYAN
    music = "groove_thing"

    def mode_start(self, **_: Any) -> None:
        self.hits = 0
        super().mode_start()
        self.play_sound("grooveline_starting")
        self.show_shots()

    def mode_stop(self, **_: Any) -> None:
        super().mode_stop()
        for light in INSERTS:
            self.machine.lights[light].remove(KEY)

    @on.switch("s_grooveline")
    @on.switch("s_target_multiball")
    @on.switch("s_hole_grand")
    @on.switch("s_target_save")
    def shot(self) -> None:
        if self.hits >= len(INSERTS):
            return
        self.hits += 1
        self.show_shots()

        if self.hits < len(INSERTS):
            value = JACKPOT + GROWS_BY * (self.hits - 1)
            self.score(value * self.player.multiplier, "grooveline_jackpot")
            self.post("grooveline_jackpot", hits=self.hits, value=value)
            self.play_sound("jackpot")
            self.show_jackpot()
        else:
            self.score(SUPER_JACKPOT, "grooveline_super_jackpot")
            self.player.is_grooveline_super = 1
            self.post("grooveline_super_jackpot")      # the multiplier steps up, and holds
            self.show_super_jackpot()

    def show_shots(self) -> None:
        """The inserts lit so far, over the chain's progress, and the shots blinking."""
        for number, light in enumerate(INSERTS):
            lamp = self.machine.lights[light]
            if number < self.hits:
                lamp.on(priority=self.priority + 10, key=KEY)
            else:
                lamp.off(priority=self.priority + 10, key=KEY)

        for light in SHOTS:
            if self.hits >= len(INSERTS):
                self.stop_show(light)
            elif self.hits == 0:
                self.play_show(
                    "flash",
                    key=light,
                    speed=4,
                    priority=20,
                    show_tokens={"lights": light},
                )
