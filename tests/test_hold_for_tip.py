"""Holding the right flipper for the tip about what's being played, and the hint that says so."""

import pytest
from playing import in_the_pit, racing
from vukery.testing import expect

from modes.shared.tips import LONGEST, TIPS, UNDER_RED, tip_for


def _hold(game, seconds=3.5):
    game.switch("s_flipper2", state="active")      # the right flipper
    game.advance(seconds)


def _let_go(game):
    game.switch("s_flipper2", state="inactive")


def _scenes(game):
    """The display's pages, without the hint over them."""
    return [page for page in game.display.pages("apron") if page.background is not None]


def describe_holding_the_right_flipper():
    def it_shows_the_tip_with_a_callout(game):
        in_the_pit(game)
        _hold(game)
        expect(game.scene()).to_equal("tip_in_play")
        expect(game.screen()).to_contain("Get Under Green")
        expect(game).to_have_played("tip_callout", times=1)

    def it_tells_the_pit_about_the_tires(game):
        in_the_pit(game)
        _hold(game)
        tires = "Tires target, then hold both flippers 1 second: hards or softs"
        expect(game.screen()).to_contain(tires)

    def it_tells_how_to_beat_the_mode_its_in(game):
        racing(game)
        _hold(game)
        screen = game.screen()
        expect(screen).to_contain("Laps light Grooveline on the left and Luxury on the right")
        between_games = "light the multiballs, and every 3rd lap the Racing Gods decide"
        expect(screen).not_to_contain(between_games)

    def it_takes_three_seconds(game):
        in_the_pit(game)
        _hold(game, seconds=2.5)
        expect(game.scene()).to_equal("pit")
        _let_go(game)
        game.advance(2)
        expect(game.scene()).to_equal("pit")
        expect(game).not_to_have_played("tip_callout")

    def it_takes_the_right_one(game):
        in_the_pit(game)
        game.switch("s_flipper1", state="active")
        game.advance(8)
        expect(game.scene()).to_equal("pit")

    def it_slides_in_from_the_right_and_back_out(game):
        in_the_pit(game)
        _hold(game, seconds=3.1)
        pit, tip = _scenes(game)
        expect(pit.dx).to_be_less_than(0)
        expect(tip.dx).to_be_greater_than(0)

        game.advance(1)
        _let_go(game)
        game.advance(0.1)
        expect(game.scene()).to_equal("pit")
        tip, pit = _scenes(game)
        expect(tip.dx).to_be_greater_than(0)
        expect(pit.dx).to_be_less_than(0)

    def it_shows_what_to_do_in_the_mode_thats_on_top(game):
        racing(game)
        _hold(game)
        expect(game.screen()).to_contain("Under Green")
        locks = "Left target 5x lights GRAND, right 4x PRIX: lock their holes"
        expect(game.screen()).to_contain(locks)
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


def describe_the_hint():
    def it_is_in_the_top_right_corner_in_a_game(game):
        in_the_pit(game)
        expect(game.overlays("apron")).to_equal(["tip_hint"])
        expect(game.screen()).to_contain("Hold right flipper for mode tips.")

        corner = next(d for d in game.display.draws("apron") if getattr(d, "radius", 0))
        expect(corner.x + corner.width).to_be_close_to(1, within=0.001)
        expect(corner.y + corner.height).to_be_close_to(1, within=0.001)
        expect(corner.corners).to_equal(("bottom_left",))

    def it_stays_over_the_race(game):
        racing(game)
        expect(game.scene()).not_to_equal("pit")
        expect(game.overlays("apron")).to_equal(["tip_hint"])

    def it_steps_aside_for_the_tip(game):
        in_the_pit(game)
        _hold(game)
        expect(game.overlays("apron")).to_equal([])
        _let_go(game)
        expect(game.overlays("apron")).to_equal(["tip_hint"])

    def it_steps_aside_for_the_tire_question(game):
        in_the_pit(game)
        game.switch("s_pit_tires")
        expect(game.overlays("apron")).not_to_contain("tip_hint")
        game.advance(5.1)
        expect(game.overlays("apron")).to_equal(["tip_hint"])

    def it_isnt_there_between_games(game):
        expect(game.overlays("apron")).to_equal([])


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


def it_fits_every_line_across_the_apron(game):
    lines = [line for tip in (*TIPS, UNDER_RED) for line in (*tip.about, *tip.playing)]
    expect([line for line in lines if len(line) > LONGEST]).to_equal([])
