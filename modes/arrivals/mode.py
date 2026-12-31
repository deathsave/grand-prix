"""Arrivals: how a mode's scene comes onto the apron. Its background dissolves in, in big blocks,
over what was there, and sharpens, under its other pictures; then the scene takes over
(`modes/shared/arrivals.py`)."""

from vukery import Mode, on

from ..shared.arrivals import ARRIVES_IN, LAYERS, OVERLAP
from .scenes import arriving


class Arrivals(Mode):
    priority = 5900           # over every mode's scenes, under the Pit Crew's tips: they slide
    start_on = "reset_complete"
    is_game = False           # it starts before any game, so it's there for the first
    scenes = (arriving,)

    def mode_start(self):
        self.scene = None             # the scene whose pictures are arriving, by its delay's name

    @on.event("arrival")
    def arrive(self, scene, pictures=(), brightness=1.0):
        """Another arrival, even one over the last, starts from big blocks."""
        self.scene = scene
        names = (*pictures, *[""] * LAYERS)[:LAYERS]
        self.publish(brightness=brightness, **{f"layer{n}": name for n, name in enumerate(names)})

        self.remove_scene(arriving)
        self.show_scene(arriving, is_overlay=True, seconds=ARRIVES_IN + OVERLAP)

    @on.event("arrival_cancelled")
    def cancelled(self, scene):
        """Its scene went before it came: its pictures go too, unless another's are arriving."""
        if scene == self.scene:
            self.remove_scene(arriving)
