"""The extra ball, on the apron: it's lit, then it's collected."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..shared.theme import GOLD, WHITE


@scene
def extra_ball():
    return Scene(Image("extra-ball"))


@scene
def extra_ball_collected():
    words = Text("Extra Ball!", size=0.34, color=WHITE)
    return Scene(words.blinks(every=0.25, does_fade=True), background=GOLD)
