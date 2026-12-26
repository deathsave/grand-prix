"""Green Flag, and what goes on around it: the skill shots, the Racing Gods, the multiplier, the
outlane save and the extra ball."""

import pytest
from playing import (
    HINT,
    decided,
    drop_in,
    in_lane,
    in_the_pit,
    lap,
    plunge,
    plunged,
    racing,
)
from vukery.core.mystery import SPINS_FOR, TURNS
from vukery.testing import expect

RED = "ff003b"


def describe_green_flag():
    def it_starts_once_the_car_is_full(game):
        in_the_pit(game)
        expect(game.mode("green_flag")).to_be_stopped()
        game.switch("s_pit_fuel")
        expect(game.mode("green_flag")).to_be_running()
        expect(game).not_to_be_playing("pit_ambience")

    def it_starts_on_ball_2_for_a_player_who_hasnt_raced(game):
        in_the_pit(game)
        game.drain(is_saved=False)
        expect(game.player.ball).to_equal(2)
        expect(game.mode("green_flag")).to_be_running()

    def it_carries_over_to_the_next_ball(game):
        racing(game)
        game.drain(is_saved=False)
        expect(game.player.ball).to_equal(2)
        expect(game.mode("green_flag")).to_be_running()

    def context_on_a_new_ball():   # a ball that starts under green, on the grid
        def it_waits_for_a_flipper_to_count_down(game):
            racing(game)
            game.drain(is_saved=False)
            game.advance(10)
            expect(game).to_have_posted("off_the_line_countdown3", times=1)   # ball 1's

            game.switch("s_flipper1")
            game.advance(1)

            expect(game).to_have_posted("off_the_line_countdown3", times=2)

        def it_doesnt_take_a_flip_before_the_ball_has_been_in_the_lane_a_second(game):
            racing(game)
            game.drain(is_saved=False)
            game.switch("s_flipper1")                # from the bonus, or the last ball
            game.advance(5)

            expect(game).to_have_posted("off_the_line_countdown3", times=1)   # ball 1's

        def it_counts_down_on_a_plunge_without_a_flip(game):
            racing(game)
            game.drain(is_saved=False)
            game.advance(2)

            plunge(game)
            game.advance(1)

            expect(game).to_have_posted("off_the_line_countdown3", times=2)

        def it_counts_down_once(game):
            racing(game)
            game.drain(is_saved=False)
            game.switch("s_flipper1")
            game.switch("s_flipper2")
            plunge(game)
            game.advance(6)

            expect(game).to_have_posted("off_the_line_countdown3", times=2)

    def it_counts_down_straight_away_in_play(game):
        in_the_pit(game)
        game.switch("s_pit_fuel")
        game.advance(1)

        expect(game).to_have_posted("off_the_line_countdown3", times=1)

    def it_doesnt_carry_over_from_the_pit(game):
        racing(game)
        game.post("pit_required_fuel")
        game.drain(is_saved=False)
        expect(game.mode("green_flag")).to_be_stopped()

    @pytest.mark.parametrize(
        ("switch", "points"),
        [
            ("s_pop1", 50),
            ("s_pop2", 50),
            ("s_grooveline", 500),
            ("s_hole_backfire", 2500),
            ("s_hole_prix", 500),
            ("s_hole_grand", 500),
            ("s_spinner", 50),
            ("s_target_save", 50),
            ("s_target_bonus", 50),
            ("s_swerve1", 50),
            ("s_swerve2", 50),
            ("s_slingshot1", 50),
            ("s_slingshot2", 50),
            ("s_inlane1", 150),
            ("s_inlane2", 150),
            ("s_outlane1", 250),
            ("s_outlane2", 250),
            ("s_pit_fuel", 100),
            ("s_pit_lube", 100),
            ("s_pit_tires", 100),
        ],
    )
    def it_scores(game, switch, points):
        racing(game)
        before = game.player.score
        game.switch(switch)
        expect(game.player.score - before).to_equal(points)

    def describe_the_countdown():
        def it_counts_down_to_the_race(game):
            in_the_pit(game)
            game.switch("s_pit_fuel")
            shown = []
            for _ in range(130):
                # the number and Race! share a scene: one of them is blank
                words = [text for text in game.screen() if text not in (HINT, "")]
                if game.scene() != "green_flag" and words not in shown:
                    shown.append(words)
                game.advance(0.05)
            expect(shown).to_equal([["Get Ready"], ["3"], ["2"], ["1"], ["Race!"]])
            expect(game.scene()).to_equal("green_flag")

        def it_fades_from_flag_to_flag(game):
            in_the_pit(game)
            game.switch("s_pit_fuel")
            pictures = []
            for _ in range(130):
                drawn = [picture.image for picture in game.display.pictures("apron")]
                if game.scene() == "countdown" and drawn not in pictures:
                    pictures.append(drawn)
                game.advance(0.05)
            fades = [["flag-3", "flag-2"], ["flag-2", "flag-1"], ["flag-1", "flag-0"]]
            expect([drawn for drawn in pictures if len(drawn) == 2]).to_equal(fades)

        def it_chimes_along(game):
            in_the_pit(game)
            before = game.machine.coils["c_chime1"].pulses
            game.switch("s_pit_fuel")
            game.advance(5)
            expect(game.machine.coils["c_chime1"].pulses - before).to_equal(3)

        def it_brings_in_the_music_and_the_crowd(game):
            in_the_pit(game)
            game.switch("s_pit_fuel")
            game.advance(5)
            expect(game).not_to_be_playing("blinding_lights")
            game.advance(3)
            expect(game).to_be_playing("blinding_lights")
            expect(game).to_be_playing("at_the_track")    # one of the crowd's

        def it_takes_the_crowd_with_it(game):
            racing(game)
            game.post("pit_required_fuel")
            game.advance(1)
            expect(game).not_to_be_playing("at_the_track")

        def it_never_plays_the_music_into_the_next_ball(game):
            in_the_pit(game)
            game.switch("s_pit_fuel")
            game.advance(1)
            game.post("pit_required_fuel")
            game.advance(10)
            expect(game).not_to_be_playing("blinding_lights")

    def describe_laps():
        def it_goes_from_the_spinner_around_to_the_spinner(game):
            racing(game)
            game.switch("s_grooveline")               # not over the line yet
            game.switch("s_spinner")
            game.advance(6)
            game.switch("s_grooveline")
            expect(game.player.lap_count).to_equal(0)

            before = game.player.score
            game.advance(6)
            game.switch("s_spinner")                  # back over the line
            expect(game.player.lap_count).to_equal(1)
            expect(game.player.grooveline_chain).to_equal(3)   # 2 lane passes, and the lap
            expect(game.player.luxury_chain).to_equal(1)
            expect(game.player.score - before).to_equal(50 + 25000)

        def it_starts_the_next_lap_where_one_ends(game):
            racing(game)
            lap(game)
            game.advance(6)
            game.switch("s_grooveline")
            game.advance(6)
            game.switch("s_spinner")
            expect(game.player.lap_count).to_equal(2)

        def it_flies_by_once_around_the_track(game):
            racing(game)
            lap(game)
            expect(game).to_have_played("fly_by", times=1)
            game.advance(0.12)                            # a light runs around the loop
            expect(game.lights("l_loop03")).to_be_on()
            expect(game.lights("l_loop01")).to_be_off()

        def context_with_the_spinner_right_after_the_lane():   # under half a second (AROUND_FOR)
            def it_doesnt_end_the_lap(game):
                racing(game)
                game.switch("s_spinner")
                game.advance(6)
                game.switch("s_grooveline")
                game.advance(0.25)

                game.switch("s_spinner", times=12, every=0.1)    # spinning on past the half second

                expect(game.player.lap_count).to_equal(0)

            def it_leaves_the_lap_for_the_next_pass(game):
                racing(game)
                game.switch("s_spinner")
                game.advance(6)
                game.switch("s_grooveline")
                game.advance(0.25)
                game.switch("s_spinner")
                game.advance(3)

                game.switch("s_spinner")

                expect(game.player.lap_count).to_equal(1)

            def it_still_counts_its_spins(game):
                racing(game)
                game.switch("s_grooveline")
                game.advance(0.25)
                game.switch("s_spinner", times=6)
                expect(game.player.luxury_chain).to_equal(1)

        def it_ends_the_lap_half_a_second_after_the_lane(game):
            racing(game)
            game.switch("s_spinner")
            game.advance(6)
            game.switch("s_grooveline")
            game.advance(0.5)
            game.switch("s_spinner")
            expect(game.player.lap_count).to_equal(1)

        def it_crosses_the_line_once_a_pass(game):
            racing(game)
            game.switch("s_spinner", times=12, every=0.05)   # one pass, spinning
            game.advance(6)
            game.switch("s_grooveline")
            game.advance(6)
            game.switch("s_spinner", times=12, every=0.05)
            expect(game.player.lap_count).to_equal(1)

        def describe_its_turns():   # each seen for a second, so the player knows it counted
            def it_shows_turn_1_over_the_line(game):
                racing(game)
                game.switch("s_spinner")
                expect(game.scene()).to_equal("turn")
                expect(game.screen()).to_contain("Turn 1")

                game.advance(1.1)
                expect(game.scene()).to_equal("green_flag")

            def it_shows_and_sounds_turn_2_in_the_grooveline_lane(game):
                racing(game)
                game.switch("s_spinner")
                game.advance(3)
                game.switch("s_grooveline")
                expect(game.screen()).to_contain("Turn 2")
                expect(game).to_have_played("whoosh", times=1)

            def it_shows_turn_2_once(game):
                racing(game)
                game.switch("s_spinner")
                game.advance(3)
                game.switch("s_grooveline")
                game.advance(2)
                game.switch("s_grooveline")
                expect(game.scene()).to_equal("green_flag")
                expect(game).to_have_played("whoosh", times=2)      # every pass

            def it_whooshes_in_the_lane_before_the_line_with_no_turn(game):   # off the plunge
                racing(game)
                game.switch("s_grooveline")
                expect(game).to_have_played("whoosh", times=1)
                expect(game.scene()).to_equal("green_flag")

            def it_shows_the_lap_complete(game):
                racing(game)
                lap(game, seconds=20)
                expect(game.screen()).to_contain("Lap 1 complete!")

        def describe_its_time():
            def it_pays_a_good_lap_and_says_so(game):
                racing(game)
                before = game.player.score
                lap(game, seconds=8)
                expect(game.player.score - before).to_equal(50 + 500 + 50 + 25000 + 5000)
                expect(game).to_have_played("compliment", times=1)
                expect(game.scene()).to_equal("good_lap")
                expect(game.screen()).to_contain("8.0 s   5,000")

            def it_says_nothing_of_an_ordinary_one(game):
                racing(game)
                before = game.player.score
                lap(game, seconds=20)
                expect(game.player.score - before).to_equal(50 + 500 + 50 + 25000)
                expect(game).not_to_have_played("compliment")
                expect(game).not_to_have_played("diss")

            def it_disses_a_really_slow_one(game):
                racing(game)
                lap(game, seconds=31)
                expect(game).to_have_played("diss", times=1)
                expect(game).not_to_have_played("compliment")

        def it_opens_the_loop_gate(game):
            racing(game)
            game.switch("s_spinner")
            expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_true()
            game.switch("s_grooveline")
            expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

        def it_keeps_the_loop_gate_shut_a_second_after_the_ball_is_through(game):
            racing(game)
            game.switch("s_spinner")
            game.switch("s_grooveline")

            game.switch("s_spinner")                   # the same ball, still on its way round
            expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_false()

            game.advance(1)
            game.switch("s_spinner")                   # the next lap
            expect(game.machine.coils["c_loop_gate"].is_enabled).to_be_true()

        def it_goes_around_on_10_pops(game):
            racing(game)
            game.switch("s_pop1", "s_pop2", times=4)
            game.switch("s_pop1")
            expect(game.player.grooveline_chain).to_equal(0)
            game.switch("s_pop2")
            expect(game.player.grooveline_chain).to_equal(1)
            expect(game.player.lap_count).to_equal(0)

        def it_keeps_grooveline_through_the_pit_and_the_next_ball(game):
            racing(game)
            lap(game)
            game.post("pit_required_fuel")
            game.advance(1)
            expect(game.player.grooveline_chain).to_equal(2)      # the lane, and the lap
            game.drain(is_saved=False)
            expect(game.player.grooveline_chain).to_equal(2)
            expect(game.player.luxury_chain).to_equal(1)

        def it_lights_the_chains(game):
            racing(game)
            lap(game)
            game.advance(2)
            expect(game.lights("l_grooveline02")).to_be_on()      # the lane, and the lap
            expect(game.lights("l_grooveline03")).to_be_off()
            expect(game.lights("l_bonus01")).to_be_on()
            expect(game.lights("l_bonus02")).to_be_off()

    def describe_spins():
        def it_takes_6_for_a_luxury_step(game):
            racing(game)
            game.switch("s_spinner", times=4)
            game.switch("s_swerve1")
            expect(game.player.luxury_chain).to_equal(0)
            game.switch("s_spinner")
            expect(game.player.luxury_chain).to_equal(1)
            expect(game.player.spins_counted).to_equal(0)

        def it_counts_in_the_pit_too(game):
            in_the_pit(game)
            game.switch("s_spinner", times=3)
            game.switch("s_swerve2", times=3)
            expect(game.player.luxury_chain).to_equal(1)
            expect(game).to_have_posted("spins_complete", times=1)

        def it_counts_double_at_2x(game):
            racing(game)
            game.player.multiplier = 2
            game.switch("s_spinner", times=2)
            expect(game.player.spins_counted).to_equal(4)

    def it_flashes_the_tach_on_a_rev(game):
        racing(game)
        game.switch("s_target_save")
        expect(game).to_be_flashing("l_tach")

    def it_runs_a_light_down_grooveline_once_its_ready(game):
        racing(game)
        game.player.grooveline_chain = 10
        game.advance(0.45)
        expect(game.lights("l_grooveline05")).to_be_on()
        expect(game.lights("l_grooveline02")).to_be_off()     # lit, but for the light running

    def describe_grooveline_lane():
        def it_lights_grooveline_every_pass(game):
            racing(game)
            game.switch("s_grooveline")
            game.advance(2)
            game.switch("s_grooveline")
            expect(game.player.grooveline_chain).to_equal(2)

        def it_and_the_lap_light_two_a_lap(game):
            racing(game)
            lap(game)
            expect(game.player.grooveline_chain).to_equal(2)

        def it_doesnt_in_the_pit(game):
            in_the_pit(game)
            game.switch("s_grooveline")
            expect(game.player.grooveline_chain).to_equal(0)

        def it_runs_down_the_chain_from_the_start_once_its_full(game):  # from the last race
            in_the_pit(game)
            game.player.grooveline_chain = 10
            game.switch("s_pit_fuel")
            game.advance(1)
            expect(game).to_be_flashing("l_grooveline05", within=1)

    def describe_wear_and_tear():
        @pytest.mark.parametrize("resource", ["fuel", "lube", "tires"])
        def it_needs_the_pit_once_something_wears_out(game, resource):
            racing(game)
            game.post(f"green_flag_degrade_{resource}")
            expect(game.player.get(f"level_{resource}")).to_equal(1)
            expect(game.mode("green_flag")).to_be_running()

            game.post(f"green_flag_degrade_{resource}")
            expect(game.player.get(f"level_{resource}")).to_equal(0)
            expect(game.mode("green_flag")).to_be_stopped()
            expect(game).to_be_playing("pit_ambience")

        def it_can_wear_out_everything(game):
            racing(game)
            game.post("green_flag_degrade_all")
            expect(game.mode("green_flag")).to_be_running()
            game.post("green_flag_degrade_all")
            expect(game.player.level_fuel).to_equal(0)
            expect(game.player.level_lube).to_equal(0)
            expect(game.player.level_tires).to_equal(0)
            expect(game.mode("green_flag")).to_be_stopped()

        def it_costs_something_to_hit_the_drop_target(game):
            racing(game)
            game.random("lube")
            game.switch("s_disqualifier")
            expect(game.player.level_lube).to_equal(1)


