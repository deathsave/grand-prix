"""Tire Change on the apron: the question, and the new tires."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import WHITE, YELLOW


@scene
def tire_question():
    hold = Text("Hold both flippers", y=0.64, size=0.14, color=WHITE)
    tires = Text("for {tire_change.other}", y=0.38, size=0.22, color=YELLOW)
    return Scene(hold, tires.blinks(every=0.25, fade=True), background="000000")


@scene
def tires_on():
    words = Text("{player.tires} on!", size=0.25, color="000000")
    return Scene(words, background=YELLOW)
