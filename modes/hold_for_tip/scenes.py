"""The tip for what's being played, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import READABLE, WHITE
from ..shared.tip_pages import evil_tip_page, tip_page

HINT_WIDTH = 0.39             # of the display: the words and a bit either side
HINT_HEIGHT = 0.07


@scene
def tip_in_play():
    return tip_page("hold_for_tip")


@scene
def evil_tip_in_play():
    return evil_tip_page("hold_for_tip")


@scene
def tip_hint():
    """In the top right corner, over whatever's showing: how to get the tip."""
    words = Text(
        "Hold right flipper for mode tips.",
        x=0.95,
        size=0.5,
        color=WHITE,
        anchor="right",
        font=READABLE,
    )
    box = Scene(
        words,
        background="000000aa",    # aa: two thirds black, so what's under it shows a little
        corner_radius=0.5,
        corners=("bottom_left",),
    )
    corner = box.placed(
        x=1 - HINT_WIDTH / 2,
        y=1 - HINT_HEIGHT / 2,
        width=HINT_WIDTH,
        height=HINT_HEIGHT,
    )

    return Scene(corner)