def describe_the_racing_gods():
    def it_has_100_tickets(game):
        in_lane(game)
        expect(len(game.mode("racing_gods").fate.draw())).to_equal(100)

    def it_decides_every_third_time_around(game):
        racing(game)
        lap(game)
        lap(game)
        expect(game).not_to_have_posted("fate_spinning")
        lap(game)
        expect(game).to_have_posted("fate_spinning", times=1)

    def it_decides_once_their_wheel_stops(game):
        racing(game)
        game.random("racing_gods_sponsor")
        game.post("went_around", times=3)
        game.advance(SPINS_FOR - 0.1)
        expect(game).not_to_have_posted("racing_gods_sponsor")
        game.advance(0.2)
        expect(game).to_have_posted("racing_gods_sponsor", times=1)

    def it_turns_their_gifts_on_the_apron_as_they_decide(game):
        racing(game)
        game.post("went_around", times=3)
        first_turn, _ = TURNS
        game.advance(first_turn / 2 + 0.005)
        expect(game.scene()).to_equal("smooth_sailing")
        game.advance(first_turn)
        expect(game.scene()).to_equal("safety_car")
        expect(game).to_have_played("mystery_tick")

    def it_pays_the_sponsor_money(game):
        racing(game)
        before = game.player.score
        decided(game, "racing_gods_sponsor")
        expect(game.player.score - before).to_equal(25000)
        expect(game).to_have_played("racing_gods_sponsor")
        expect(game).to_have_played("cash_register")
        expect(game.scene()).to_equal("sponsor")

    def it_shows_the_safety_car_coming(game):
        racing(game)
        decided(game, "racing_gods_safety_car")
        expect(game.scene()).to_equal("safety_car")

    def it_sends_a_safety_car(game):
        racing(game)
        game.post("racing_gods_safety_car")
        game.drain()
        expect(game.player.ball).to_equal(1)
        expect(game.machine.ball_saves["safety_car"].is_enabled).to_be_false()

    def it_slipstreams_to_2x(game):
        racing(game)
        game.post("racing_gods_slipstream")
        expect(game.player.multiplier).to_equal(2)
        game.advance(20)
        game.post("racing_gods_slipstream")       # the 30 seconds start over
        game.advance(20)
        expect(game.player.multiplier).to_equal(2)
        game.advance(11)
        expect(game.player.multiplier).to_equal(1)

    def it_shows_each_gift_and_wear_and_tear_as_it_lands(game):
        racing(game)
        for fate, picture in (
            ("green_flag_smooth_sailing", "smooth_sailing"),
            ("racing_gods_slipstream", "slipstream"),
            ("green_flag_degrade_tires", "wear"),
            ("green_flag_degrade_all", "wear"),
            ("green_flag_bad_luck", "bad_luck"),
        ):
            decided(game, fate)
            expect(game.scene()).to_equal(picture)

    def it_shows_the_red_flag_for_a_wreck(game):
        racing(game)
        decided(game, "green_flag_under_red")
        expect(game.scene()).to_equal("under_red")

    def it_lights_the_outlane_save_with_a_heart_of_a_champion(game):
        racing(game)
        decided(game, "racing_gods_heart")
        expect(game.player.is_outlane_save_lit).to_equal(1)
        expect(game.lights("l_outlane_bottom1")).to_be_on()
        expect(game).to_have_played("racing_gods_heart")
        expect(game.scene()).to_equal("heart")

    def it_pays_the_sponsor_for_a_heart_already_lit(game):
        racing(game)
        game.player.is_outlane_save_lit = 1
        before = game.player.score
        decided(game, "racing_gods_heart")
        expect(game).not_to_have_posted("racing_gods_heart")
        expect(game.player.score - before).to_equal(25000)

    def it_kills_the_flippers_on_bad_luck(game):
        racing(game)
        game.post("green_flag_bad_luck")
        expect(game.mode("green_flag")).to_be_stopped()
        expect(game.machine.flippers["left_flipper"].is_enabled).to_be_false()
        for light in ("l_loop01", "l_pit_fuel"):
            expect(game.lights(light)).to_have_color(RED)

        game.drain(is_saved=False)
        expect(game.machine.flippers["left_flipper"].is_enabled).to_be_true()
        expect(game.machine.lights["l_loop01"].current_color()).not_to_equal((255, 0, 59))


