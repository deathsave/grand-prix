"""The bonus, as a race's results board: a line for each thing that paid, its points counting up,
then the total. The Luxury inserts go out one a second to the chimes, as the 1976 game's bonus did,
and the bonus isn't over until the last one's out.
"""

from typing import Any

from vukery import Mode, on

from .scenes import results_board
from .shows import luxury_countdown

ROWS = 4
TOTAL_FOR = 4
TOTAL_FOR_IN_A_HURRY = 1      # with both flippers
COUNT_STEPS = 12
COUNT_EVERY = 0.04


class ResultsBoard(Mode):
    priority = 600
    start_on = "bonus_start"
    stop_on = "mode_bonus_stopped"
    stop_on_ball_end = False  # it runs once the ball's modes have stopped
    scenes = (results_board,)

    def mode_start(self, **_: Any) -> None:
        self.rows = 0
        self.totaled = False
        self.in_a_hurry = False
        self.last_insert_at = self.machine.now()
        self.show_scene(results_board)
        self.play_sound("pit_ambience", volume=0.6, loops=-1)
        self.play_sound("bonus")

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("pit_ambience")
        blank = {f"label{row}": "" for row in range(1, ROWS + 1)}
        blank |= {f"points{row}": "" for row in range(1, ROWS + 1)}
        self.publish(total_label="", total="", **blank)

    @on.event("bonus_luxury")
    def luxury(self, score: int, hits: int, **_: Any) -> None:
        self.add_row("Luxury", score, hits)
        self.play_show(luxury_countdown(hits), loops=0)
        self.last_insert_at = self.machine.now() + hits      # one a second

    @on.event("bonus_laps")
    def laps(self, score: int, hits: int, **_: Any) -> None:
        self.add_row("Laps", score, hits)
        self.play_sound("bonus_laps")

    @on.event("bonus_multiballs")
    def multiballs(self, score: int, hits: int, **_: Any) -> None:
        self.add_row("Multiballs", score, hits)

    @on.event("bonus_supers")
    def supers(self, score: int, hits: int, **_: Any) -> None:
        self.add_row("Super Jackpots", score, hits)

    @on.event("bonus_total")
    def total(self, score: int, **_: Any) -> None:
        self.publish(total_label="Total")
        self.count_up("total", score)
        self.play_sound("start")
        self.totaled = True

        left = self.last_insert_at - self.machine.now()
        seconds = TOTAL_FOR_IN_A_HURRY if self.in_a_hurry else max(TOTAL_FOR, left)
        self.delay("done", seconds, self.done)

    @on.event("flipper_cancel")
    def hurry_up(self, **_: Any) -> None:
        self.in_a_hurry = True
        self.stop_show(luxury_countdown)
        if self.totaled:
            self.cancel_delay("done")
            self.done()

    def done(self) -> None:
        self.post("results_board_done")                  # the bonus ends on it

    def add_row(self, label: str, score: int, hits: int) -> None:
        self.rows += 1
        self.publish(**{f"label{self.rows}": f"{label}  x{hits}"})
        self.count_up(f"points{self.rows}", score)

    def count_up(self, name: str, score: int, step: int = 1) -> None:
        self.publish(**{name: f"{score * step // COUNT_STEPS:,}"})
        if step < COUNT_STEPS:
            self.delay(name, COUNT_EVERY, lambda: self.count_up(name, score, step + 1))
