"""The apron between games."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..pit.theme import CYAN, DIMMED, PINK, READABLE, WHITE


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
    title = Text("{tips.title}", x=0.05, y=0.74, size=0.125, color="{tips.color}", anchor="left")
    return _tip(_header(PINK), title)


@scene
def evil_tip():
    """Pure Evil's flashes."""
    title = Text("{tips.title}", x=0.05, y=0.74, size=0.125, color="{tips.color}", anchor="left")
    return _tip(_header(WHITE).blinks(every=0.125), title.blinks(every=0.125))


def _header(color: str) -> Text:
    return Text("Pit Crew Tip", x=0.05, y=0.88, size=0.067, color=color, anchor="left")


def _tip(header: Text, title: Text) -> Scene:
    lines = [
        Text(
            f"{{tips.line{number}}}",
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

    return Scene(Image("{tips.picture}"), dimmed.placed(), header, title, *lines)