def describe_the_backfire_skill_shot():
    def it_fills_everything_and_drops_the_green_flag(game):
        plunged(game)
        game.mode("pit_stop").stop()      # ball 1's pit stop pays it too: see test_pit_stop
        game.advance()
        expect(game).to_be_flashing("l_swerve1")
        game.switch("s_hole_backfire")
        expect(game.player.score).to_equal(25000)
        expect(game.player.level_fuel).to_equal(2)
        expect(game.player.luxury_chain).to_equal(1)
        expect(game.mode("green_flag")).to_be_running()

    def it_is_only_for_the_balls_launch(game):   # not a save's ball, or a multiball's
        in_the_pit(game)
        game.machine.playfield.add_ball(player_controlled=True)
        game.advance(3)
        plunge(game)

        game.switch("s_hole_backfire")

        expect(game).not_to_have_posted("skill_backfire_hit")
        expect(game.mode("green_flag")).to_be_stopped()

    def it_counts_with_one_other_switch_first(game):
        plunged(game)
        game.switch("s_swerve1")
        game.switch("s_hole_backfire")
        expect(game).to_have_posted("skill_backfire_hit", times=1)

    def it_is_missed_off_two_other_switches_first(game):
        plunged(game)
        game.switch("s_swerve1")
        game.switch("s_swerve2")
        game.switch("s_hole_backfire")
        expect(game).not_to_have_posted("skill_backfire_hit")
        expect(game.mode("green_flag")).to_be_stopped()

    def it_lasts_7_seconds(game):
        plunged(game)
        game.advance(7)
        game.switch("s_hole_backfire")
        expect(game.player.score).to_equal(10)
        expect(game.mode("green_flag")).to_be_stopped()

    def it_waits_for_a_launch_that_rolled_back(game):
        plunged(game)
        game.switch("s_shooter_lane", state="active")   # it never made it out
        game.advance(0.5)
        expect(game).to_have_posted("ball_rolled_back", times=1)
        plunge(game)
        game.switch("s_hole_backfire")
        expect(game).to_have_posted("skill_backfire_hit", times=1)


