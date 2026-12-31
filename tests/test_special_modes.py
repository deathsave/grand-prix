"""Backfire Pops, Under Red and Pure Evil."""

import pytest
from playing import arrived, drop_in, in_the_pit, lap, racing
from vukery.testing import expect


def _back_to_the_pit(game):
    racing(game)
    game.post("pit_required_lube")


def _backfire(game):
    _back_to_the_pit(game)
    game.switch("s_spinner")
    drop_in(game, "backfire")


def describe_backfire_pops():
    def it_starts_from_the_spinner_then_the_hole(game):
        _backfire(game)
        expect(game.mode("backfire")).to_be_running()
        expect(game.screen()).to_contain("Backfire Pops, Alright!")
        expect(game).not_to_be_playing("pit_ambience")

    def it_needs_the_spinner(game):
        _back_to_the_pit(game)
        drop_in(game, "backfire")
        expect(game.mode("backfire")).to_be_stopped()

    def it_has_to_be_within_15_seconds(game):
        _back_to_the_pit(game)
        game.switch("s_spinner")
        game.advance(15)
        expect(game).to_have_played("backfire_reminder")
        drop_in(game, "backfire")
        expect(game.mode("backfire")).to_be_stopped()

    def it_holds_the_ball_for_5_seconds(game):
        _backfire(game)
        hole = game.machine.ball_devices["bd_hole_backfire"]
        game.advance(2)
        expect(hole.balls).to_equal(1)
        game.advance(3)
        expect(hole.balls).to_equal(0)

    def it_ends_after_30_more(game):
        _backfire(game)
        game.advance(33)
        expect(game.mode("backfire")).to_be_running()
        game.advance(2)
        expect(game.mode("backfire")).to_be_stopped()
        expect(game).to_be_playing("pit_ambience")

    def it_climbs_to_10_000_then_its_racing(game):
        _backfire(game)
        for pop in range(1, 11):
            before = game.player.score
            game.switch("s_pop1")
            expect(game.player.score - before).to_equal(1000 * pop)

        expect(game.mode("green_flag")).to_be_running()
        expect(game.mode("backfire")).to_be_stopped()
        expect(game.player.level_lube).to_equal(2)
        expect(game.player.luxury_chain).to_equal(1)
        expect(game.player.multiplier).to_equal(2)
        expect(game).not_to_be_playing("pit_ambience")

    def it_kicks_the_shaker_harder_as_they_climb(game):
        _backfire(game)
        shaker = game.machine.coils["c_shaker_motor"].hw_driver
        before = len(shaker.pulses)
        game.switch("s_pop1", times=10)
        kicks = [pulse.duration for pulse in shaker.pulses[before:]]
        expect(kicks).to_equal([80] * 3 + [160] * 4 + [255] * 3)


