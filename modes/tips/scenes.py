"""The apron between games."""

from vukery.media.scenes import Scene, Video, scene

from ..shared.scenes import the_car
from ..shared.theme import CYAN, PINK, WHITE, pixel_text
from ..shared.tip_pages import evil_tip_page, tip_page


@scene
def death_save():
    """Death Save Pinball Cult's animation, as attract begins."""
    return Scene(Video("death_save"))


@scene
def splash():
    """The high scores, over the car."""
    best = pixel_text(
        "{high_score.score1_name}: {high_score.score1_value:,}",
        x=0.03,
        y=0.78,
        size=0.083,
        color=WHITE,
        anchor="left",
    )
    credits = pixel_text(
        "{credits.text}",
        x=0.69,
        y=0.06,
        size=0.05,
        color=WHITE,
        anchor="right",
    )
    places = [_place(place, y) for place, y in (("1st", 0.69), ("2nd", 0.62), ("3rd", 0.55))]

    return Scene(
        the_car(),
        pixel_text(
            "Grand Champion",
            x=0.03,
            y=0.92,
            size=0.1,
            color=CYAN,
            anchor="left",
        ),
        best,
        *places,
        *_champ("Lap Record", "lap_record", y=0.40),
        *_champ("Shift Champ", "shift_champ", y=0.26),
        *_champ("Laps Champ", "laps_champ", y=0.12),
        credits,
    )


def _place(place, y):
    """1st place is the score table's second: the Grand Champion is over it."""
    entry = f"high_score.score{int(place[0]) + 1}"
    words = f"{place}: {{{entry}_name}} ({{{entry}_value:,}})"
    return pixel_text(words, x=0.03, y=y, size=0.058, color=WHITE, anchor="left")


def _champ(label, champ, y):
    words = f"{{tips.{champ}}}"           # the mode says who, or that nobody is
    return (
        pixel_text(label, x=0.03, y=y, size=0.042, color=PINK, anchor="left"),
        pixel_text(words, x=0.03, y=y - 0.06, size=0.038, color=WHITE, anchor="left"),
    )


@scene
def tip():
    return tip_page("tips")


@scene
def evil_tip():
    return evil_tip_page("tips")
