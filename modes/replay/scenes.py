"""A replay, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import GOLD, WHITE


@scene
def replay():
    words = Text("Replay!", y=0.58, size=0.27, color=WHITE)
    award = Text("{replay.award}", y=0.27, size=0.1, color=WHITE)

    return Scene(words.blinks(every=0.25, does_fade=True), award, background=GOLD)
