"""The player's progress, as counts kept in player variables: `player.luxury_chain` and so on.

Any mode may step a chain: the skill shots earn a Luxury step from the pit, say. A full one stays
full until something empties it.
"""

FULL = {
    "grooveline": 10,         # laps, across balls: Grooveline Multiball
    "luxury": 10,             # the whole game: Lap of Luxury, and the end of ball bonus
    "grand": 5,               # G-R-A-N-D: the Pot Hole's lock, and the outlane save
    "prix": 4,                # P-R-I-X: the Oil Slick's lock
    "awareness": 4,           # PRIX again, going out: the extra ball
}


def count(player, chain):
    return player.get(f"{chain}_chain", 0)


def is_full(player, chain):
    return count(player, chain) >= FULL[chain]


def step(player, chain):
    """One more, up to full. True if this one filled it."""
    if is_full(player, chain):
        return False
    setattr(player, f"{chain}_chain", count(player, chain) + 1)
    return is_full(player, chain)


def empty(player, chain):
    setattr(player, f"{chain}_chain", 0)