def describe_off_the_line():
    def _to_the_window(game):
        """Ball 2, in the shooter lane under green, as the window opens."""
        racing(game)
        game.drain(is_saved=False)
        game.advance(1.5)                           # in the lane a moment
        game.switch("s_flipper1")                   # off the grid
        opened = game.times_posted("off_the_line_open")
        while game.times_posted("off_the_line_open") == opened:
            game.advance(0.05)

    def it_pays_for_a_plunge_on_the_ding(game):
        _to_the_window(game)
        before = game.player.score
        game.advance(0.3)
        plunge(game)
        expect(game.player.score - before).to_equal(25000)
        expect(game.player.luxury_chain).to_equal(1)
        expect(game.screen()).to_equal(["Off the line!", "SKILL SHOT  25,000", HINT])

        game.advance(3.5)
        expect(game.scene()).to_equal("green_flag")
        expect(game).not_to_have_posted("off_the_line_late")

    def it_pays_for_the_backfire_hole_on_the_ding(game):   # a plunge the lane didn't see
        _to_the_window(game)
        game.advance(0.3)

        game.switch("s_hole_backfire")

        expect(game).to_have_posted("off_the_line_hit", times=1)
        expect(game.player.luxury_chain).to_equal(1)
        expect(game.screen()).to_equal(["Off the line!", "SKILL SHOT  25,000", HINT])

    def it_calls_a_late_one(game):
        _to_the_window(game)
        game.advance(1)
        expect(game).to_have_posted("off_the_line_late", times=1)
        before = game.player.score
        plunge(game)
        expect(game.player.score).to_equal(before)

    def context_with_a_ball_that_isnt_the_launch():   # a save's, or a multiball's
        def _in_the_window(game):
            """Under green again in play, with another ball in the lane as the window opens."""
            racing(game)
            game.post("pit_required_fuel")
            game.machine.playfield.add_ball(player_controlled=True)
            game.advance(3)
            game.switch("s_pit_fuel")                  # under green, counting down at once
            opened = game.times_posted("off_the_line_open")
            while game.times_posted("off_the_line_open") == opened:
                game.advance(0.05)

        def it_doesnt_pay(game):
            _in_the_window(game)
            before = game.player.score
            game.advance(0.3)

            plunge(game)

            expect(game.player.score).to_equal(before)
            expect(game).not_to_have_posted("off_the_line_hit")

        def it_doesnt_call_it_late(game):
            _in_the_window(game)

            game.advance(1)

            expect(game).not_to_have_posted("off_the_line_late")

        def it_shuts_the_window_for_the_backfire_hole_too(game):
            _in_the_window(game)
            game.advance(0.3)
            plunge(game)

            game.switch("s_hole_backfire")

            expect(game).not_to_have_posted("off_the_line_hit")

    def it_says_nothing_about_an_early_one(game):
        racing(game)
        game.drain(is_saved=False)
        game.settle()
        plunge(game)
        game.advance(6)
        expect(game).not_to_have_posted("off_the_line_hit")
        expect(game).not_to_have_posted("off_the_line_late")


