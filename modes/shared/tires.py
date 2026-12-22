"""Hards or softs: the tires the driver's on (`tire_change`), as the apron says them."""

from .theme import HARDS, SOFTS

NAMES = ("Hards", "Softs")    # by is_on_softs
COLORS = (HARDS, SOFTS)


def compound(is_on_softs):
    """What a mode publishes for its scenes: ``tires`` and ``tires_color``."""
    return {"tires": NAMES[is_on_softs], "tires_color": COLORS[is_on_softs]}