def describe_under_red():
    def _red_flag(game):
        racing(game)
        game.post("green_flag_under_red")

    def it_stops_the_race(game):
        _red_flag(game)
        expect(game.mode("under_red")).to_be_running()
        expect(game.mode("green_flag")).to_be_stopped()
        expect(game.mode("backfire_hurry_up")).to_be_stopped()
        arrived(game)
        expect(game.screen()).to_contain("Red Flag")
        before = game.player.score
        game.switch("s_spinner")
        expect(game.player.score - before).to_equal(10)

    def it_crashes_then_calls_the_red_flag(game):
        _red_flag(game)
        expect(game).to_have_played("crash", times=1)
        expect(game).not_to_have_played("red_flag")
        game.advance(3)
        expect(game).to_have_played("red_flag", times=1)

    def it_only_ends_in_the_pot_hole(game):
        _red_flag(game)
        game.player.level_fuel = 1
        game.switch("s_pit_fuel")
        game.switch("s_spinner")
        drop_in(game, "backfire")
        expect(game.mode("under_red")).to_be_running()
        expect(game.mode("backfire")).to_be_stopped()
        expect(game.mode("green_flag")).to_be_stopped()

        drop_in(game, "grand")
        expect(game.mode("under_red")).to_be_stopped()
        expect(game.mode("green_flag")).to_be_running()

    def it_doesnt_carry_over(game):
        _red_flag(game)
        game.drain(is_saved=False)
        expect(game.player.ball).to_equal(2)
        expect(game.mode("under_red")).to_be_stopped()
        expect(game.mode("green_flag")).to_be_stopped()

    def it_stays_out_of_a_multiball(game):
        racing(game)
        game.post("grooveline_qualifier_hit")
        game.post("green_flag_under_red")
        expect(game.mode("under_red")).to_be_stopped()

    def describe_its_restart():   # a hurry-up: red flags are rare
        def it_shows_what_its_worth(game):
            _red_flag(game)
            expect(game.display.values["under_red"]["worth"]).to_equal("100,000")   # on its way
            game.advance(10)
            expect(game.screen()).to_contain("55,440")            # 9.9 seconds down

        def it_pays_whats_left_in_the_pot_hole(game):
            _red_flag(game)
            game.advance(10)
            before = game.player.score

            drop_in(game, "grand")

            points = game.last_posted("red_flag_restart")["points"]
            expect(points).to_be_close_to(55000, within=500)
            expect(game.player.score - before).to_be_greater_than(points - 1)
            expect(game.mode("green_flag")).to_be_running()

        def it_flashes_grand_faster_as_it_drops(game):
            _red_flag(game)
            game.advance(15)
            expect(game).to_be_flashing("l_grand1", within=0.25)

        def it_restarts_for_nothing_once_its_run_out(game):
            _red_flag(game)
            game.advance(21)
            expect(game.screen()).not_to_contain("10,000")

            drop_in(game, "grand")

            expect(game).not_to_have_posted("red_flag_restart")
            expect(game.mode("green_flag")).to_be_running()

    def it_reminds_the_driver_every_20_seconds(game):
        _red_flag(game)
        game.advance(61)
        expect(game).to_have_played("red_flag_reminder", times=3)


