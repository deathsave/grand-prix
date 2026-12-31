"""Grand Prix '86: the machine, and the pit.

Specs are RSpec-style: describe_ blocks group them, it_ functions are the specs. Run them with
`uv run vuk you`. Comments name the MPF test a spec comes from.
"""

import pytest
from playing import arrived, in_lane, in_the_pit, pictures, plunge, plunged, racing
from vukery.testing import expect

from modes.shared.resources import LOW_FLASH

AQUA = (1, 255, 242)
CYAN = (0, 233, 255)



def _gauges(game, behind):
    """The gauges' pictures, over their blank dials."""
    shown = pictures(game)[len(behind) :]
    expect(shown[::2]).to_equal(["gauge-blank"] * 3)
    return shown[1::2]

def describe_the_machine():
    def it_has_every_device_from_the_mpf_config(game):
        expect(len(game.machine.lights)).to_equal(100)
        expect(len(game.machine.coils)).to_equal(18)
        expect(len(game.machine.ball_devices)).to_equal(5)

    def it_finds_its_three_balls(game):
        game.settle()
        expect(game.machine.ball_devices["bd_trough"].balls).to_equal(3)

    @pytest.mark.parametrize("where", ["in_the_pit", "racing", "in_a_multiball"])
    def it_opens_maintenance_mid_game(game, where):
        if where == "in_the_pit":
            in_the_pit(game)
        else:
            racing(game)
        if where == "in_a_multiball":
            game.player.grooveline_chain = 10
            game.switch("s_target_multiball")
            game.advance(3)
            expect(game.mode("grooveline")).to_be_running()

        game.switch("s_flipper1", "s_flipper2", state="active")    # the combo
        game.switch("s_start", state="active")
        game.advance(2.5)

        expect(game.mode("maintenance")).to_be_running()
        expect(game.machine.game).to_be_none()

    @pytest.mark.parametrize("hole", ["grand", "prix", "backfire"])
    def it_kicks_a_ball_out_of_each_hole(game, hole):
        plunged(game)
        game.advance(5)
        game.switch(f"s_hole_{hole}", state="active")
        game.advance(1)
        expect(game.coils(f"c_hole_{hole}")).to_have_pulsed(times=1)

    @pytest.mark.parametrize("hole", ["grand", "prix", "backfire"])
    def it_keeps_kicking_a_ball_that_wont_come_out(game, hole):
        plunged(game)
        game.advance(5)
        game.switch(f"s_hole_{hole}", state="active")

        for _ in range(5):                    # each kick, it rolls back in
            game.advance(1)
            game.switch(f"s_hole_{hole}", state="active")
        game.advance(3)

        expect(game.coils(f"c_hole_{hole}")).to_have_pulsed(times=6)

    @pytest.mark.parametrize(
        "device",
        ["bd_trough", "bd_shooter_lane", "bd_hole_grand", "bd_hole_prix", "bd_hole_backfire"],
    )
    def it_kicks_harder_after_a_few_tries(game, device):
        ball_device = game.machine.ball_devices[device]
        usual = ball_device.coil.pulse_ms()

        harder = ball_device.config.eject_coil_retry_pulse

        expect(harder[0]).to_be_greater_than(usual)


