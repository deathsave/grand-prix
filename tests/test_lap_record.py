"""The Lap Record: each player's fastest lap, and a scene for a lap that beats the record."""

from playing import arrived, lap, racing
from vukery.testing import expect


def _record(game, who, milliseconds):
    game.machine.modes["high_score"].tables["best_lap"] = [(who, milliseconds)]


def describe_a_players_best_lap():
    def it_keeps_the_fastest(game):
        racing(game)
        lap(game, seconds=12)
        lap(game, seconds=9)
        lap(game, seconds=20)
        expect(game.player.best_lap).to_equal(9000)

    def it_starts_at_none(game):
        racing(game)
        expect(game.player.best_lap).to_equal(0)


def describe_beating_the_record():
    def it_shows_the_new_time_and_whose_record_fell(game):
        _record(game, "RIX", 9000)
        racing(game)
        lap(game, seconds=8)
        arrived(game)
        expect(game.scene()).to_equal("lap_record")
        expect(game.screen()).to_contain("8.0 s")
        expect(game.screen()).to_contain("beat RIX 9.0 s")
        expect(game).to_have_posted("lap_record_broken")
        expect(game).to_have_played("fly_by")

    def it_doesnt_for_a_slower_lap(game):
        _record(game, "RIX", 9000)
        racing(game)
        lap(game, seconds=9.5)
        expect(game).not_to_have_posted("lap_record_broken")

    def it_raises_the_bar_as_the_game_goes(game):
        _record(game, "RIX", 9000)
        racing(game)
        game.random("green_flag_smooth_sailing")    # a Red Flag would stop the race at lap 3
        lap(game, seconds=8)
        game.advance(4)
        lap(game, seconds=8.5)                    # faster than RIX, not than the lap before
        expect(game.scene()).not_to_equal("lap_record")
        lap(game, seconds=7)
        arrived(game)
        expect(game.screen()).to_contain("beat Juan 8.0 s")

    def it_has_nothing_to_beat_on_an_empty_table(game):
        racing(game)
        lap(game, seconds=5)
        expect(game).not_to_have_posted("lap_record_broken")