def describe_the_multiplier():
    def it_lights_2x_for_two_good_laps_in_a_row(game):
        racing(game)
        lap(game, seconds=8)
        before = game.player.score
        lap(game, seconds=8)
        # this one still paid 1X
        expect(game.player.score - before).to_equal(50 + 500 + 50 + 25000 + 5000)
        expect(game.player.multiplier).to_equal(2)
        game.advance(1.5)                         # its inserts climb to it
        expect(game.lights("l_multiplier2")).to_be_on()
        expect(game.lights("l_multiplier1")).to_be_off()

        lap(game, seconds=8)                      # and at 2X a lap counts twice
        expect(game.player.lap_count).to_equal(4)
        # 2 a lap (the lane and the lap), and this one's lap twice
        expect(game.player.grooveline_chain).to_equal(7)

    def it_doesnt_for_good_laps_apart(game):
        racing(game)
        game.random("green_flag_smooth_sailing")    # the Racing Gods' Slipstream would light 2X
        lap(game, seconds=8)
        lap(game)
        lap(game, seconds=8)
        expect(game.player.multiplier).to_equal(1)

    def it_lasts_30_seconds(game):
        racing(game)
        game.post("multiplier_step")
        game.advance(29)
        expect(game.player.multiplier).to_equal(2)
        game.advance(2)
        expect(game.player.multiplier).to_equal(1)
        expect(game).to_have_played("multiplier_lost")

    def it_steps_to_5x_and_starts_the_time_over(game):
        racing(game)
        game.post("multiplier_step")
        game.advance(20)
        game.post("red_line_checkered_flag")
        expect(game.player.multiplier).to_equal(5)
        game.advance(20)
        expect(game.player.multiplier).to_equal(5)
        game.advance(11)
        expect(game.player.multiplier).to_equal(1)

    def it_ends_in_the_pit(game):
        racing(game)
        game.post("multiplier_step")
        game.post("pit_required_fuel")
        expect(game.player.multiplier).to_equal(1)

    def it_lights_2x_for_5_swerves_in_a_multiball(game):
        racing(game)
        game.switch("s_swerve1", times=5)
        expect(game.player.multiplier).to_equal(1)
        game.post("luxury_qualifier_hit")
        game.switch("s_swerve1", times=4)
        expect(game.player.multiplier).to_equal(1)
        game.switch("s_swerve2")
        expect(game.player.multiplier).to_equal(2)

    def it_counts_the_swerves_of_each_multiball_on_its_own(game):
        racing(game)
        game.post("luxury_qualifier_hit")
        game.advance(8)
        game.switch("s_swerve1", times=4)
        game.machine.multiballs["luxury"].stop()
        game.drain()                              # Luxury's over
        expect(game.mode("luxury")).to_be_stopped()

        game.post("grooveline_qualifier_hit")
        game.switch("s_swerve1")
        expect(game.player.multiplier).to_equal(1)

    def it_says_so_as_it_goes_up(game):
        racing(game)
        before = chimes(game)
        game.post("multiplier_step")              # 2X
        expect(game.overlays("apron")).to_contain("multiplier_2x")
        expect(game.images()).to_contain("multiplier-2x")
        expect(game).to_have_played("multiplier_2x", times=1)

        game.advance(0.4)                         # its inserts climb, a chime each
        expect(chimes(game, before)).to_equal([1, 1, 0])

        game.advance(1.5)                         # then the one lit flashes, and stays
        expect(game.lights("l_multiplier2")).to_be_on()
        expect(game.lights("l_multiplier1")).to_be_off()

        game.advance(1.5)
        expect(game.overlays("apron")).not_to_contain("multiplier_2x")

    def it_climbs_all_three_for_5x(game):
        racing(game)
        game.post("multiplier_step")
        game.advance(3)
        before = chimes(game)
        game.post("backfire_complete")
        expect(game.images()).to_contain("multiplier-5x")
        expect(game).to_have_played("multiplier_5x", times=1)

        game.advance(0.5)
        expect(chimes(game, before)).to_equal([1, 1, 1])

        game.advance(1.5)
        expect(game.lights("l_multiplier3")).to_be_on()
        expect(game.lights("l_multiplier2")).to_be_off()

    def it_waits_for_a_super_jackpots_own_moment(game):
        racing(game)
        game.post("luxury_super_jackpot")
        expect(game.player.multiplier).to_equal(2)
        expect(game.overlays("apron")).not_to_contain("multiplier_2x")

        game.advance(1.5)                         # the chimes roll, then its callout
        expect(game).to_have_played("super_jackpot")
        expect(game).not_to_have_played("multiplier_2x")

        game.finish_sound("super_jackpot")
        expect(game.overlays("apron")).to_contain("multiplier_2x")
        expect(game).to_have_played("multiplier_2x", times=1)

    def it_says_nothing_more_at_5x(game):
        racing(game)
        game.post("multiplier_step")
        game.post("multiplier_step")
        game.post("red_line_checkered_flag")
        game.advance(1.5)
        game.finish_sound("super_jackpot")
        expect(game.player.multiplier).to_equal(5)
        expect(game).to_have_played("multiplier_5x", times=1)


