"""The bonus, on the apron."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..pit.theme import CYAN, DIMMED, GOLD, PINK, READABLE, WHITE

LEFT, RIGHT = 0.06, 0.94


@scene
def results_board():
    rows = [text for row in (1, 2, 3, 4) for text in _row(row)]
    total = Text(
        "{results_board.total}",
        x=RIGHT,
        y=0.11,
        size=0.108,
        color=GOLD,
        anchor="right",
        font=READABLE,
    )

    return Scene(
        Image("green-flag-background"),
        Scene(background=DIMMED).placed(),
        Text("End of Ball Bonus", y=0.86, size=0.146, color=CYAN),
        *rows,
        Text("{results_board.total_label}", x=LEFT, y=0.11, size=0.117, color=CYAN, anchor="left"),
        total.blinks(every=0.5, fade=True),
    )


def _row(row: int) -> tuple[Text, Text]:
    y = 0.81 - 0.13 * row
    label = f"{{results_board.label{row}}}"
    points = f"{{results_board.points{row}}}"
    return (
        Text(label, x=LEFT, y=y, size=0.071, color=PINK, anchor="left", font=READABLE),
        Text(points, x=RIGHT, y=y, size=0.071, color=WHITE, anchor="right", font=READABLE),
    )