def describe_the_pit():
    def it_names_each_driver(game):
        in_lane(game, players=4)
        names = []
        for _ in range(4):
            names.append(game.player.name)
            game.drain(is_saved=False)
        expect(names).to_equal(["Juan", "Deuce", "Trey", "Ford"])

    def it_shows_the_driver_and_the_ball(game):
        in_lane(game)
        expect(game.scene()).to_equal("pit")
        expect(game.screen()).to_contain("Juan")
        expect(game.screen()).to_contain("Ball: 1")
        expect(game.screen()).to_contain("Laps: 0")

    def it_shows_a_gauge_for_each_level(game):
        plunged(game)
        arrived(game)
        game.advance(2.1)                          # the pit stop's slide is over
        behind = ["pit-background", "pit-mirror", "rear-view", "grand-prix-logo"]
        expect(_gauges(game, behind)).to_equal(["lube-2", "tires-2", "fuel-1"])

        game.player.level_tires = 1
        game.switch("s_pit_fuel")
        expect(_gauges(game, behind)).to_equal(["lube-2", "tires-1", "fuel-2"])

    def it_flashes_a_low_gauge(game):
        plunged(game)
        arrived(game)
        game.advance(2.1)
        seen = []
        for _ in range(2):
            seen.append(pictures(game))
            game.advance(LOW_FLASH)

        expect(["fuel-1" in shown for shown in seen]).to_equal([True, False])    # low: on, off
        expect(all("lube-2" in shown for shown in seen)).to_equal(True)          # full: steady
        expect(all(shown.count("gauge-blank") == 3 for shown in seen)).to_equal(True)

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
        in_the_pit(game)
        game.switch(switch)
        expect(game.player.score).to_equal(points)

    def describe_fuel_lube_and_tires():
        def it_only_fills_what_is_low(game):   # MPF: test_fill_only_when_low
            plunged(game)
            game.switch("s_pit_lube")
            expect(game).not_to_have_posted("pit_lube_filled")
            expect(game).to_have_played("bell")

            game.switch("s_pit_fuel")
            expect(game).to_have_posted("pit_fuel_filled", times=1)
            expect(game).to_have_played("pit_fuel")
            expect(game.player.level_fuel).to_equal(2)

        def it_drops_the_green_flag_once_everything_is_full(game):
            plunged(game)
            game.player.level_tires = 1
            game.switch("s_pit_fuel")
            expect(game).not_to_have_posted("green_flag")

            game.switch("s_pit_tires")
            expect(game).to_have_posted("green_flag", times=1)

        def it_flashes_what_is_low(game):   # MPF: test_low_resources_flash
            plunged(game)
            expect(game).to_be_flashing("l_pit_fuel")
            expect(game).to_be_flashing("l_pit_shoot_fuel")
            expect(game).not_to_be_flashing("l_pit_lube")
            expect(game.machine.lights["l_pit_lube"].current_color()).to_equal(CYAN)

            game.switch("s_pit_fuel")
            expect(game).not_to_be_flashing("l_pit_fuel")
            expect(game).not_to_be_flashing("l_pit_shoot_fuel")
            expect(game.machine.lights["l_pit_fuel"].current_color()).to_equal(AQUA)

        def it_keeps_them_for_the_next_ball(game):
            plunged(game)
            game.switch("s_pit_fuel")
            game.drain(is_saved=False)
            expect(game.player.ball).to_equal(2)
            expect(game.player.level_fuel).to_equal(2)

        def it_reminds_a_player_who_hasnt_scored(game):
            plunged(game)
            game.advance(46)
            expect(game).to_have_played("fuel", times=1)

    def describe_the_shooter_lane():
        def it_takes_80_ms_to_count_as_aplunge(game):   # MPF: …_bounce_isnt_a_plunge
            in_lane(game)
            game.switch("s_shooter_lane", state="inactive")
            game.advance(0.034)
            game.switch("s_shooter_lane", state="active")
            game.advance(1)
            expect(game).not_to_have_posted("ball_plunged")
            expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

            plunge(game)
            expect(game).to_have_posted("ball_plunged", times=1)
            expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_true()

        def it_counts_a_ball_plunged_the_moment_it_gets_there(game):   # 0.36 s, on the machine
            game.switch("s_start")
            while not game.switches("s_shooter_lane").state:
                game.advance(0.05)
            game.advance(0.3)

            game.switch("s_shooter_lane", state="inactive")      # before it settled
            game.advance(30)

            expect(game).to_have_posted("ball_plunged", times=1)
            expect(game).not_to_have_posted("balldevice_ball_missing")

        def it_isnt_plunged_before_the_ball_gets_there(game):
            game.start_game()
            game.advance(0.2)
            expect(game).not_to_have_posted("ball_plunged")