def chimes(game, before=(0, 0, 0)):
    """How many times each chime has rung, low to high, since `before` (what this said then)."""
    rung = [game.coils(f"c_chime{side}").pulses for side in (1, 2, 3)]
    return [now - then for now, then in zip(rung, before, strict=True)]

def describe_the_outlane_save():
    def it_lights_when_grand_completes(game):
        racing(game)
        game.switch("s_target_save", times=5)
        expect(game.player.is_outlane_save_lit).to_equal(1)

    @pytest.mark.parametrize("outlane", ["s_outlane1", "s_outlane2"])
    def it_kicks_out_another_ball(game, outlane):
        racing(game)
        game.player.is_outlane_save_lit = 1
        game.switch(outlane)
        expect(game).to_have_posted("outlane_save_redeemed", times=1)
        expect(game.player.is_outlane_save_lit).to_equal(0)

        game.advance(5)
        game.drain()                              # the one that went down the outlane
        expect(game.player.ball).to_equal(1)
        game.drain()
        expect(game.player.ball).to_equal(2)

    def it_keeps_for_another_day_on_a_center_drain(game):
        racing(game)
        game.player.is_outlane_save_lit = 1
        game.drain(is_saved=False)
        expect(game.player.ball).to_equal(2)
        expect(game.player.is_outlane_save_lit).to_equal(1)

    def it_saves_nothing_unlit(game):
        racing(game)
        game.switch("s_outlane2")
        expect(game).not_to_have_posted("outlane_save_redeemed")
        expect(game).to_have_played("welp", times=1)
        game.drain()
        expect(game.player.ball).to_equal(2)

    def it_keeps_while_something_else_saves_the_ball(game):
        racing(game)
        game.player.is_outlane_save_lit = 1
        game.post("racing_gods_safety_car")
        game.switch("s_outlane2")
        expect(game.player.is_outlane_save_lit).to_equal(1)

    def it_ignores_the_left_outlane_while_its_switch_is_broken(game):
        racing(game)
        game.machine.variables.set("is_left_lanes_working", 0)
        game.player.is_outlane_save_lit = 1
        game.switch("s_outlane1")
        expect(game.player.is_outlane_save_lit).to_equal(1)


