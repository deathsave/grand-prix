"""What each multiball is built on."""

from vukery import Mode, on
from vukery.shows import flash, lit

JACKPOT_FOR = 1.75            # seconds on the display
SUPER_JACKPOT_FOR = 3.7       # through the chimes and the callout
OVER = 10                     # its jackpots' scenes go over its own


class GrandPrixMultiball(Mode):
    """A multiball's scene and its color. `scenes` is its own scene, then its jackpot's and its
    super jackpot's. Each declares its balls as `multiball`, and its music as `music`."""

    tags = "multiball"      # self.is_running("multiball"): is any of them on?

    color = None            # from shared/theme.py
    flash_every = 0.2       # seconds

    def mode_start(self):
        self.show_scene(self.scenes[0])
        self.play_show(flash("tag_lights_mode", self.color, every=self.flash_every))
        self.play_show(lit("l_multiball"))

    def call_jackpot(self):
        """Its picture comes up with the callout, which may have to wait for another."""
        self.play_sound("jackpot", events_when_played=("jackpot_callout_played",))

    @on.event("jackpot_callout_played")
    def show_jackpot(self):
        self.show_scene(self.scenes[1], priority=OVER, seconds=JACKPOT_FOR)

    def show_super_jackpot(self):
        """It replaces a jackpot that's still up."""
        _, jackpot, super_jackpot = self.scenes[:3]
        self.remove_scene(jackpot)
        self.show_scene(super_jackpot, priority=OVER, seconds=SUPER_JACKPOT_FOR)
