"""Grand Prix '86: the rules migrated so far.

Specs are RSpec-style: describe_ blocks group them, it_ functions are the specs. Run them with
`uv run vuk you`. Comments name the MPF test a spec comes from.
"""

from pathlib import Path

import pytest
from vukery.testing import GameRig, expect

GAME = Path(__file__).parents[1]
AQUA = (1, 255, 242)
CYAN = (0, 233, 255)


@pytest.fixture
def game():
    rig = GameRig(GAME)
    yield rig
    rig.stop()


def _in_lane(game, players=1):
    """Start a game, and wait for ball 1 to settle in the shooter lane."""
    game.start_game(players=players)
    game.settle()


def _plunge(game):
    game.switch("s_shooter_lane", state="inactive")
    game.advance(0.1)


def _racing_out(game):
    _in_lane(game)
    _plunge(game)


def _lose_ball(game):
    game.machine.ball_saves["ball_start"].disable()
    game.drain()


def _gate(game):
    return game.machine.coils["c_loop_gate"].enabled


def _playing(game):
    """The loops still going (game.sounds() lists every sound ever played)."""
    return [message["sound"] for message in game.machine.media.playing()]


def _flashes(game, light):
    seen = set()
    for _ in range(20):
        game.advance(0.05)
        seen.add(game.machine.lights[light].current_color())
    return len(seen) > 1


def describe_the_machine():
    def it_has_every_device_from_the_mpf_config(game):
        expect(len(game.machine.lights)).to_equal(100)
        expect(len(game.machine.coils)).to_equal(18)
        expect(len(game.machine.ball_devices)).to_equal(5)

    def it_finds_its_three_balls(game):
        game.settle()
        expect(game.machine.ball_devices["bd_trough"].balls).to_equal(3)

    @pytest.mark.parametrize("hole", ["grand", "prix", "backfire"])
    def it_kicks_a_ball_out_of_each_hole(game, hole):
        _racing_out(game)
        game.advance(5)
        game.switch(f"s_hole_{hole}", state="active")
        game.advance(1)
        expect(game.machine.coils[f"c_hole_{hole}"].pulses).to_equal(1)


def describe_the_pit():
    def it_names_each_driver(game):
        _in_lane(game, players=4)
        names = []
        for _ in range(4):
            names.append(game.player.name)
            _lose_ball(game)
        expect(names).to_equal(["Juan", "Deuce", "Trey", "Ford"])

    def it_shows_the_driver_and_the_ball(game):
        _in_lane(game)
        expect(game.scene()).to_equal("pit")
        expect(game.screen()).to_contain("Juan")
        expect(game.screen()).to_contain("Ball: 1")
        expect(game.screen()).to_contain("Laps: 0")
        expect(game.images()).to_equal(["pit-background", "pit-mirror", "rear-view"])

    @pytest.mark.parametrize(
        ("switch", "points"),
        [
            ("s_pit_fuel", 100),
            ("s_pit_lube", 100),
            ("s_pit_tires", 100),
            ("s_pop1", 10),
            ("s_pop2", 10),
            ("s_grooveline", 10),
            ("s_hole_backfire", 10),
            ("s_hole_prix", 10),
            ("s_hole_grand", 10),
            ("s_spinner", 10),
            ("s_target_save", 10),
            ("s_target_bonus", 10),
            ("s_swerve1", 10),
            ("s_swerve2", 10),
            ("s_slingshot1", 10),
            ("s_slingshot2", 10),
            ("s_inlane1", 10),
            ("s_inlane2", 10),
            ("s_outlane1", 10),
            ("s_outlane2", 10),
        ],
    )
    def it_scores(game, switch, points):   # MPF: test_scoring
        _racing_out(game)
        game.switch(switch)
        expect(game.player.score).to_equal(points)

    def describe_fuel_lube_and_tires():
        def it_only_fills_what_is_low(game):   # MPF: test_fill_only_when_low
            _racing_out(game)
            game.switch("s_pit_lube")
            expect(game).not_to_have_posted("pit_lube_filled")
            expect(game).to_have_played("bell")

            game.switch("s_pit_fuel")
            expect(game).to_have_posted("pit_fuel_filled", times=1)
            expect(game).to_have_played("pit_fuel")
            expect(game.player.level_fuel).to_equal(2)

        def it_drops_the_green_flag_once_everything_is_full(game):
            _racing_out(game)
            game.player.level_tires = 1
            game.switch("s_pit_fuel")
            expect(game).not_to_have_posted("green_flag")

            game.switch("s_pit_tires")
            expect(game).to_have_posted("green_flag", times=1)

        def it_flashes_what_is_low(game):   # MPF: test_low_resources_flash
            _racing_out(game)
            expect(_flashes(game, "l_pit_fuel")).to_be_true()
            expect(_flashes(game, "l_pit_shoot_fuel")).to_be_true()
            expect(_flashes(game, "l_pit_lube")).to_be_false()
            expect(game.machine.lights["l_pit_lube"].current_color()).to_equal(CYAN)

            game.switch("s_pit_fuel")
            expect(_flashes(game, "l_pit_fuel")).to_be_false()
            expect(_flashes(game, "l_pit_shoot_fuel")).to_be_false()
            expect(game.machine.lights["l_pit_fuel"].current_color()).to_equal(AQUA)

        def it_keeps_them_for_the_next_ball(game):
            _racing_out(game)
            game.switch("s_pit_fuel")
            _lose_ball(game)
            expect(game.player.ball).to_equal(2)
            expect(game.player.level_fuel).to_equal(2)

        def it_reminds_a_player_who_hasnt_scored(game):
            _racing_out(game)
            game.advance(46)
            expect(game).to_have_played("fuel1", times=1)

    def describe_the_shooter_lane():
        def it_takes_80_ms_to_count_as_a_plunge(game):   # MPF: …_bounce_isnt_a_plunge
            _in_lane(game)
            game.switch("s_shooter_lane", state="inactive")
            game.advance(0.034)
            game.switch("s_shooter_lane", state="active")
            game.advance(1)
            expect(game).not_to_have_posted("shooter_lane_plunged")
            expect(_gate(game)).to_be_false()

            _plunge(game)
            expect(game).to_have_posted("shooter_lane_plunged", times=1)
            expect(_gate(game)).to_be_true()

        def it_isnt_plunged_before_the_ball_gets_there(game):
            game.start_game()
            game.advance(0.2)
            expect(game).not_to_have_posted("shooter_lane_plunged")


