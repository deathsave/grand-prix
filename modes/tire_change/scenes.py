"""Tire Change on the apron, over the tires target's art: the question, and the new tires."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..shared.theme import DIMMED, WHITE


@scene
def tire_question():
    hold = Text("Hold both flippers", y=0.64, size=0.14, color=WHITE)
    tires = Text(
        "for {tire_change.other}",
        y=0.38,
        size=0.22,
        color="{tire_change.other_color}",
    )

    return _over_the_tires(hold, tires.blinks(every=0.25, will_fade=True))


@scene
def tires_on():
    words = Text("{tire_change.tires} on!", size=0.25, color="{tire_change.tires_color}")
    return _over_the_tires(words)


def _over_the_tires(*words):
    shade = Scene(background=DIMMED)
    return Scene(Image("tire-change"), shade.placed(), *words)
