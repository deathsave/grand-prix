"""What each multiball is built on."""

from typing import Any, ClassVar

from vukery import Mode, on
from vukery.shows import flash, lit

JACKPOT_FOR = 1.75            # seconds on the display
SUPER_JACKPOT_FOR = 3.7       # through the chimes and the callout
OVER = 10                     # its jackpots' scenes go over its own


class MultiballMode(Mode):
    """A multiball's scene, its music and its color. `scenes` is its own scene, then its jackpot's
    and its super jackpot's. Each declares its balls as `multiball`."""

    color: ClassVar[str]
    flash_every: ClassVar[float] = 0.2       # seconds
    music: ClassVar[str | None] = None
    music_after: ClassVar[float] = 0         # seconds

    def mode_start(self, **_: Any) -> None:
        self.show_scene(self.scenes[0])
        self.play_show(flash("tag_lights_mode", self.color, every=self.flash_every))
        self.play_show(lit("l_multiball"))
        if self.music:
            self.delay("music", self.music_after, self.play_music)

    def mode_stop(self, **_: Any) -> None:
        if self.music:
            self.stop_sound(self.music)

    def play_music(self) -> None:
        self.play_sound(self.music, loops=-1)

    def call_jackpot(self) -> None:
        """Its picture comes up with the callout, which may have to wait for another."""
        self.play_sound("jackpot", events_when_played=("jackpot_callout_played",))

    @on.event("jackpot_callout_played")
    def show_jackpot(self, **_: Any) -> None:
        jackpot = self.scenes[1]
        self.show_scene(jackpot, priority=OVER)
        self.delay("jackpot_scene", JACKPOT_FOR, lambda: self.remove_scene(jackpot))

    def show_super_jackpot(self) -> None:
        """It replaces a jackpot that's still up."""
        _, jackpot, super_jackpot = self.scenes[:3]
        self.cancel_delay("jackpot_scene")
        self.remove_scene(jackpot)
        self.show_scene(super_jackpot, priority=OVER)
        self.delay("super_scene", SUPER_JACKPOT_FOR, lambda: self.remove_scene(super_jackpot))
