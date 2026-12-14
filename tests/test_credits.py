"""Quarters, and what they buy."""

import pytest
from vukery.testing import expect


@pytest.fixture
def game(game):
    """On route: credit play."""
    game.machine.settings.set("free_play", 0)
    game.advance()
    return game


def _credits(game):
    return game.machine.variables.get("credits_string")


def describe_credits():
    def it_takes_50_cents_a_game(game):
        game.switch("s_credit")
        game.switch("s_start")
        expect(game.game).to_be_none()
        expect(game.screen()).to_contain("Insert Coins")

        game.switch("s_credit")
        expect(game.screen()).to_equal(["Credits", "1", "50c a game, 3 for $1", "Press Start"])
        game.switch("s_start")
        expect(game.game).not_to_be_none()
        expect(_credits(game)).to_equal("CREDITS 0")

    def it_gives_3_for_a_dollar(game):
        game.switch("s_credit", times=4)
        expect(_credits(game)).to_equal("CREDITS 3")

    def it_holds_30_at_most(game):
        game.switch("s_credit", times=44)
        expect(_credits(game)).to_equal("CREDITS 30")

    def it_says_how_many_under_the_high_scores(game):
        game.switch("s_credit", times=3)
        game.advance(13)
        expect(game.scene()).to_equal("splash")
        expect(game.screen()).to_contain("CREDITS 1 1/2")

    def it_gives_a_free_game_for_a_replay(game):
        game.switch("s_credit", times=2)
        game.start_game()
        game.player.score = 500000
        game.advance()
        expect(game.screen()).to_contain("Free game")
        expect(_credits(game)).to_equal("CREDITS 1")

    def it_gives_a_free_game_for_a_match(game):
        game.switch("s_credit", times=2)
        game.start_game()
        game.random(True, 0)               # a match, on 00
        game.game.end_game()
        game.advance(60)
        expect(game.game).to_be_none()
        expect(_credits(game)).to_equal("CREDITS 1")
