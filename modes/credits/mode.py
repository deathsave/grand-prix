"""Quarters: 50 cents a game, 3 for a dollar. It's on free play until the operator changes it."""

from vukery.modes import Coin, Credits, Moment

from .scenes import credits_added, credits_needed


class GrandPrixCredits(Credits):
    coins = (Coin("s_credit", 0.25, label="Quarters"),)
    pricing = {"50c a game, 3 for $1": ((0.50, 1), (1, 3))}
    max_credits = 30
    look = Credits.Look(
        added=Moment(credits_added, 5),
        needed=Moment(credits_needed, 3),
    )
