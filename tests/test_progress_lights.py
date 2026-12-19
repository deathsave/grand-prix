"""The progress lights: how far the game's Luxury has got, on a spinner hit."""

from playing import in_the_pit
from vukery.testing import expect


def _lit(game):
    """The Luxury inserts that are on, by number."""
    colors = {number: game.lights(f"l_bonus{number:02}").current_color() for number in range(1, 11)}
    return [number for number, color in colors.items() if any(color)]


def describe_a_spinner_hit():
    def it_runs_up_the_luxury_inserts_lit_then_flashes_them(game):
        in_the_pit(game)
        game.player.luxury_chain = 3
        game.switch("s_spinner")
        expect(_lit(game)).to_equal([1])
        game.advance(0.07)
        expect(_lit(game)).to_equal([1, 2])
        game.advance(0.07)
        expect(_lit(game)).to_equal([1, 2, 3])
        game.advance(0.07)
        expect(_lit(game)).to_equal([])                # the flashes
        game.advance(0.6)
        expect(_lit(game)).to_equal([1, 2, 3])         # back to how far it's got

    def it_runs_once_a_shot(game):
        in_the_pit(game)
        game.player.luxury_chain = 3
        game.switch("s_spinner")
        game.advance(0.07)
        game.switch("s_spinner", times=4)           # the spinner spins on (a 6th lights Luxury)
        expect(_lit(game)).to_equal([1, 2])

    def it_runs_again_on_the_next_shot(game):
        in_the_pit(game)
        game.player.luxury_chain = 2
        game.switch("s_spinner")
        game.advance(2)
        game.switch("s_spinner")
        expect(_lit(game)).to_equal([1])

    def it_shows_nothing_with_none_lit(game):
        in_the_pit(game)
        game.switch("s_spinner")
        expect(_lit(game)).to_equal([])
