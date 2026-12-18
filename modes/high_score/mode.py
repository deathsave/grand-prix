"""The high scores: the Grand Champion and three places, the most laps, the most shifts in Red
Line, and the fastest lap (`lap_record`)."""

from vukery.modes import HighScore

from .scenes import driver_award, driver_initials


class GrandPrixHighScore(HighScore):
    categories = {
        "score": ["Grand Champion", "1st Place", "2nd Place", "3rd Place"],
        "lap_count": ["Laps Champ"],
        "shift_count": ["Shift Champ"],
        "best_lap": ["Lap Record"],          # milliseconds: the lowest wins
    }
    reverse_sort = {"best_lap"}
    formats = {"best_lap": lambda ms: f"{ms / 1000:.1f} s"}
    # about a game with a multiball or two: one jackpot doesn't win it. Nobody's the Laps or the
    # Shift Champ, or has the Lap Record, until someone is
    defaults = {
        "score": [("DS", 1000000), ("GRA", 650000), ("NDP", 350000), ("RIX", 150000)],
    }
    enter_initials_seconds = 90
    award_seconds = 5
    look = HighScore.Look(enter_initials=driver_initials, award=driver_award)