def describe_the_left_lanes_while_theyre_bridged():   # production: they fire after coils
    @pytest.mark.parametrize("lane", ["s_inlane1", "s_outlane1"])
    def it_scores_nothing_in_the_pit(game, lane):
        in_the_pit(game)
        game.machine.variables.set("is_left_lanes_working", 0)
        before = game.player.score

        game.switch(lane)

        expect(game.player.score).to_equal(before)

    @pytest.mark.parametrize("lane", ["s_inlane1", "s_outlane1"])
    def it_scores_nothing_under_green(game, lane):
        racing(game)
        game.machine.variables.set("is_left_lanes_working", 0)
        before = game.player.score

        game.switch(lane)

        expect(game.player.score).to_equal(before)

    def it_scores_the_right_lanes(game):
        racing(game)
        game.machine.variables.set("is_left_lanes_working", 0)
        before = game.player.score

        game.switch("s_inlane2")

        expect(game.player.score - before).to_equal(150)


def describe_tune_up():
    def it_fills_something_low(game):
        in_the_pit(game)
        game.player.level_lube = 1
        game.random("lube")
        game.switch("s_inlane1")
        expect(game.player.level_lube).to_equal(2)
        expect(game.mode("green_flag")).to_be_stopped()
        game.switch("s_inlane1")                  # and the last one is racing
        expect(game.mode("green_flag")).to_be_running()

    def it_waits_for_its_switch_to_be_fixed(game):
        in_the_pit(game)
        game.machine.variables.set("is_left_lanes_working", 0)
        game.switch("s_inlane1")
        expect(game.player.level_fuel).to_equal(1)


