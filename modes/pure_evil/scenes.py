"""Pure Evil, on the apron."""

from vukery.media.scenes import Image, Scene, scene


@scene
def pure_evil():
    return Scene(Image("pure-evil").blinks(every=0.5, does_fade=True))
