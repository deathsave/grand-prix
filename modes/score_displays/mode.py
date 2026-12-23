"""The score displays in the backbox: a player each.

Whoever's up has their score blinking until they score. A big award rolls up to the new total, like
an EM's reels, and the winner's score blinks as a game for more than one ends.

Other modes put things over the scores with `self.segment_display`: `attract_displays`,
`green_flag` (the start tree), `pure_evil` and `rev_match`. Whatever shows, this mode tells the
board: four MyPinballs displays on an Arduino, on the `score_displays` serial port.
"""

from dataclasses import dataclass

from vukery import Mode, on

from ..shared.score_displays import SCORE_DISPLAYS

OVER_THE_SCORE = {"score": 0, "roll": 1, "winner": 2}       # its own texts, lowest first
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
    is_game = False         # between games too

    def __init__(self, machine):
        super().__init__(machine)
        self.port = self.serial_port("score_displays")
        self.rolls = {}
        self.yet_to_score = 0         # the player up, until they do

    def mode_start(self):
        for display in SCORE_DISPLAYS.values():     # whatever the board had on
            number = self.machine.segment_displays[display].config.number
            self.port.write(f"3:{number}\n".encode())

    def show(self, number, text, key, is_flashing=False):
        priority = self.priority + OVER_THE_SCORE[key]
        display = self.machine.segment_displays[SCORE_DISPLAYS[number]]
        display.add_text(text, priority, key, is_flashing)

    def remove(self, key):
        for display in SCORE_DISPLAYS.values():
            self.machine.segment_displays[display].remove_text(key)

    # --- the board

    @on.event("segment_display_changed")
    def tell_the_board(self, display, number, text, flashing):
        """``1:`` shows, ``2:`` blinks, ``3:`` blanks.

        Blank digits are spaces: with anything else in front of a number, the board shows 0.
        """
        if not text.strip():
            self.port.write(f"3:{number}\n".encode())
            return

        digits = self.machine.segment_displays[display].digits
        self.port.write(f"{2 if flashing else 1}:{number}:{digits}\n".encode())

    # --- the scores

    @on.event("game_starting", "final_scores_ended", "service_mode_entered")
    def start_over(self):
        """The last game's scores stay up until the next starts, or attract or maintenance does
        (vukery's final scores keep attract off them for 10 seconds)."""
        self.yet_to_score = 0
        self.stop_rolling()
        self.remove("score")
        self.remove("winner")

    @on.event("game_started", "player_added")
    def update(self):
        game = self.machine.game
        for player in game.players if game else ():
            blinking = player.number == self.yet_to_score
            self.show(player.number, str(player.score), "score", blinking)

    @on.event("ball_started")
    def player_up(self):
        self.yet_to_score = self.machine.game.player.number
        self.update()

    @on.event("player_score")
    def score_changed(self, value, change, player_num):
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

    def roll(self, number):
        """Quick at first, then settling onto the total."""
        roll = self.rolls[number]
        roll.step += 1
        if roll.step == ROLL_STEPS:
            del self.rolls[number]
            self.machine.segment_displays[SCORE_DISPLAYS[number]].remove_text("roll")
            return

        done = 1 - (1 - roll.step / ROLL_STEPS) ** 2
        roll.now = int(roll.start + (roll.to - roll.start) * done) // 10 * 10     # scores end in 0
        self.show(number, str(roll.now), "roll")
        self.delay(f"roll{number}", ROLL_FOR / ROLL_STEPS, lambda: self.roll(number))

    def stop_rolling(self):
        for number in self.rolls:
            self.cancel_delay(f"roll{number}")
        self.rolls.clear()
        self.remove("roll")

    # --- the end of a game

    @on.event("game_ending", priority=1000)           # before the initials and the match
    def blink_winners(self):
        self.stop_rolling()
        players = self.machine.game.players
        if len(players) == 1:
            return

        best = max(player.score for player in players)
        for player in players:
            if player.score == best:
                self.show(player.number, str(best), "winner", is_flashing=True)
