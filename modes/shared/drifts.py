"""How a jackpot's picture drifts (assets/shaders/drift.frag): which of its points is in the middle
of the display, and how far it may turn and zoom, at random, without an edge of it showing (it
starts 15% bigger) or its words leaving the display. The multiball picks (`GrandPrixMultiball`)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Drift:
    picture: str
    toward: tuple       # its point in the middle of the display, in fractions from its bottom left
    turns: tuple        # tenths of a degree, either way: the least and the most
    zooms_by: int       # percent more, at most


# its words reach its right edge, so it can hardly move: the "!" loses a few pixels at most
JACKPOT = Drift("jackpot", toward=(444 / 800, 220 / 480), turns=(10, 15), zooms_by=0)
SUPER_JACKPOT = Drift("super-jackpot", toward=(438 / 800, 252 / 480), turns=(10, 25), zooms_by=2)
