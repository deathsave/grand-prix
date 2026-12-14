"""Which multiballs there are, and what each is built on."""

from vukery import Mode, on
from vukery.shows import flash, lit

MULTIBALLS = ("grooveline", "luxury", "grand_prix", "red_line")

JACKPOT_FOR = 1.75            # seconds on the display
SUPER_JACKPOT_FOR = 3.7       # through the chimes and the callout
OVER = 10                     # its jackpots' scenes go over its own


def ball_will_return(machine):
    """A ball that drains now comes back: a ball save is on, or a multiball's shoot again."""
    saves = machine.ball_saves.values()
    multiballs = machine.multiballs.values()
    return any(save.enabled for save in saves) or any(each.shoot_again for each in multiballs)


class MultiballMode(Mode):
    """A multiball's scene, its music and its color. `scenes` is its own scene, then its jackpot's
    and its super jackpot's. Each declares its balls as `multiball`."""

    color = None            # from shared/theme.py
    flash_every = 0.2       # seconds
    music = None
    music_after = 0         # seconds

    def mode_start(self):
        self.show_scene(self.scenes[0])
        self.play_show(flash("tag_lights_mode", self.color, every=self.flash_every))
        self.play_show(lit("l_multiball"))
        if self.music:
            self.delay("music", self.music_after, self.play_music)

    def mode_stop(self):
        if self.music:
            self.stop_sound(self.music)

    def play_music(self):
        self.play_sound(self.music, loops=-1)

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
