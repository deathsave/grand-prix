"""The jackpots, over a multiball's scene, on its color. Each one's `scenes.py` makes its own."""

from vukery.media.scenes import Scene, Text

from ..pit.theme import WHITE


def jackpot_on(color: str) -> Scene:
    words = Text("Jackpot!", size=0.27, color=WHITE)
    return Scene(words.blinks(every=0.25, fade=True), background=color)


def super_jackpot_on(color: str) -> Scene:
    words = Text("SUPER JACKPOT!", size=0.2, color=WHITE)
    return Scene(words.blinks(every=0.25, fade=True), background=color)