def describe_pure_evil():
    def _evil_lap(game, comes_up=True):
        """Pure Evil's lap, with the target down until then (where it rests) and up after."""
        racing(game)
        game.switch("s_disqualifier", state="active")
        game.player.evil_number = game.player.lap_count + 1
        game.player.score = 1_000_000
        lap(game)
        if comes_up:
            game.switch("s_disqualifier", state="inactive")

    def it_shows_up_on_its_lap(game):
        _evil_lap(game)
        expect(game.mode("pure_evil")).to_be_running()
        expect(game.coils("c_disqualifier_up")).to_have_pulsed(times=1)
        expect(game).to_be_playing("civil_siren")

    def it_raises_a_target_thats_been_down_since_power_on(game):   # where it rests
        game.at_power_on("s_disqualifier")
        racing(game)
        game.player.evil_number = game.player.lap_count + 1

        lap(game)

        expect(game.coils("c_disqualifier_up")).to_have_pulsed(times=1)

    def it_waits_out_red_line(game):                 # Red Line has a mood of its own
        racing(game)
        for name in ("grooveline", "luxury", "grand_prix"):
            setattr(game.player, f"is_{name}_played", 1)
        game.switch("s_hole_grand")
        game.advance(5)
        expect(game.mode("red_line")).to_be_running()
        due = game.player.evil_number = game.player.lap_count + 1

        lap(game)

        expect(game).not_to_have_posted("pure_evil_enters")
        expect(game.player.evil_number).to_equal(due)         # still to come

    def it_eats_1_percent_a_second(game):
        _evil_lap(game)
        before = game.player.score
        game.advance(1)
        expect(game.player.score).to_equal(before - before // 100)

    def it_taunts_after_5_seconds_then_every_10(game):
        _evil_lap(game)
        game.advance(4.9)
        expect(game).not_to_have_played("pure_evil_taunt")
        game.advance(0.2)
        expect(game).to_have_played("pure_evil_taunt", times=1)
        game.advance(10)
        expect(game).to_have_played("pure_evil_taunt", times=2)

    def it_runs_from_the_drop_target(game):
        _evil_lap(game)
        game.switch("s_disqualifier", state="active")      # bouncing as its coil brings it up
        expect(game.mode("pure_evil")).to_be_running()
        game.switch("s_disqualifier", state="inactive")
        game.advance(1.5)
        game.switch("s_disqualifier", state="active")
        expect(game.mode("pure_evil")).to_be_stopped()
        expect(game).not_to_be_playing("civil_siren")

    def describe_a_target_that_wont_come_up():
        @pytest.fixture
        def raises(game):
            """How many times its coil has fired. The target's down as the mode starts."""
            _evil_lap(game, comes_up=False)
            return lambda: game.machine.coils["c_disqualifier_up"].pulses

        def it_tries_three_times_a_second_apart(game, raises):
            expect(raises()).to_equal(1)
            game.advance(1)
            expect(raises()).to_equal(2)
            game.advance(1)
            expect(raises()).to_equal(3)
            game.advance(5)
            expect(raises()).to_equal(3)

        def it_leaves_after_a_quarter_of_the_time(game, raises):
            game.advance(9.5)
            expect(game.mode("pure_evil")).to_be_running()
            game.advance(1)
            expect(game.mode("pure_evil")).to_be_stopped()

        def it_goes_on_as_ever_once_a_try_works(game, raises):
            game.advance(1.5)
            game.switch("s_disqualifier", state="inactive")      # up, on the second
            game.advance(20)
            expect(raises()).to_equal(2)
            expect(game.mode("pure_evil")).to_be_running()
            game.switch("s_disqualifier")
            expect(game.mode("pure_evil")).to_be_stopped()

        def it_wears_nothing_down_as_it_falls_back(game, raises):
            levels = [game.player.get(f"level_{name}") for name in ("fuel", "lube", "tires")]
            game.advance(0.2)
            game.switch("s_disqualifier", state="inactive")
            game.switch("s_disqualifier", state="active")
            after = [game.player.get(f"level_{name}") for name in ("fuel", "lube", "tires")]
            expect(after).to_equal(levels)
            expect(game.mode("pure_evil")).to_be_running()

    def it_leaves_after_40_seconds(game):
        _evil_lap(game)
        game.advance(39)
        expect(game.mode("pure_evil")).to_be_running()
        game.advance(1.5)
        expect(game.mode("pure_evil")).to_be_stopped()

    def it_lowers_the_target_when_its_outlasted(game):
        _evil_lap(game)
        game.advance(40.5)
        expect(game.coils("c_disqualifier_down")).to_have_pulsed(times=1)

    def it_tries_again_while_the_target_stays_up(game):
        _evil_lap(game)
        game.advance(40.5)

        game.advance(3)

        expect(game.coils("c_disqualifier_down")).to_have_pulsed(times=3)

    def it_stops_trying_once_its_down(game):
        _evil_lap(game)
        game.advance(40.5)
        game.switch("s_disqualifier", state="active")

        game.advance(3)

        expect(game.coils("c_disqualifier_down")).to_have_pulsed(times=1)

    def it_lowers_the_target_as_the_ball_ends(game):   # and keeps trying, between balls
        _evil_lap(game)
        game.advance(3)

        game.drain(is_saved=False)
        game.advance(3)

        expect(game.coils("c_disqualifier_down")).to_have_pulsed(times=3)

    def it_makes_the_car_pay_when_its_knocked_down(game):
        _evil_lap(game)
        game.advance(1.5)                                       # up, as far as it's read
        game.switch("s_disqualifier", state="active")
        expect(game).to_have_posted("pure_evil_beaten")

    def it_costs_nothing_when_it_runs_out(game):
        _evil_lap(game)
        game.advance(40.5)
        game.switch("s_disqualifier", state="active")          # the coil knocks it down
        expect(game).not_to_have_posted("pure_evil_beaten")

    def it_leaves_a_target_that_was_hit_alone(game):
        _evil_lap(game)
        game.advance(1.5)
        game.switch("s_disqualifier", state="active")
        game.advance(3)
        expect(game.coils("c_disqualifier_down")).not_to_have_pulsed()

    def it_comes_once_a_ball(game):
        _evil_lap(game)
        game.post("pure_evil_exits")
        lap(game)
        expect(game.mode("pure_evil")).to_be_stopped()

    def it_picks_a_lap_for_each_ball(game):
        in_the_pit(game)
        expect(1 <= game.player.evil_number <= 11).to_be_true()


def describe_the_pit():
    def it_flashes_its_arrows_once_the_car_is_back(game):
        _back_to_the_pit(game)
        expect(game).to_be_flashing("l_pit_arrow1", within=1)

    def it_leaves_them_dark_as_the_ball_ends(game):
        racing(game)
        game.drain(is_saved=False)
        expect(game).not_to_be_flashing("l_pit_arrow1", within=1)
