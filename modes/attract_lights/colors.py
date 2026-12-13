"""Synthwave colors, and mixing them. A color here is red, green and blue, from 0 to 1."""

type Color = tuple[float, float, float]

BLACK: Color = (0.0, 0.0, 0.0)
ON: Color = (1.0, 1.0, 1.0)


def _color(digits: str) -> Color:
    red, green, blue = (int(digits[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return (red, green, blue)


HOT_PINK = _color("ff1f8e")
PINK = _color("df02e3")
PURPLE = _color("8a2be2")
VIOLET = _color("4b0fa8")
BLUE = _color("2d5bff")
CYAN = _color("00e9ff")
ORANGE = _color("ff7f35")
SUN = _color("ffd319")

NEON = (HOT_PINK, PINK, PURPLE, VIOLET, BLUE, CYAN)
SUNSET = (SUN, ORANGE, HOT_PINK, PINK, PURPLE)
PLAYER_UP = (ON, CYAN, BLUE)


def dim(color: Color, amount: float) -> Color:
    amount = max(0.0, min(1.0, amount))
    return (color[0] * amount, color[1] * amount, color[2] * amount)


def add(a: Color, b: Color) -> Color:
    return (min(1.0, a[0] + b[0]), min(1.0, a[1] + b[1]), min(1.0, a[2] + b[2]))


def mix(a: Color, b: Color, amount: float) -> Color:
    return add(dim(a, 1 - amount), dim(b, amount))


def gradient(colors: tuple[Color, ...], place: float) -> Color:
    """Around the colors and back to the first, ``place`` going from 0 to 1."""
    place = place % 1.0 * len(colors)
    first = int(place)
    return mix(colors[first], colors[(first + 1) % len(colors)], place - first)
