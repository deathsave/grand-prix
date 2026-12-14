"""Holding both flippers for the tip about what's being played."""

import pytest
from playing import in_the_pit, racing
from vukery.testing import expect

from modes.shared.tips import tip_for


def _hold(game, seconds=5.5):
    game.switch("s_flipper1", state="active")
    game.switch("s_flipper2", state="active")
    game.advance(seconds)


def _let_go(game):
    game.switch("s_flipper1", state="inactive")
    game.switch("s_flipper2", state="inactive")


def describe_holding_both_flippers():
    def it_shows_the_tip_with_a_callout(game):
        in_the_pit(game)
        _hold(game)
        expect(game.scene()).to_equal("tip_in_play")
        expect(game.screen()).to_contain("Get Under Green")
        expect(game).to_have_played("tip_callout", times=1)

    def it_takes_five_seconds(game):
        in_the_pit(game)
        _hold(game, seconds=4.5)
        expect(game.scene()).to_equal("pit")
        _let_go(game)
        game.advance(2)
        expect(game.scene()).to_equal("pit")
        expect(game).not_to_have_played("tip_callout")

    def it_takes_both(game):
        in_the_pit(game)
        game.switch("s_flipper2", state="active")
        game.advance(8)
        expect(game.scene()).to_equal("pit")

    def it_slides_in_from_the_right_and_back_out(game):
        in_the_pit(game)
        _hold(game, seconds=5.1)
        pit, tip = game.display.pages("apron")
        expect(pit.dx).to_be_less_than(0)
        expect(tip.dx).to_be_greater_than(0)

        game.advance(1)
        game.switch("s_flipper1", state="inactive")        # either one
        game.advance(0.1)
        expect(game.scene()).to_equal("pit")
        tip, pit = game.display.pages("apron")
        expect(tip.dx).to_be_greater_than(0)
        expect(pit.dx).to_be_less_than(0)

    def it_shows_what_to_do_in_the_mode_thats_on_top(game):
        racing(game)
        _hold(game)
        expect(game.screen()).to_contain("The Racing Gods")
        _let_go(game)
        game.post("pure_evil_enters")
        game.advance(1)
        _hold(game)
        expect(game.scene()).to_equal("evil_tip_in_play")

    def it_goes_away_with_the_ball(game):
        in_the_pit(game)
        _hold(game)
        game.post("ball_will_end")
        game.drain()
        expect(game.scene()).not_to_equal("tip_in_play")


@pytest.mark.parametrize(
    "mode",
    [
        "pit",
        "green_flag",
        "under_red",
        "backfire_hurry_up",
        "backfire",
        "grooveline",
        "luxury",
        "grand_prix",
        "red_line",
        "pure_evil",
    ],
)
def it_has_a_tip_for_every_mode(game, mode):
    expect(game.mode(mode).name).to_equal(mode)
    expect(tip_for(mode)).not_to_be_none()
