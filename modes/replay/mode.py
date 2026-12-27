"""Replay: beat the replay score for an extra ball (or a free game, off free play), once a game.

vukery's replay, following the scores: a game with a replay makes it 1.5x the best score that
earned one, and 50 games in a row without one halve it. It stays through a restart.
"""

from vukery.modes import Replay

from .scenes import replay
from .shows import replay_chimes


class GrandPrixReplay(Replay):
    priority = 5000               # over the multiballs' scenes
    starting_score = 500_000        # where it starts
    adjust = Replay.Growth(by=1.5, halved_after=50)
    never_below = 150_000
    rounded_to = 10_000
    award_seconds = 3
    look = Replay.Look(
        scene=replay,
        show=replay_chimes,       # the chimes and the callout
        extra_ball="Extra ball",  # {replay.award}
        credit="Free game",
    )
