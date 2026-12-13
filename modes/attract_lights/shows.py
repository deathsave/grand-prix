"""The attract show: the acts, played frame by frame, with only what changes in each."""

from vukery.shows import show, step

from .acts import ACTS
from .colors import BLACK, PLAYER_UP, Color
from .lamps import Lamp

FRAMES = 10                   # a second: more is more serial traffic than the boards need
COLOR_STEP = 16               # coarse colors, so a slow fade isn't a change every frame


@show
def attract(lamps: list[Lamp]):
    showing: dict[str, str] = {}
    changes: dict[str, str] = {}
    frames = 0                # since the last change

    for seconds, act in ACTS:
        for frame in range(round(seconds * FRAMES)):
            colors = {lamp.name: shown(lamp, act(frame / FRAMES, lamp)) for lamp in lamps}
            new = {name: color for name, color in colors.items() if showing.get(name) != color}
            if new and frames:
                yield step(frames / FRAMES, lights=changes)
                frames = 0
            changes = new or changes
            showing = colors
            frames += 1

    yield step(frames / FRAMES, lights=changes)


def shown(lamp: Lamp, color: Color) -> str:
    """What a lamp can do with a color: an LED shows it, the others are on from half of it."""
    if not lamp.in_color:
        return "on" if max(color) >= 0.5 else "off"
    if lamp.group == "backbox_player_up":
        color = nearest_player_up(color)

    steps = [min(255, round(part * 255 / COLOR_STEP) * COLOR_STEP) for part in color]
    return "".join(f"{part:02x}" for part in steps) if any(steps) else "off"


def nearest_player_up(color: Color) -> Color:
    """The drivers in the backbox are only ever white, cyan or blue."""
    brightness = max(color)
    if not brightness:
        return BLACK

    def distance(other: Color) -> float:
        return sum((a / brightness - b) ** 2 for a, b in zip(color, other, strict=True))

    red, green, blue = min(PLAYER_UP, key=distance)
    return (red * brightness, green * brightness, blue * brightness)
