"""A lap that beats the record, on the apron: over the race, darkened."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..shared.theme import DIMMED, GOLD, READABLE, WHITE


@scene
def lap_record():
    words = Text("Lap Record!", y=0.7, size=0.22, color=GOLD)
    time = Text("{lap_record.time}", y=0.42, size=0.2, color=WHITE, font=READABLE)
    was = Text("beat {lap_record.was}", y=0.16, size=0.08, color=GOLD, font=READABLE)
    shade = Scene(background=DIMMED)

    return Scene(
        Image("green-flag-background"),
        shade.placed(),
        words.blinks(every=0.25, will_fade=True),
        time,
        was,
    )
