"""A replay, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import GOLD, WHITE


@scene
def replay():
    words = Text("Replay!", size=0.27, color=WHITE)
    return Scene(words.blinks(every=0.25, fade=True), background=GOLD)
