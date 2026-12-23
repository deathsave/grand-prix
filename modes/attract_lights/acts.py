"""The acts of the attract show. Each is a function of the time (in seconds, from its start) and a
lamp, that returns the lamp's color then."""

from dataclasses import dataclass
from math import atan2, cos, exp, hypot, pi, sin

from .colors import (
    BLACK,
    BLUE,
    CYAN,
    HOT_PINK,
    NEON,
    ON,
    ORANGE,
    PINK,
    PURPLE,
    SUN,
    SUNSET,
    VIOLET,
    add,
    dim,
    gradient,
    mix,
)

LOOP = 18                     # lights around the track
CHAIN = 10                    # Grooveline's, and Luxury's
GEAR = 2.0                    # seconds the tach takes to climb through one
PIT = {"l_pit_fuel": CYAN, "l_pit_lube": PURPLE, "l_pit_tires": HOT_PINK}


def band(value, center, width):
    """1 at the middle of a band, down to 0 at its edges."""
    return max(0.0, 1.0 - abs(value - center) / width)


def comet(head, length, place, around):
    """How bright a light is as a comet goes by, its tail fading behind it."""
    behind = (head - place) % around
    return max(0.0, 1.0 - behind / length)


def when(condition):
    return ON if condition else BLACK


# --- 1: the signals count down, then a cyan burst


def start_lights(t, lamp):
    if lamp.group == "signal":
        return when(t >= 0.5 and lamp.number <= int(t))
    if t < 4:
        pulse = exp(-(t % 1.0) * 5) if t >= 0.5 else 0
        return dim(gradient(SUNSET, int(t) / 4), pulse) if lamp.in_color else BLACK

    green = t - 4
    if lamp.in_color:
        return dim(mix(CYAN, BLUE, min(1, green)), exp(-green * 1.5))
    return when(green < 0.6 or 0.8 < green < 1.0)


# --- 2: comets lap the track faster and faster, and the tach climbs through the gears


@dataclass(frozen=True)
class Lap:
    """Where the race is, t seconds in."""

    t: float
    travelled: float          # lights a comet has gone
    rpm: float                # 0 to 1, through each gear
    flick: int                # 0 or 1, 8 times a second
    beat: int                 # 6 a second

    @classmethod
    def at(cls, t):
        return cls(
            t=t,
            travelled=6 * t + 124.8 * (t / 12) ** 2.5,   # 6 lights a second, up to 32
            rpm=(t % GEAR / GEAR) ** 0.7,
            flick=int(t * 8) % 2,
            beat=int(t * 6),
        )


def race(t, lamp):
    lap = Lap.at(t)
    if lit := RACING.get(lamp.group):
        return lit(lap, lamp)
    if color := PIT.get(lamp.name):
        return dim(color, 0.7 + 0.3 * sin(t * 6 + lamp.x * 10))
    return BLACK


def _comets(lap, lamp):
    """Three of them, a third of a lap apart."""
    color = BLACK
    for third, racer in enumerate((CYAN, PINK, ORANGE)):
        head = lap.travelled + third * LOOP / 3
        color = add(color, dim(racer, comet(head, 5, lamp.number - 1, LOOP)))
    return color


def _grooveline(lap, lamp):
    passing = comet(lap.travelled * 0.6, 3, lamp.number - 1, CHAIN + 4)
    return dim(gradient((PURPLE, PINK, CYAN), lap.t / 3), passing)


def _bonus(lap, lamp):
    return when(comet(lap.travelled * 0.6, 2, lamp.number - 1, CHAIN + 4) > 0.4)


def _player_up(lap, lamp):
    color = gradient(NEON, lap.t * 0.5 + lamp.number / 4)
    return color if lap.beat % 4 == lamp.number - 1 else BLACK


