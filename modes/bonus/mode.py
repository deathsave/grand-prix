"""The end of ball bonus, as a race's results board: a line for each thing that paid, its points
counting up, then the total, over a picture without words, picked at random. The Luxury inserts
go out one a second to the chimes, as the 1976 game's bonus did, and the bonus isn't over until
the last one's out.

Laps pay for the whole game so far, every ball: they're the hard part. The rest is this ball's
(`multiballs` counts it)."""

from vukery.modes import Bonus, Entry

from ..shared.backgrounds import WORDLESS
from .scenes import results_board
from .shows import luxury_countdown

ROWS = 4
TOTAL_FOR = 4
TOTAL_FOR_IN_A_HURRY = 1      # with both flippers
COUNT_FOR = 0.48              # seconds a row's points count up
COUNT_EVERY = 0.04
PIT_AMBIENCE = 3              # times as loud as in the pit


class GrandPrixBonus(Bonus):
    entries = (
        Entry("bonus_luxury", 10000, player_variable="luxury_lit", label="Luxury"),
        Entry("bonus_laps", 5000, player_variable="lap_count", label="Laps"),
        Entry("bonus_multiballs", 10000, player_variable="multiballs_played", label="Multiballs"),
        Entry(
            "bonus_supers",
            30000,
            player_variable="multiballs_completed",
            label="Super Jackpots",
        ),
    )
    is_skipped_if_zero = True       # a ball that earned nothing goes straight to the next one
    display_seconds = 4
    hurry_up_seconds = 1      # with both flippers
    end_event = "bonus_board_done"   # the board says when it's over: see total()
    look = Bonus.Look(scene=results_board)

    # vukery's steps (super() does the paying), each with the board's look

    def begin(self):
        self.publish(picture=self.machine.random.choice(WORDLESS))     # before the board's up
        super().begin()
        self.rows = 0
        self.totaled = False
        self.in_a_hurry = False
        self.last_insert_at = self.machine.now()

        self.play_sound("pit_ambience", volume=PIT_AMBIENCE, loops=-1)
        self.play_sound("bonus")

    def count(self, entry, score, hits):
        super().count(entry, score, hits)
        self.add_row(entry.label, score, hits)

        match entry.event:
            case "bonus_luxury":
                self.play_show(luxury_countdown(hits), loops=0)
                self.last_insert_at = self.machine.now() + hits      # one a second
            case "bonus_laps":
                self.play_sound("bonus_laps")

    def total(self):
        super().total()
        self.publish(total_label="Total")
        self.count_up("total_points", self.running_total)
        self.play_sound("start")
        self.totaled = True

        left = self.last_insert_at - self.machine.now()
        seconds = TOTAL_FOR_IN_A_HURRY if self.in_a_hurry else max(TOTAL_FOR, left)
        self.delay("done", seconds, self.done)

    def hurry_up(self):
        super().hurry_up()
        self.in_a_hurry = True
        self.stop_show(luxury_countdown)
        if self.totaled:
            self.cancel_delay("done")
            self.done()

    def mode_stop(self):
        super().mode_stop()

        blank = {f"label{row}": "" for row in range(1, ROWS + 1)}
        blank |= {f"points{row}": "" for row in range(1, ROWS + 1)}
        self.publish(total_label="", total_points="", **blank)

    # the board

    def done(self):
        self.post("bonus_board_done")                   # the bonus ends on it

    def add_row(self, label, score, hits):
        self.rows += 1
        self.publish(**{f"label{self.rows}": f"{label}  x{hits}"})
        self.count_up(f"points{self.rows}", score)

    def count_up(self, name, score):
        self.count_from(name, 0, to=score, seconds=COUNT_FOR, every=COUNT_EVERY, step=1)
