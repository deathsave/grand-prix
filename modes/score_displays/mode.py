"""The score displays in the backbox: a player each.

Whoever's up has their score blinking until they score. A big award rolls up to the new total, like
an EM's reels, and the winner's score blinks as a game for more than one ends.

Other modes put things over the scores with `show`: `attract_displays`, `green_flag` (the start
tree), `pure_evil` and `rev_match`.
"""

from dataclasses import dataclass
from typing import Any

from vukery import Mode, on

from .display import ScoreDisplay

NUMBERS = (1, 2, 3, 4)
ROLLS_FROM = 20000            # points: skill shots, jackpots, a big bonus
ROLL_STEPS = 8
ROLL_FOR = 0.6


@dataclass
class Roll:
    """A score on its way up."""

    start: int
    to: int
    now: int
    step: int = 0


class ScoreDisplays(Mode):
    priority = 50
    start_on = "reset_complete"
    game_mode = False         # between games too
    stop_on_ball_end = False

    def __init__(self, machine: Any) -> None:
        super().__init__(machine)
        port = self.serial_port("score_displays")
        self.displays = {number: ScoreDisplay(port, number) for number in NUMBERS}
        self.rolls: dict[int, Roll] = {}
        self.yet_to_score = 0         # the player up, until they do

    def mode_start(self, **_: Any) -> None:
        for display in self.displays.values():
            display.start()

    # --- for the other modes

    def show(self, layer: str, text: str, *, on: Any = NUMBERS, blinking: bool = False) -> None:
        """Put digits on displays, all four unless `on` says which. See `display.py`'s layers."""
        for number in on:
            self.displays[number].show(layer, text, blinking)

    def remove(self, layer: str) -> None:
        for display in self.displays.values():
            display.remove(layer)

    # --- the scores

    @on.event("game_starting")
    @on.event("game_ended")
    def start_over(self, **_: Any) -> None:
        self.yet_to_score = 0
        self.stop_rolling()
        for display in self.displays.values():
            display.clear()

    @on.event("game_started")
    @on.event("player_added")
    def update(self, **_: Any) -> None:
        game = self.machine.game
        for player in game.players if game else ():
            blinking = player.number == self.yet_to_score
            self.displays[player.number].show("score", str(player.score), blinking)

    @on.event("ball_started")
    def player_up(self, **_: Any) -> None:
        self.yet_to_score = self.machine.game.player.number
        self.update()

    @on.event("player_score")
    def score_changed(self, value: int, change: int, player_num: int, **_: Any) -> None:
        if player_num == self.yet_to_score:
            self.yet_to_score = 0
        self.update()

        rolling = self.rolls.get(player_num)
        if change >= ROLLS_FROM:
            start = rolling.now if rolling else value - change
            self.rolls[player_num] = Roll(start=start, to=value, now=start)
            self.roll(player_num)
        elif rolling:
            rolling.to = value

    def roll(self, number: int) -> None:
        """Quick at first, then settling onto the total."""
        roll = self.rolls[number]
        roll.step += 1
        if roll.step == ROLL_STEPS:
            del self.rolls[number]
            self.displays[number].remove("roll")
            return

        done = 1 - (1 - roll.step / ROLL_STEPS) ** 2
        roll.now = int(roll.start + (roll.to - roll.start) * done) // 10 * 10     # scores end in 0
        self.displays[number].show("roll", str(roll.now))
        self.delay(f"roll{number}", ROLL_FOR / ROLL_STEPS, lambda: self.roll(number))

    def stop_rolling(self) -> None:
        for number in self.rolls:
            self.cancel_delay(f"roll{number}")
        self.rolls.clear()
        self.remove("roll")

    # --- the end of a game

    @on.event("game_ending", priority=1000)           # before the initials and the match
    def blink_winners(self, **_: Any) -> None:
        self.stop_rolling()
        players = self.machine.game.players
        if len(players) == 1:
            return

        best = max(player.score for player in players)
        for player in players:
            if player.score == best:
                self.show("winner", str(best), on=[player.number], blinking=True)
