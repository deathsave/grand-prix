"""The player's progress, as counts kept in player variables (MPF's counters).

Any mode may step a chain: the skill shots earn a Luxury step from the pit, say. A full one stays
full until something empties it.
"""

from typing import Any

FULL = {
    "grooveline": 10,         # laps, across balls: Grooveline Multiball
    "luxury": 10,             # the whole game: Lap of Luxury, and the end of ball bonus
    "grand": 5,               # G-R-A-N-D: the Pot Hole's lock, and the outlane save
    "prix": 4,                # P-R-I-X: the Oil Slick's lock
    "awareness": 4,           # PRIX again, going out: the extra ball
}


def count(player: Any, chain: str) -> int:
    return player.get(f"{chain}_counter_count", 0)


def is_full(player: Any, chain: str) -> bool:
    return count(player, chain) >= FULL[chain]


def step(player: Any, chain: str) -> bool:
    """One more, up to full. True if this one filled it."""
    if is_full(player, chain):
        return False
    setattr(player, f"{chain}_counter_count", count(player, chain) + 1)
    return is_full(player, chain)


def empty(player: Any, chain: str) -> None:
    setattr(player, f"{chain}_counter_count", 0)
