"""The race's lights and chimes."""

from vukery.shows import show, step

from ..shared.theme import CYAN

SIGNAL = "tag_lights_signal"
LOOP = "tag_lights_loop"
TRACK = [f"l_loop{number:02}" for number in range(1, 19)]
GROOVELINE = [f"l_grooveline{number:02}" for number in range(1, 11)]


@show
def under_green():
    """Three dings count down with the signal lights, and the flag drops on the fourth. Its events
    count down on the display, and open the Off the Line skill shot's window."""
    yield step(0.5, lights={SIGNAL: "off"})

    for count, seconds in ((3, 1), (2, 1), (1, 0.6)):
        yield step(
            seconds,
            lights={f"l_signal{4 - count}": "on"},
            coils="c_chime1",
            events=f"off_the_line_countdown{count}",
        )
    yield step(0.4, events="off_the_line_open")        # before the final ding

    yield step(
        3,
        lights={SIGNAL: "off", "l_signal4": "on"},
        coils="c_chime3",
        events="green_flag_dropped",
    )


@show
def lap_chaser(color):
    """Once around the track."""
    for light in TRACK:
        yield step(0.05, lights={LOOP: "off", light: color})


@show
def grooveline_run():
    """Grooveline Multiball is ready: a light runs down its chain."""
    for light in GROOVELINE:
        yield step(0.1, lights={"grooveline_chain": "off", light: CYAN})
    yield step(0.1, lights={"grooveline_chain": "off"})
