"""The end of ball bonus: what each line pays. `results_board` is what it looks and sounds like.

Laps pay for the whole game so far, every ball: they're the hard part. The rest is this ball's
(`multiballs` counts it)."""

from vukery.modes import Bonus, Entry


class GrandPrixBonus(Bonus):
    entries = (
        Entry("bonus_luxury", 10000, player_variable="luxury_lit"),
        Entry("bonus_laps", 5000, player_variable="lap_count"),
        Entry("bonus_multiballs", 10000, player_variable="multiballs_played"),
        Entry("bonus_supers", 30000, player_variable="multiballs_completed"),
    )
    skip_if_zero = True       # a ball that earned nothing goes straight to the next one
    display_seconds = 4
    hurry_up_seconds = 1      # with both flippers
    end_bonus_event = "results_board_done"
    look = Bonus.Look(scene=None)
