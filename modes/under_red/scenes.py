"""The red flag, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import mode_slide


@scene
def under_red():
    return mode_slide("red-flag", "Red Flag")
