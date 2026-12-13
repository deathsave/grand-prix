"""Replay: beat the replay score for an extra ball (or a credit, off free play), once a game each.

The replay score sets itself. A game with a replay makes it 1.5x the best score that earned one, and
50 games in a row without one halve it. It stays through a restart.
"""

from typing import Any

from vukery import Mode, on

from .scenes import replay
from .shows import replay_chimes

STARTS_AT = 500000
NEVER_BELOW = 150000
ROUNDED_TO = 10000
RAISED_BY = 1.5
HALVED_AFTER = 50             # games
SHOWN_FOR = 3
SCORE, WITHOUT = "replay_score", "replay_games_without"           # saved on the machine


class Replay(Mode):
    priority = 5000
    start_on = "game_started"
    stop_on_ball_end = False
    scenes = (replay,)

    player_vars = {"has_replay": 0}

    @property
    def replay_score(self) -> int:
        return int(self.machine.variables.get(SCORE) or STARTS_AT)

    @on.event("player_score")
    def scored(self, value: int, player_num: int, **_: Any) -> None:
        player = self.machine.game.players[player_num - 1]
        if player.has_replay or value < self.replay_score:
            return
        player.has_replay = 1

        free_play = bool(self.machine.settings.get("free_play"))
        if free_play:
            player.extra_balls += 1
        self.post(
            "replay_awarded",
            player_num=player_num,
            score=self.replay_score,
            award="extra_ball" if free_play else "credit",
        )
        self.celebrate()

    def celebrate(self) -> None:
        self.play_sound("replay")
        self.play_show(replay_chimes, loops=0)
        self.show_scene(replay)
        self.delay("scene", SHOWN_FOR, lambda: self.remove_scene(replay))

    @on.event("game_will_end")
    def set_next(self, **_: Any) -> None:
        self.remove_scene(replay)                 # the high scores are next
        replayed = [player.score for player in self.machine.game.players if player.has_replay]
        without = 0 if replayed else int(self.machine.variables.get(WITHOUT) or 0) + 1

        if replayed:
            self.save_score(max(replayed) * RAISED_BY)
        elif without >= HALVED_AFTER:
            self.save_score(self.replay_score / 2)
            without = 0
        self.machine.variables.set(WITHOUT, without, persist=True)

    def save_score(self, score: float) -> None:
        rounded = round(score / ROUNDED_TO) * ROUNDED_TO
        self.machine.variables.set(SCORE, max(NEVER_BELOW, rounded), persist=True)
