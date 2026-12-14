"""The match as a game ends. `rev_match` is what it looks and sounds like."""

from vukery.modes import Match

from .scenes import rev_match


class GrandPrixMatch(Match):
    match_seconds = 8.0       # `rev_match` settles at 5, then calls the names
    look = Match.Look(scene=rev_match)