RACING = {
    "loop": _comets,
    "grooveline": _grooveline,
    "bonus": _bonus,
    # 10 to 90, and 00 is the red line
    "backbox_match": lambda lap, lamp: when(((lamp.number or 100) / 10 - 0.5) / 10 <= lap.rpm),
    "tach": lambda lap, lamp: when(lap.rpm > 0.85),
    "grand": lambda lap, lamp: when((6 - lamp.number) / 5 <= lap.rpm),     # up from the bottom
    "prix": lambda lap, lamp: when(lamp.number / 4 <= lap.rpm),
    "swerve": lambda lap, lamp: when(lap.flick == lamp.number % 2),
    "backfire": lambda lap, lamp: dim(ORANGE, 0.5 + 0.5 * lap.flick),
    "outlane_bottom": lambda lap, lamp: when(lap.beat % 2 == 0),
    "outlane_top": lambda lap, lamp: when(lap.beat % 2 == 1),
    "multiplier": lambda lap, lamp: when(lap.beat % 3 == lamp.number - 1),
    "backbox_player_up": _player_up,
    "backbox_players_in": lambda lap, lamp: when((lap.beat + int(lamp.x * 20)) % 4 == 0),
    "backbox_ball": lambda lap, lamp: when((lap.beat + int(lamp.x * 20)) % 4 == 0),
}


# --- 3: a bar sweeps up, down, right and left

SWEEPS = (                    # along, from, to
    ("y", -0.1, 1.6, CYAN),
    ("y", 1.6, -0.1, HOT_PINK),
    ("x", -0.1, 1.1, ORANGE),
    ("x", 1.1, -0.1, PURPLE),
)


def sweeps(t, lamp):
    along, start, end, color = SWEEPS[min(int(t / 3), 3)]
    progress = 0.5 - 0.5 * cos(t % 3 / 3 * pi)           # easing in and out
    center = start + (end - start) * progress

    place = lamp.x if along == "x" else lamp.y
    bar = band(place, center, 0.12)
    if not lamp.in_color:
        return when(bar > 0.5)
    glow = band(place, center, 0.35) * 0.35
    return add(dim(color, bar), dim(VIOLET, glow))


# --- 4: rings spread from the middle of the playfield, a new one each second

RINGS = (CYAN, HOT_PINK, SUN, PURPLE, BLUE)


def shockwaves(t, lamp):
    distance = hypot(lamp.x - 0.5, (lamp.y - 0.45) * 1.4)
    if lamp.in_backbox:
        distance = 0.85 + (lamp.y - 1.0) * 0.6           # the rings get there last

    color, brightest = BLACK, 0.0
    for ring in range(max(0, int(t) - 2), int(t) + 1):
        bright = band(distance, (t - ring) * 0.7, 0.16)
        color = add(color, dim(RINGS[ring % len(RINGS)], bright))
        brightest = max(brightest, bright)
    return color if lamp.in_color else when(brightest > 0.5)


# --- 5: a spinning beacon, everything on, a strobe, and it fades away


def finale(t, lamp):
    for until, part in FINALE:
        if t < until:
            return part(t, lamp)
    return BLACK


def _beacon(t, lamp):
    angle = atan2(lamp.y - 0.5, lamp.x - 0.5) / (2 * pi)
    beam = max(0.0, 1 - (angle - t * 0.7) % 1.0 / 0.3)
    if lamp.in_color:
        return dim(gradient(NEON, angle + t * 0.3), 0.35 + 0.65 * beam)
    return when(beam > 0.5)


def _all_on(t, lamp):
    return gradient(SUNSET, lamp.x * 0.8) if lamp.in_color else ON


def _strobe(t, lamp):
    flash = int((t - 4) * 10) % 2 == 0
    if lamp.in_color:
        return HOT_PINK if flash else CYAN
    return when(flash)


def _fade(t, lamp):
    return dim(gradient((PINK, PURPLE, VIOLET), lamp.x), 6 - t) if lamp.in_color else BLACK


FINALE = (                    # until how many seconds in, and what's lit
    (3, _beacon),
    (4, _all_on),
    (5, _strobe),
    (6, _fade),
)


ACTS = (                      # how many seconds, and the act
    (6, start_lights),
    (12, race),
    (12, sweeps),
    (6, shockwaves),
    (6.5, finale),
)
