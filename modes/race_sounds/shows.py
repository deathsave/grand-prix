"""Once around the track, on its lights."""

from vukery.shows import show, step

LOOP = "tag_lights_loop"
TRACK = [f"l_loop{number:02}" for number in range(1, 19)]


@show
def lap_chaser(color):
    """Once around the track."""
    for light in TRACK:
        yield step(0.05, lights={LOOP: "off", light: color})
