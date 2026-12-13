"""The jackpots, over a multiball's scene, on its color. Each one's `scenes.py` makes its own."""

from vukery.media.scenes import Image, Scene, Text

from ..pit.theme import WHITE

TINT = "99"                   # how solid the color is over a picture: 60%


def jackpot_on(color: str, picture: str | None = None) -> Scene:
    """On the color, or with a picture (the mode's `-shot`) showing through it."""
    words = Text("Jackpot!", size=0.27, color=WHITE).blinks(every=0.25, fade=True)
    if picture is None:
        return Scene(words, background=color)

    tint = Scene(background=color + TINT)
    return Scene(Image(picture), tint.placed(), words)


def super_jackpot_on(color: str) -> Scene:
    words = Text("SUPER JACKPOT!", size=0.2, color=WHITE)
    return Scene(words.blinks(every=0.25, fade=True), background=color)
