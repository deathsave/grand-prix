"""A driver's high score, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.theme import CYAN, PINK, WHITE, pixel_text


@scene
def driver_initials():
    letter = pixel_text("{high_score.letter}", y=0.5, size=0.19, color=CYAN)

    return Scene(
        pixel_text("Driver {high_score.player}", y=0.82, size=0.15, color=PINK),
        pixel_text("<             >", y=0.5, size=0.19, color=CYAN),
        letter.blinks(every=0.3, will_fade=True),
        pixel_text("{high_score.initials}", y=0.34, size=0.1, color=CYAN),
        pixel_text("{high_score.award}", y=0.16, size=0.15, color=PINK),
    )


@scene
def driver_award():
    value = pixel_text("{high_score.formatted}", y=0.5, size=0.19, color=WHITE)

    return Scene(
        pixel_text("{high_score.name}", y=0.8, size=0.19, color=CYAN),
        value.blinks(every=0.1, will_fade=True),
        pixel_text("{high_score.award}", y=0.22, size=0.15, color=PINK),
    )
