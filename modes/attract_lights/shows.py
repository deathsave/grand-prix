"""The attract show: the acts, played frame by frame, with only what changes in each."""

from vukery.shows import show, step

from .acts import ACTS
from .colors import ON, dim

FRAMES = 10                   # a second: more is more serial traffic than the boards need
COLOR_STEP = 16               # coarse colors, so a slow fade isn't a change every frame


@show
def attract(lamps):
    changes = {}
    frames = 0                # since the last change

    for new in _changes(lamps):
        if new and frames:
            yield step(frames / FRAMES, lights=changes)
            frames = 0
        changes = new or changes
        frames += 1

    yield step(frames / FRAMES, lights=changes)


def _changes(lamps):
    """Each frame, the lamps whose color it changes (none, often)."""
    showing = {}
    for colors in _frames(lamps):
        yield {name: color for name, color in colors.items() if showing.get(name) != color}
        showing = colors


def _frames(lamps):
    """Each lamp's color, frame by frame, act after act."""
    for seconds, act in ACTS:
        for frame in range(round(seconds * FRAMES)):
            yield {lamp.name: shown(lamp, act(frame / FRAMES, lamp)) for lamp in lamps}


def shown(lamp, color):
    """What a lamp can do with a color: an LED shows it, the others are on from half of it."""
    if not lamp.in_color:
        return "on" if max(color) >= 0.5 else "off"
    if lamp.group == "backbox_player_up":
        color = dim(ON, max(color))           # white: the translite makes it cyan

    steps = [min(255, round(part * 255 / COLOR_STEP) * COLOR_STEP) for part in color]
    return "".join(f"{part:02x}" for part in steps) if any(steps) else "off"
