"""A driver's high score, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import CYAN, PINK, READABLE, WHITE


@scene
def driver_initials():
    letter = Text("{high_score.letter}", y=0.5, size=0.19, color=CYAN)

    return Scene(
        Text("Driver {high_score.player}", y=0.82, size=0.15, color=PINK),
        Text("<             >", y=0.5, size=0.19, color=CYAN),
        letter.blinks(every=0.3, does_fade=True),
        Text("{high_score.initials}", y=0.34, size=0.1, color=CYAN),
        Text("{high_score.award}", y=0.16, size=0.15, color=PINK),
    )


@scene
def driver_award():
    value = Text("{high_score.formatted}", y=0.5, size=0.19, color=WHITE, font=READABLE)

    return Scene(
        Text("{high_score.name}", y=0.8, size=0.19, color=CYAN),
        value.blinks(every=0.1, does_fade=True),
        Text("{high_score.award}", y=0.22, size=0.15, color=PINK),
    )
