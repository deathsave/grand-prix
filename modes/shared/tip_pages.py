"""A tip on the apron, between games (`tips`) and in one (`hold_for_tip`)."""

from vukery.media.scenes import Scene

from .pixels import pixelated
from .theme import DIMMED, PINK, WHITE, pixel_text


def tip_page(mode):
    """A tip, with the words, color and picture that ``mode`` publishes."""
    return _tip(mode, _header(PINK), _title(mode))


def evil_tip_page(mode):
    """Pure Evil's flashes."""
    header = _header(WHITE).blinks(every=0.125)
    return _tip(mode, header, _title(mode).blinks(every=0.125))


def _header(color):
    return pixel_text(
        "Pit Crew Tip",
        x=0.05,
        y=0.88,
        size=0.067,
        color=color,
        anchor="left",
    )


def _title(mode):
    return pixel_text(
        f"{{{mode}.title}}",
        x=0.05,
        y=0.74,
        size=0.125,
        color=f"{{{mode}.color}}",
        anchor="left",
    )


def _tip(mode, header, title):
    lines = [
        pixel_text(
            f"{{{mode}.line{number}}}",
            x=0.05,
            y=0.65 - 0.11 * number,
            size=0.046,
            color=WHITE,
            anchor="left",
        )
        for number in (1, 2, 3, 4)
    ]
    dimmed = Scene(background=DIMMED)

    return Scene(pixelated(f"{{{mode}.picture}}"), dimmed.placed(), header, title, *lines)
