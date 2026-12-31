"""The apron's look: every background in small blocks, as a 1986 game's would be. Words, gauges and
frames stay sharp over it."""

from vukery.media.scenes import Shader

PIXEL = 4                     # pixels of a picture across each block


def pixelated(picture):
    """A whole-display picture, in blocks. It gives every value an arrival changes: a shader's
    values carry over from one actor to the next that draws with it, unless it says its own."""
    values = {"resting": PIXEL, "seconds": 0, "brightness": 1}       # there already, at its own
    return Shader("pixelate", picture=picture, values=values)
