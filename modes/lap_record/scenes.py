"""A lap that beats the record, on the apron: over the race, darkened."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import DIMMED, GOLD, WHITE, pixel_text, title_text

PICTURE = "green-flag-background"
ARRIVES_WITH = (PICTURE,)


@scene
def lap_record():
    words = title_text("Lap Record!", y=0.7, size=0.22, color=GOLD)
    time = pixel_text("{lap_record.time}", y=0.42, size=0.2, color=WHITE)
    was = pixel_text("beat {lap_record.was}", y=0.16, size=0.08, color=GOLD)
    shade = Scene(background=DIMMED)

    return Scene(
        pixelated(PICTURE),
        shade.placed(),
        words.blinks(every=0.25, will_fade=True),
        time,
        was,
    )
