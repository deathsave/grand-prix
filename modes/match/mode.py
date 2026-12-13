"""The match as a game ends. `rev_match` is what it looks and sounds like."""

from vukery.modes import Match

from ..rev_match.mode import LASTS
from ..rev_match.scenes import rev_match


class GrandPrixMatch(Match):
    match_seconds = LASTS
    look = Match.Look(scene=rev_match)