def describe_the_extra_ball():
    def it_lights_with_4_more_hits_once_prix_is_lit(game):
        racing(game)
        game.switch("s_target_bonus", times=4)
        expect(game.player.prix_chain).to_equal(4)
        expect(game.player.awareness_chain).to_equal(0)
        expect(game.lights("l_prix1")).to_be_on()

        game.switch("s_target_bonus", times=3)
        expect(game.lights("l_prix3")).to_be_off()
        expect(game.lights("l_prix4")).to_be_on()
        game.switch("s_inlane2")
        expect(game.player.extra_balls).to_equal(0)

        game.switch("s_target_bonus")
        expect(game.scene()).to_equal("extra_ball")
        game.switch("s_inlane2")
        expect(game.player.extra_balls).to_equal(1)
        expect(game).to_have_played("extra_ball")

    def it_says_so_when_its_collected(game):
        racing(game)
        game.switch("s_target_bonus", times=8)
        game.switch("s_inlane2")
        expect(game.scene()).to_equal("extra_ball_collected")
        expect(game.screen()).to_equal(["Extra Ball!", HINT])

        game.advance(3)                           # and the lit one doesn't come back
        expect(game.scene()).to_equal("green_flag")

    def it_lights_the_inlane_until_its_collected(game):
        racing(game)
        game.switch("s_target_bonus", times=8)
        expect(game.lights("l_outlane_top2")).to_be_on()
        game.switch("s_inlane2")
        expect(game.lights("l_outlane_top2")).to_be_off()

    def it_stays_lit_for_the_next_ball(game):
        racing(game)
        game.switch("s_target_bonus", times=8)
        game.drain(is_saved=False)
        game.advance(10)
        expect(game.player.ball).to_equal(2)
        expect(game.lights("l_outlane_top2")).to_be_on()

    def it_starts_over_in_the_oil_slick(game):
        racing(game)
        game.switch("s_target_bonus", times=7)
        drop_in(game, "prix")
        expect(game.player.awareness_chain).to_equal(0)

    def it_comes_once_a_game(game):
        racing(game)
        for _ in range(2):
            game.switch("s_target_bonus", times=8)
            game.switch("s_inlane2")
        expect(game.player.extra_balls).to_equal(1)
