"""The bonus, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import CYAN, DIMMED, GOLD, PINK, WHITE, pixel_text

LEFT, RIGHT = 0.06, 0.94


@scene
def results_board():
    rows = [text for row in (1, 2, 3, 4) for text in _row(row)]
    total = pixel_text(
        "{bonus.total_points}",
        x=RIGHT,
        y=0.11,
        size=0.108,
        color=GOLD,
        anchor="right",
    )

    return Scene(
        pixelated("{bonus.picture}"),
        Scene(background=DIMMED).placed(),
        pixel_text("End of Ball Bonus", y=0.86, size=0.146, color=CYAN),
        *rows,
        pixel_text(
            "{bonus.total_label}",
            x=LEFT,
            y=0.11,
            size=0.117,
            color=CYAN,
            anchor="left",
        ),
        total.blinks(every=0.5, will_fade=True),
    )


def _row(row):
    y = 0.81 - 0.13 * row
    label = f"{{bonus.label{row}}}"
    points = f"{{bonus.points{row}}}"
    return (
        pixel_text(label, x=LEFT, y=y, size=0.071, color=PINK, anchor="left"),
        pixel_text(points, x=RIGHT, y=y, size=0.071, color=WHITE, anchor="right"),
    )