def describe_the_loop_gate():
    def it_shuts_once_the_ball_is_through(game):   # MPF: test_loop_gate
        _racing_out(game)
        expect(_gate(game)).to_be_true()
        game.switch("s_grooveline")
        expect(_gate(game)).to_be_false()

    def it_shuts_when_the_ball_hits_anything_else(game):
        _racing_out(game)
        game.switch("s_swerve1")
        expect(_gate(game)).to_be_false()

    def it_shuts_by_itself(game):
        _racing_out(game)
        game.advance(4.5)
        expect(_gate(game)).to_be_true()
        game.advance(0.6)
        expect(_gate(game)).to_be_false()

    def it_shuts_when_the_ball_ends(game):
        _racing_out(game)
        _lose_ball(game)
        expect(_gate(game)).to_be_false()

    def it_opens_again_for_a_plunge_that_rolled_back(game):   # MPF: test_soft_plunge_rolls_back
        _racing_out(game)
        game.advance(2.4)
        expect(_gate(game)).to_be_true()

        game.switch("s_shooter_lane", state="active")
        game.advance(0.5)
        expect(game).to_have_posted("shooter_lane_rolled_back", times=1)
        expect(_gate(game)).to_be_false()

        _plunge(game)
        expect(_gate(game)).to_be_true()

    def it_stays_shut_for_the_left_lanes_of_a_ball_already_racing(game):
        _racing_out(game)
        game.switch("s_swerve1")
        game.advance(1)
        game.switch("s_shooter_lane", state="active")
        game.advance(1)
        _plunge(game)
        expect(_gate(game)).to_be_false()


def describe_the_engine():
    def it_starts_then_idles_in_the_lane(game):
        _in_lane(game)
        expect(game).to_have_played("engine_start", times=1)
        game.advance(3)
        expect(_playing(game)).to_contain("engine_idle")
        expect(_playing(game)).not_to_contain("engine_start")

    def it_laps_the_pit_until_the_ball_ends(game):
        _racing_out(game)
        expect(_playing(game)).to_contain("engine_pace")
        expect(_playing(game)).not_to_contain("engine_idle")
        _lose_ball(game)
        expect(_playing(game)).not_to_contain("engine_pace")


def describe_the_race_radio():
    def it_chimes_and_calls_the_driver(game):
        game.start_game()
        game.advance(1)
        expect(game.machine.coils["c_chime1"].pulses).to_equal(5)
        expect(game).to_have_played("name1", times=1)

    def it_hisses_from_the_plunge_to_the_end_of_the_ball(game):
        _racing_out(game)
        game.advance(2)
        expect(_playing(game)).to_contain("comm_noise_loop")
        _lose_ball(game)
        expect(_playing(game)).not_to_contain("comm_noise_loop")

    def it_never_hisses_after_a_ball_lost_straight_away(game):
        _racing_out(game)
        game.machine.ball_saves["ball_start"].disable()
        game.switch("s_trough1", state="active")     # home before the hiss would start
        game.advance(0.6)
        game.advance(0.5)
        expect(game.player.ball).to_equal(2)
        game.advance(2)
        expect(_playing(game)).not_to_contain("comm_noise_loop")

    def it_calls_a_saved_ball(game):
        _racing_out(game)
        game.random(0)
        game.drain()
        expect(game).to_have_posted("ball_save_ball_start_saving_ball", times=1)
        expect(game.player.ball).to_equal(1)
