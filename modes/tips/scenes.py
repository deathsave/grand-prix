"""The apron between games."""

from vukery.media.scenes import Image, Scene, Text, Video, scene

from ..pit.theme import CYAN, DIMMED, PINK, READABLE, WHITE


@scene
def death_save():
    """Death Save Pinball Cult's animation, as attract begins."""
    return Scene(Video("death_save"))


@scene
def splash():
    """The high scores, over the car."""
    best = Text(
        "{high_score.score1_name}: {high_score.score1_value:,}",
        x=0.03,
        y=0.78,
        size=0.083,
        color=WHITE,
        anchor="left",
        font=READABLE,
    )
    places = [_place(place, y) for place, y in (("1st", 0.69), ("2nd", 0.62), ("3rd", 0.55))]

    return Scene(
        Image("splash"),
        Text("Grand Champion", x=0.03, y=0.92, size=0.125, color=CYAN, anchor="left"),
        best,
        *places,
        *_champ("Shift Champ", "shift_count", "Shifts", y=0.26),
        *_champ("Laps Champ", "lap_count", "Laps", y=0.12),
        Text("FREE PLAY", x=0.97, y=0.06, size=0.05, color=WHITE, anchor="right", font=READABLE),
    )


def _place(place: str, y: float) -> Text:
    """1st place is the score table's second: the Grand Champion is over it."""
    entry = f"high_score.score{int(place[0]) + 1}"
    words = f"{place}: {{{entry}_name}} ({{{entry}_value:,}})"
    return Text(words, x=0.03, y=y, size=0.058, color=WHITE, anchor="left", font=READABLE)


def _champ(label: str, category: str, unit: str, y: float) -> tuple[Text, Text]:
    entry = f"high_score.{category}1"
    words = f"{{{entry}_name}}: {{{entry}_value}} {unit}"
    return (
        Text(label, x=0.03, y=y, size=0.042, color=PINK, anchor="left", font=READABLE),
        Text(words, x=0.03, y=y - 0.06, size=0.038, color=WHITE, anchor="left", font=READABLE),
    )


@scene
def tip():
    return tip_page("tips")


@scene
def evil_tip():
    return evil_tip_page("tips")


def tip_page(mode: str) -> Scene:
    """A tip, with the words, color and picture that ``mode`` publishes."""
    return _tip(mode, _header(PINK), _title(mode))


def evil_tip_page(mode: str) -> Scene:
    """Pure Evil's flashes."""
    header = _header(WHITE).blinks(every=0.125)
    return _tip(mode, header, _title(mode).blinks(every=0.125))


def _header(color: str) -> Text:
    return Text("Pit Crew Tip", x=0.05, y=0.88, size=0.067, color=color, anchor="left")


def _title(mode: str) -> Text:
    return Text(
        f"{{{mode}.title}}",
        x=0.05,
        y=0.74,
        size=0.125,
        color=f"{{{mode}.color}}",
        anchor="left",
    )


def _tip(mode: str, header: Text, title: Text) -> Scene:
    lines = [
        Text(
            f"{{{mode}.line{number}}}",
            x=0.05,
            y=0.65 - 0.11 * number,
            size=0.046,
            color=WHITE,
            anchor="left",
            font=READABLE,
        )
        for number in (1, 2, 3, 4)
    ]
    dimmed = Scene(background=DIMMED)

    return Scene(Image(f"{{{mode}.picture}}"), dimmed.placed(), header, title, *lines)
