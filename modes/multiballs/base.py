"""What each multiball is built on."""

from typing import Any, ClassVar

from vukery import Mode

JACKPOT_FOR = 1.75            # seconds on the display
SUPER_JACKPOT_FOR = 3.7       # through the chimes and the callout
OVER = 10                     # its jackpots' scenes go over its own


class MultiballMode(Mode):
    """A multiball: the balls (`multiballs:` in config/playfield.yaml, by the mode's name), its
    scene, its music and its color. `scenes` is its own scene, then its jackpot's and its super
    jackpot's."""

    color: ClassVar[str]
    flash_speed: ClassVar[float] = 5
    music: ClassVar[str | None] = None
    music_after: ClassVar[float] = 0         # seconds

    def mode_start(self, **_: Any) -> None:
        self.show_scene(self.scenes[0])
        self.play_show(
            "flash_color",
            speed=self.flash_speed,
            show_tokens={"lights": "tag_lights_mode", "color": self.color},
        )
        self.play_show("on", key="lamp", show_tokens={"lights": "l_multiball"})
        if self.music:
            self.delay("music", self.music_after, self.play_music)
        self.machine.multiballs[self.name].start()

    def mode_stop(self, **_: Any) -> None:
        self.machine.multiballs[self.name].stop()
        if self.music:
            self.stop_sound(self.music)

    def play_music(self) -> None:
        self.play_sound(self.music, loops=-1)

    def show_jackpot(self) -> None:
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
