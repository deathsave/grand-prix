"""The match's lamps and chimes."""

from vukery.shows import HOLD, show, step

LAMPS = [f"l_backbox_match{number:02}" for number in (10, 20, 30, 40, 50, 60, 70, 80, 90, 0)]


@show
def tach(reading: int):
    """The first ``reading`` lamps, 10 to 90 and then 00."""
    lamps = {lamp: "on" if place < reading else "off" for place, lamp in enumerate(LAMPS)}
    yield step(HOLD, lights=lamps)


@show
def match_chimes():
    yield step(0.25, coils="c_chime1")
    yield step(0.4, coils="c_chime3")
