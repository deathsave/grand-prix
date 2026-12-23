"""Hards or softs: a hit of the tires target in the pit asks, and holding both flippers answers."""

from playing import in_the_pit, lap, racing
from vukery.testing import expect


def _hold(game, seconds=1.1):
    game.switch("s_flipper1", state="active")
    game.switch("s_flipper2", state="active")
    game.advance(seconds)


def _let_go(game):
    game.switch("s_flipper1", state="inactive")
    game.switch("s_flipper2", state="inactive")


def _on_softs(game):
    in_the_pit(game)
    game.switch("s_pit_tires")
    _hold(game)
    _let_go(game)


def describe_the_question():
    def it_comes_with_a_tires_hit_in_the_pit(game):
        in_the_pit(game)
        game.switch("s_pit_tires")
        expect(game.mode("tire_change")).to_be_running()
        expect(game.scene()).to_equal("tire_question")
        expect(game.screen()).to_contain("for Softs")

    def it_asks_out_loud(game):
        in_the_pit(game)
        game.switch("s_pit_tires")
        expect(game).to_be_playing("switch_to_softs")

    def it_goes_after_5_seconds(game):
        in_the_pit(game)
        game.switch("s_pit_tires")
        game.advance(5.1)
        expect(game.mode("tire_change")).to_be_stopped()
        expect(game.player.is_on_softs).to_equal(0)

    def it_isnt_asked_under_green(game):
        racing(game)
        game.switch("s_pit_tires")
        expect(game.mode("tire_change")).to_be_stopped()


def describe_the_answer():
    def it_changes_tires_on_a_one_second_hold(game):
        _on_softs(game)
        expect(game.player.is_on_softs).to_equal(1)
        expect(game.scene()).to_equal("tires_on")
        expect(game.screen()).to_contain("Softs on!")
        expect(game).to_have_played("pit_tires")

    def it_says_once_theyre_installed(game):
        _on_softs(game)
        expect(game).to_be_playing("pit_tires")
        expect(game).not_to_have_played("softs_installed")
        game.advance(1.6)                         # the air guns are done
        expect(game).to_have_played("softs_installed")

    def it_stops_asking_once_theyre_changed(game):
        _on_softs(game)
        expect(game).not_to_be_playing("switch_to_softs")

    def it_needs_the_whole_second(game):
        in_the_pit(game)
        game.switch("s_pit_tires")
        _hold(game, seconds=0.8)
        _let_go(game)
        game.advance(1)
        expect(game.player.is_on_softs).to_equal(0)

    def it_doesnt_bring_up_the_tip(game):
        in_the_pit(game)
        game.switch("s_pit_tires")
        _hold(game, seconds=6)
        expect(game.scene()).not_to_equal("tip_in_play")

    def it_asks_about_hards_on_softs(game):
        _on_softs(game)
        game.advance(3)
        game.switch("s_pit_tires")
        expect(game).to_be_playing("switch_to_hards")
        _hold(game)
        game.advance(1.6)
        expect(game).to_have_played("hards_installed")

    def it_changes_back(game):
        _on_softs(game)
        game.advance(3)
        game.switch("s_pit_tires")
        expect(game.screen()).to_contain("for Hards")
        _hold(game)
        expect(game.player.is_on_softs).to_equal(0)

    def it_shows_hards_in_green_and_softs_in_purple(game):
        in_the_pit(game)
        expect(game.display.values["pit_gauges"]["tires"]).to_equal("Hards")
        expect(game.display.values["pit_gauges"]["tires_color"]).to_equal("50f02c")
        game.switch("s_pit_tires")
        _hold(game)
        expect(game.display.values["pit_gauges"]["tires"]).to_equal("Softs")
        expect(game.display.values["pit_gauges"]["tires_color"]).to_equal("ca63f1")
        expect(game.screen()).to_contain("Softs on!")

    def it_keeps_them_to_the_next_ball(game):
        _on_softs(game)
        game.drain(is_saved=False)
        game.settle()
        expect(game.player.is_on_softs).to_equal(1)


def describe_softs():
    def it_pays_a_lap_twice(game):
        _on_softs(game)
        game.switch("s_pit_fuel")
        game.advance(7)
        before = game.player.score
        lap(game)
        expect(game.player.score - before).to_equal(50 + 500 + 50 + 50000)

    def it_brings_the_racing_gods_every_2nd_time_around(game):
        _on_softs(game)
        game.switch("s_pit_fuel")
        game.advance(7)
        lap(game)
        expect(game).not_to_have_posted("green_flag_smooth_sailing")
        game.machine.random.choice = lambda options: "green_flag_smooth_sailing"
        lap(game)
        expect(game).to_have_posted("green_flag_smooth_sailing")


def describe_hards():
    def it_brings_them_every_3rd_time_around(game):
        racing(game)
        game.machine.random.choice = lambda options: "green_flag_smooth_sailing"
        lap(game)
        lap(game)
        expect(game).not_to_have_posted("green_flag_smooth_sailing")
        lap(game)
        expect(game).to_have_posted("green_flag_smooth_sailing")
