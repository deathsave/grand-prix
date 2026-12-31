"""Grooveline Multiball: two balls, and everything on the left side of the playfield.

The Grooveline lane, the multiball target and the Pot Hole (or the target below it) each pay a
jackpot, worth more every time, and light the next Grooveline insert from the bottom up. The tenth
is the super jackpot instead, and holds a step of the multiplier until the multiball ends.
"""

from vukery import Multiball, Music, on
from vukery.shows import flash

from ..shared.chains import FULL
from ..shared.multiballs import GrandPrixMultiball
from ..shared.theme import CYAN
from .scenes import ARRIVES_WITH, grooveline, grooveline_jackpot, grooveline_super_jackpot

JACKPOT = 30000
GROWS_BY = 5000
SUPER_JACKPOT = 250000

SHOTS = ("l_grooveline01", "l_multiball", "l_grand1")
INSERTS = [f"l_grooveline{number:02}" for number in range(10, 0, -1)]      # from the bottom up


class Grooveline(GrandPrixMultiball):
    priority = 3000
    start_on = "grooveline_qualifier_hit"
    scenes = (grooveline, grooveline_jackpot, grooveline_super_jackpot)
    arrives_with = ARRIVES_WITH
    color = CYAN
    music = Music("groove_thing")

    multiball = Multiball(balls=2, shoot_again=10)

    def cue(self, cue):
        cue.mode("green_flag")
        cue.player(grooveline_chain=FULL["grooveline"])
        cue.switch("s_target_multiball")

    def mode_start(self):
        self.hits = 0
        super().mode_start()
        self.play_sound("grooveline_starting")
        self.show_shots()

    @on.switch("s_grooveline", "s_target_multiball", "s_hole_grand", "s_target_save")
    def shot(self):
        if self.hits >= len(INSERTS):
            return
        self.hits += 1
        self.show_shots()

        if self.hits < len(INSERTS):
            self.jackpot()
        else:
            self.super_jackpot()

    def jackpot(self):
        """Worth more each hit."""
        value = JACKPOT + GROWS_BY * (self.hits - 1)
        self.score(value * self.player.multiplier, "grooveline_jackpot")
        self.post("grooveline_jackpot", hits=self.hits, value=value)
        self.call_jackpot()

    def super_jackpot(self):
        self.score(SUPER_JACKPOT, "grooveline_super_jackpot")
        self.player.is_grooveline_super = 1
        self.post("grooveline_super_jackpot")      # the multiplier steps up, and holds
        self.show_super_jackpot()

    def show_shots(self):
        """The inserts lit so far, over the chain's progress, and the shots blinking."""
        self.light(INSERTS[:self.hits], priority=10)
        self.light(INSERTS[self.hits:], "off", priority=10)

        for light in SHOTS:
            if self.hits >= len(INSERTS):
                self.stop_show(light)
            elif self.hits == 0:
                self.play_show(flash(light), key=light, priority=20)