def describe_the_loop_gate():
    def it_shuts_once_the_ball_is_through(game):   # MPF: test_loop_gate
        plunged(game)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_true()
        game.switch("s_grooveline")
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

    def it_shuts_when_the_ball_hits_anything_else(game):
        plunged(game)
        game.switch("s_swerve1")
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

    def it_shuts_by_itself(game):
        plunged(game)
        game.advance(4.5)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_true()
        game.advance(0.6)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

    def it_shuts_when_the_ball_ends(game):
        plunged(game)
        game.drain(is_saved=False)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

    def it_opens_again_for_a_plunge_that_rolled_back(game):   # MPF: test_soft_plunge_rolls_back
        plunged(game)
        game.advance(2)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_true()

        game.switch("s_shooter_lane", state="active")
        game.advance(0.5)
        expect(game).to_have_posted("ball_rolled_back", times=1)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

        game.advance(1)              # it stays shut this long
        plunge(game)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_true()

    def it_stays_shut_for_the_left_lanes_of_a_ball_already_racing(game):
        plunged(game)
        game.switch("s_swerve1")
        game.advance(1)
        game.switch("s_shooter_lane", state="active")
        game.advance(1)
        game.switch("s_shooter_lane", state="inactive")
        game.advance(0.1)
        expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()


def describe_the_engine():
    def it_starts_then_idles_in_the_lane(game):
        in_lane(game)
        expect(game).to_have_played("engine_start", times=1)
        game.advance(3)
        expect(game).to_be_playing("engine_idle")
        expect(game).not_to_be_playing("engine_start")

    def it_laps_the_pit_until_the_ball_ends(game):
        plunged(game)
        expect(game).to_be_playing("engine_pace")
        expect(game).not_to_be_playing("engine_idle")
        game.drain(is_saved=False)
        expect(game).not_to_be_playing("engine_pace")

    def it_stops_idling_at_the_plunge(game):
        in_lane(game)
        game.advance(3)                           # idling
        plunge(game)
        expect(game).not_to_be_playing("engine_idle")

    def it_revs_at_a_plunge_once_theres_a_score(game):
        plunged(game)
        expect(game).not_to_have_played("rev")
        game.switch("s_spinner")
        game.drain(is_saved=False)
        game.settle()
        plunge(game)
        expect(game).to_have_played("rev", times=1)

    def it_leaves_the_track_its_own_sounds_under_green(game):
        plunged(game)
        game.switch("s_pit_fuel")
        game.advance(7)
        expect(game).not_to_be_playing("engine_pace")

    def it_laps_the_pit_again_once_the_car_is_back_in_it(game):
        plunged(game)
        game.switch("s_pit_fuel")
        game.advance(7)
        game.post("pit_required_fuel")            # out of fuel: back to the pit
        expect(game.mode("green_flag")).to_be_stopped()
        expect(game).to_be_playing("engine_pace")


def describe_the_race_radio():
    def it_calls_out_a_saved_ball(game):
        plunged(game)
        game.switch("s_spinner")                  # the ball save's clock starts
        game.drain()
        expect(game).to_have_played("ball_saves", times=1)

    def it_chimes_and_calls_the_driver(game):
        game.start_game()
        game.advance(1)
        expect(game.coils("c_chime1")).to_have_pulsed(times=5)
        expect(game).to_have_played("name1", times=1)

    def it_hisses_from_the_plunge_to_the_end_of_the_ball(game):
        plunged(game)
        game.advance(2)
        expect(game).to_be_playing("comm_noise_loop")
        game.drain(is_saved=False)
        expect(game).not_to_be_playing("comm_noise_loop")

    def it_never_hisses_after_a_ball_lost_straight_away(game):
        plunged(game)
        game.machine.ball_saves["ball_start"].disable()
        game.switch("s_trough1", state="active")     # home before the hiss would start
        game.advance(0.6)
        game.advance(0.5)
        expect(game.player.ball).to_equal(2)
        game.advance(2)
        expect(game).not_to_be_playing("comm_noise_loop")

    def it_calls_a_saved_ball(game):
        plunged(game)
        game.random(0)
        game.drain()
        expect(game).to_have_posted("ball_save_ball_start_saving_ball", times=1)
        expect(game.player.ball).to_equal(1)
