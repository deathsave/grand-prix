"""The multiballs: what lights them, how they take turns, and their shots."""

import pytest
from playing import HINT, drop_in, lap, pictures, racing
from vukery.testing import expect

from modes.shared.arrivals import ARRIVES_IN


def _start(game, multiball, balls=2):
    """Start one, with all its balls out and its ball save over."""
    racing(game)
    game.post(f"{multiball}_qualifier_hit")
    game.advance(8)
    game.machine.multiballs[multiball].stop()
    expect(game.machine.game.balls_in_play).to_equal(balls)


def describe_the_multiball_target():
    def it_starts_grooveline_once_its_chain_is_full(game):
        racing(game)
        game.player.is_luxury_played = 1
        game.switch("s_target_multiball")
        expect(game.mode("grooveline")).to_be_stopped()

        game.random(*["green_flag_smooth_sailing"] * 3)
        for _ in range(10):
            lap(game)
            game.advance(16)                      # too slow for 2X
        expect(game.player.grooveline_chain).to_equal(10)
        expect(game).to_be_flashing("l_multiball")
        game.switch("s_target_multiball")
        expect(game.mode("grooveline")).to_be_running()
        expect(game.player.grooveline_chain).to_equal(0)
        expect(game).to_be_flashing("l_multiball")      # it's one of the shots

    def it_keeps_what_is_lit_through_the_pit(game):
        racing(game)
        game.player.grooveline_chain = 10
        game.post("pit_required_fuel")
        game.switch("s_target_multiball")
        expect(game.mode("grooveline")).to_be_stopped()
        game.post("green_flag")
        game.switch("s_target_multiball")
        expect(game.mode("grooveline")).to_be_running()

    def it_plays_luxury_first_then_grooveline(game):
        racing(game)
        game.player.luxury_chain = 10
        game.player.grooveline_chain = 10
        game.switch("s_target_multiball")
        expect(game.mode("luxury")).to_be_running()
        expect(game.mode("grooveline")).to_be_stopped()

        game.advance(14)
        game.drain()
        expect(game.mode("luxury")).to_be_stopped()
        expect(game.mode("grooveline")).to_be_running()
        expect(game.machine.game.balls_in_play).to_equal(2)

    def it_plays_luxury_the_moment_grooveline_is_over_once_its_full(game):
        racing(game)
        game.player.grooveline_chain = 10
        game.switch("s_target_multiball")
        expect(game.mode("grooveline")).to_be_running()
        game.player.luxury_chain = 10                 # filled during Grooveline

        game.advance(14)
        game.drain()

        expect(game.mode("grooveline")).to_be_stopped()
        expect(game.mode("luxury")).to_be_running()

    def it_plays_nothing_next_after_a_tilt(game):
        racing(game)
        game.player.grooveline_chain = 10
        game.switch("s_target_multiball")
        game.player.luxury_chain = 10
        game.advance(14)

        game.switch("s_tilt", times=3, every=1)
        game.drain()
        game.drain()

        expect(game.mode("grooveline")).to_be_stopped()
        expect(game).not_to_have_posted("luxury_qualifier_hit")

    def it_plays_luxury_once(game):
        racing(game)
        game.player.luxury_chain = 10
        game.player.is_luxury_played = 1
        game.switch("s_target_multiball")
        expect(game.mode("luxury")).to_be_stopped()


def describe_every_multiball():
    @pytest.mark.parametrize("name", ["grooveline", "luxury", "grand_prix"])
    def it_ends_with_one_ball_left(game, name):
        balls = 3 if name == "grand_prix" else 2
        _start(game, name, balls)
        expect(game).not_to_be_playing("blinding_lights")
        for _ in range(balls - 1):
            game.drain()
        expect(game.mode(name)).to_be_stopped()
        expect(game.player.get(f"is_{name}_played")).to_equal(1)
        expect(game.machine.game.balls_in_play).to_equal(1)
        expect(game.player.ball).to_equal(1)
        game.advance(7)
        expect(game).to_be_playing("blinding_lights")

    @pytest.mark.parametrize("name", ["grooveline", "luxury", "grand_prix"])
    def it_never_needs_the_pit(game, name):   # the Racing Gods, say, or the drop target
        _start(game, name, 3 if name == "grand_prix" else 2)
        game.player.level_fuel = 1

        game.post("green_flag_degrade_all")
        game.post("pure_evil_beaten")

        expect(game.mode("green_flag")).to_be_running()
        expect(game).not_to_have_posted("pit_required")
        expect(game.player.level_fuel).to_equal(1)

    def it_wears_things_down_all_the_same(game):
        _start(game, "luxury")
        game.player.level_tires = 2

        game.post("green_flag_degrade_all")

        expect(game.player.level_tires).to_equal(1)

    def it_lets_the_next_wear_out_send_it_to_the_pit_once_its_over(game):
        _start(game, "luxury")
        game.player.level_fuel = 1
        game.post("green_flag_degrade_fuel")
        game.drain()

        game.post("green_flag_degrade_fuel")

        expect(game.mode("green_flag")).to_be_stopped()
        expect(game).to_have_posted("pit_required_fuel", times=1)

    def it_gives_balls_back_at_first(game):
        racing(game)
        game.post("luxury_qualifier_hit")
        game.advance(5)
        game.drain()
        expect(game.mode("luxury")).to_be_running()
        expect(game).to_have_posted("multiball_luxury_shoot_again", times=1)


def describe_the_callouts():
    @pytest.mark.parametrize("multiball", ["grooveline", "luxury"])
    def it_says_when_one_is_ready(game, multiball):
        racing(game)
        setattr(game.player, f"{multiball}_chain", 10)
        game.advance(1)
        expect(game).to_have_played(f"{multiball}_multiball_ready", times=1)


def describe_grooveline():
    def it_counts_as_completed_with_its_super_jackpot(game):
        _start(game, "grooveline")
        game.switch("s_grooveline", times=10)
        expect(game.player.multiballs_completed).to_equal(1)

    def it_doesnt_count_the_hit_that_starts_it_as_a_shot(game):
        racing(game)
        game.player.grooveline_chain = 10
        game.switch("s_target_multiball")         # one of its shots
        expect(game.mode("grooveline")).to_be_running()
        expect(game.mode("grooveline").hits).to_equal(0)
        expect(game).not_to_have_posted("grooveline_jackpot")

    def it_pays_more_each_time_then_a_super_jackpot(game):
        _start(game, "grooveline")
        game.machine.variables.set("replay_score", 10_000_000)     # or it would cover the last one
        for hit in range(9):
            before = game.player.score
            game.switch("s_target_multiball")
            expect(game.player.score - before).to_equal(30000 + 5000 * hit)
            expect(game.scene()).to_equal("grooveline_jackpot")
            expect(pictures(game)).to_equal(["jackpot"])
        expect(game.lights("l_grooveline10")).to_be_on()

        before = game.player.score
        game.switch("s_target_multiball")
        expect(game.player.score - before).to_equal(250000)
        expect(pictures(game)).to_equal(["super-jackpot"])
        expect(game.player.is_grooveline_super).to_equal(1)
        game.advance(2)
        expect(game).to_have_played("super_jackpot")

        game.switch("s_target_multiball")
        expect(game).to_have_posted("grooveline_super_jackpot", times=1)

    def it_holds_the_multiplier_until_it_ends(game):
        _start(game, "grooveline")
        game.switch("s_target_multiball", times=10)
        game.advance(40)
        expect(game.player.multiplier).to_equal(2)
        game.drain()
        expect(game.player.multiplier).to_equal(1)
        expect(game.player.is_grooveline_boosted).to_equal(0)


def describe_luxury():
    def it_pays_500_on_the_pops(game):
        _start(game, "luxury")
        before = game.player.score
        game.switch("s_pop1")
        expect(game.player.score - before).to_equal(500)

    def it_collects_six_shots(game):
        _start(game, "luxury")
        for switch in ("s_target_bonus", "s_hole_prix", "s_spinner", "s_hole_grand"):
            before = game.player.score
            game.switch(switch)
            expect(game.player.score - before).to_equal(75000)
            game.switch(switch)                   # only once each, and nothing else
            expect(game.player.score - before).to_equal(75000)

        before = game.player.score
        game.switch("s_grooveline")               # not a lap: that's back at the spinner
        expect(game.player.score - before).to_equal(75000)

        before = game.player.score
        game.switch("s_target_save")
        expect(game.player.score - before).to_equal(300000)
        expect(game.player.is_luxury_super).to_equal(1)
        expect(game.player.multiplier).to_equal(2)
        game.advance(4)
        expect(game.mode("luxury")).to_be_running()
        game.advance(2)
        expect(game.mode("luxury")).to_be_stopped()

    def it_calls_out_its_start_then_the_money(game):
        _start(game, "luxury")
        starts = [sound for sound in game.sounds() if sound.startswith("luxury_start")]
        first, second = starts
        expect(["luxury_start1", "luxury_start2"]).to_contain(first)
        expect(second).to_equal("luxury_starting")

    def it_shows_a_jackpot_in_its_picture(game):
        _start(game, "luxury")
        game.switch("s_spinner")
        expect(game.scene()).to_equal("luxury_jackpot")
        expect(pictures(game)).to_equal(["jackpot"])
        expect(game.screen()).to_equal([HINT])                   # its words are in it

    def it_turns_and_zooms_the_jackpot_a_little_its_own_way(game):
        _start(game, "luxury")
        game.random(-1, 12, 0)                        # left, 1.2 degrees, no more zoom
        game.switch("s_spinner")
        (drifting,) = game.display.shaders_on("apron")
        values = dict(drifting.values)
        expect(values["turn"]).to_equal(-1.2)
        expect(values["zoom_by"]).to_equal(0)
        expect(values["seconds"]).to_equal(ARRIVES_IN)          # in blocks, dissolving in

    def it_says_its_done_after_the_super_jackpot(game):
        _start(game, "luxury")
        for switch in (
            "s_target_bonus",
            "s_hole_prix",
            "s_spinner",
            "s_hole_grand",
            "s_grooveline",
            "s_target_save",
        ):
            game.switch(switch)
        game.advance(2)                           # the chimes
        expect(game).to_have_played("super_jackpot")
        expect(game).not_to_have_played("luxury_completed")
        game.finish_sound("super_jackpot")
        expect(game).to_have_played("luxury_completed", times=1)

    def it_rains_coins_on_the_pops(game):
        _start(game, "luxury")
        before = game.player.score
        game.switch("s_pop1")
        expect(game.player.score - before).to_equal(500)


def describe_grand_prix():
    def _lock_both(game):
        racing(game)
        game.switch("s_target_save", times=5)
        drop_in(game, "grand")
        game.advance(4)
        game.switch("s_target_bonus", times=4)
        drop_in(game, "prix")
        game.advance(4)

    def it_locks_a_ball_for_grand_and_one_for_prix(game):
        _lock_both(game)
        expect(game.machine.ball_devices["bd_hole_grand"].balls).to_equal(1)
        expect(game.machine.ball_devices["bd_hole_prix"].balls).to_equal(1)
        expect(game.machine.game.balls_in_play).to_equal(1)
        expect(game.mode("grand_prix")).to_be_stopped()

    def it_shows_each_ball_locked_for_a_moment(game):
        racing(game)
        game.switch("s_target_save", times=5)
        drop_in(game, "grand")
        game.advance(1)
        expect(game.scene()).to_equal("ball_locked")

        game.advance(3)
        expect(game.scene()).not_to_equal("ball_locked")

    def it_starts_in_the_backfire_hole_with_all_three(game):
        _lock_both(game)
        drop_in(game, "backfire")
        game.advance(4)
        expect(game.mode("grand_prix")).to_be_running()
        expect(game.machine.game.balls_in_play).to_equal(3)
        expect(game.machine.playfield.balls).to_equal(3)
        expect(game.machine.ball_devices["bd_hole_grand"].balls).to_equal(0)

    def it_keeps_the_locks_and_the_balls_for_the_next_ball(game):
        _lock_both(game)
        game.drain()
        game.advance(5)
        expect(game.player.ball).to_equal(2)
        expect(game.player.grand_locked).to_equal(1)
        expect(game.machine.ball_devices["bd_hole_grand"].balls).to_equal(1)

    def it_lets_another_multiball_on_a_later_ball_have_the_balls_it_needs(game):
        _lock_both(game)
        game.drain()                              # the holes keep theirs
        game.advance(5)
        game.plunge()
        game.advance(8)
        game.post("grooveline_qualifier_hit")
        game.advance(8)
        expect(game.machine.game.balls_in_play).to_equal(2)
        holes = game.machine.ball_devices
        expect(holes["bd_hole_grand"].balls + holes["bd_hole_prix"].balls).to_equal(1)
        expect(game.player.grand_locked + game.player.prix_locked).to_equal(2)

    def it_lets_red_line_have_both(game):
        _lock_both(game)
        game.drain()
        game.advance(5)
        game.plunge()
        game.advance(8)
        game.post("red_line_qualifier_hit")
        game.advance(8)
        expect(game.machine.game.balls_in_play).to_equal(3)
        holes = game.machine.ball_devices
        expect(holes["bd_hole_grand"].balls + holes["bd_hole_prix"].balls).to_equal(0)

    def it_keeps_the_locks_but_not_the_balls_with_more_players(game):
        _lock_both(game)
        game.switch("s_start")                    # a second player
        game.drain()
        game.advance(1)
        game.drain(2)                             # the two the holes let go of
        game.advance(5)
        expect(game.player.number).to_equal(2)
        expect(game.game.players[0].grand_locked).to_equal(1)
        expect(game.machine.ball_devices["bd_hole_grand"].balls).to_equal(0)

    def it_doesnt_lock_before_grand_is_lit(game):
        racing(game)
        drop_in(game, "grand")
        game.advance(3)
        expect(game.machine.ball_devices["bd_hole_grand"].balls).to_equal(0)
        expect(game.player.grand_locked).to_equal(0)

    def it_pays_for_each_ball_held(game):
        _start(game, "grand_prix", balls=3)
        drop_in(game, "grand")
        expect(game).to_have_posted("grand_prix_jackpot", times=1)
        expect(game.lights("l_grand3")).to_be_on()
        drop_in(game, "prix")
        expect(game).to_have_posted("grand_prix_jackpot", times=2)
        before = game.player.score
        drop_in(game, "backfire")
        expect(game.player.score - before).to_equal(2500 + 500000)
        expect(game).to_have_posted("grand_prix_super_jackpot", times=1)

        game.advance(3)
        for hole in ("grand", "prix", "backfire"):
            expect(game.machine.ball_devices[f"bd_hole_{hole}"].balls).to_equal(0)

    def it_kicks_the_last_one_out_after_30_seconds(game):
        _start(game, "grand_prix", balls=3)
        drop_in(game, "grand")
        game.advance(20)
        drop_in(game, "prix")
        game.advance(31)
        expect(game.machine.ball_devices["bd_hole_prix"].balls).to_equal(0)
        expect(game.machine.ball_devices["bd_hole_grand"].balls).to_equal(1)
        expect(game).to_have_played("grand_prix_position_lost")

        game.advance(3)
        drop_in(game, "prix")                     # no second jackpot for it
        expect(game).to_have_posted("grand_prix_jackpot", times=2)

    def it_empties_the_holes_on_a_drain(game):
        _start(game, "grand_prix", balls=3)
        drop_in(game, "grand")
        game.drain()
        game.advance(1)
        expect(game.machine.ball_devices["bd_hole_grand"].balls).to_equal(0)
        expect(game.mode("grand_prix")).to_be_running()

    def it_pays_the_leader_every_lap(game):
        game.machine.variables.set("replay_score", 10_000_000)     # no replay over the scene
        _start(game, "grand_prix", balls=3)
        game.random(*["green_flag_smooth_sailing"] * 2)
        paid = []
        for _ in range(6):
            lap(game)
            paid.append(game.last_posted("grand_prix_leader_bonus")["value"])
        expect(paid).to_equal([20000, 40000, 60000, 80000, 100000, 100000])
        expect(game.screen()).to_equal(["Leader Bonus!", "100,000", HINT])


def describe_red_line():
    def _red_line(game):
        racing(game)
        for name in ("grooveline", "luxury", "grand_prix"):
            setattr(game.player, f"is_{name}_played", 1)
        expect(game).to_be_flashing("l_multiball")
        game.switch("s_hole_grand")
        game.advance(5)
        expect(game.mode("red_line")).to_be_running()

    def _rev_up(game):
        game.switch("s_slingshot1", times=10 - game.mode("red_line").tach)

    def it_takes_three_balls_and_no_music(game):
        _red_line(game)
        expect(game.machine.game.balls_in_play).to_equal(3)
        expect(game).to_be_playing("red_line_heartbeat")
        expect(game).not_to_be_playing("at_the_track")
        expect(game).not_to_be_playing("blinding_lights")

    def it_revs_on_every_switch_and_drains(game):
        _red_line(game)
        game.switch("s_spinner")
        game.switch("s_pit_fuel")
        expect(game.lights("l_backbox_match20")).to_be_on()
        expect(game.lights("l_backbox_match30")).to_be_off()
        game.advance(10)
        expect(game.lights("l_backbox_match20")).to_be_off()

    def it_scores_like_the_pit_at_the_red_line(game):
        _red_line(game)
        _rev_up(game)
        expect(game.screen()).to_contain("SHIFT!")
        game.advance(0.5)                          # its picture arrives
        expect(game.scene()).to_equal("red_line_shift")
        expect(game).to_be_flashing("l_backbox_match50")
        before = game.player.score
        game.switch("s_slingshot1")
        game.switch("s_spinner")
        game.switch("s_grooveline")               # a lap, for nothing
        expect(game.player.score - before).to_equal(30)

    def it_shifts_in_the_backfire_hole(game):
        _red_line(game)
        _rev_up(game)
        game.switch("s_hole_backfire")
        game.advance(0.1)
        expect(game.scene()).not_to_equal("red_line_shift")
        expect(game.last_posted("red_line_shift")["value"]).to_equal(250000)
        expect(game.player.shift_count).to_equal(1)
        expect(game.lights("l_signal1")).to_be_on()
        expect(game.lights("l_signal2")).to_be_off()
        expect(game).not_to_be_playing("red_line_drums")

    def it_breathes_louder_until_the_shift(game):
        def breathing():
            playing = game.machine.media.playing()
            return next(s["volume"] for s in playing if s["sound"] == "red_line_breathing")

        _red_line(game)
        calm = breathing()
        game.switch("s_slingshot1")
        one_step = breathing()
        expect(one_step).to_be_greater_than(calm)

        game.advance(10)                          # the tach loses one, but it doesn't calm down
        expect(breathing()).to_equal(one_step)

        _rev_up(game)
        at_the_red_line = breathing()
        expect(at_the_red_line).to_be_greater_than(one_step)
        game.switch("s_slingshot1", times=5)      # the bell: no closer to a shift
        expect(breathing()).to_equal(at_the_red_line)

        game.switch("s_hole_backfire")
        expect(breathing()).to_equal(calm)

    def it_keeps_breathing_however_long_it_takes(game):
        _red_line(game)
        game.switch("s_slingshot1", times=250)
        game.advance(120)
        expect(game).to_be_playing("red_line_breathing")

    def it_ends_in_the_checkered_flag(game):
        _red_line(game)
        for _ in range(4):
            _rev_up(game)
            game.switch("s_hole_backfire")
        expect(game.last_posted("red_line_shift")["value"]).to_equal(1_000_000)
        expect(game.lights("l_signal4")).to_be_on()

        game.switch("s_grooveline")
        game.switch("s_hole_grand")
        expect(game).not_to_have_posted("red_line_checkered_flag")
        before = game.player.score
        game.switch("s_hole_prix")
        expect(game.player.score - before).to_equal(500 + 2_000_000)
        expect(game.lights("l_signal1")).to_be_off()

    def it_blinks_the_final_runs_shots_until_theyre_made(game):
        _red_line(game)
        expect(game).not_to_be_flashing("l_grand1", within=0.5)
        for _ in range(4):
            _rev_up(game)
            game.switch("s_hole_backfire")
        expect(game).to_be_flashing("l_grand1", within=0.5)

        game.switch("s_hole_grand")
        expect(game).not_to_be_flashing("l_grand1", within=0.5)
        expect(game.lights("l_grand1")).to_be_on()
        expect(game).to_be_flashing("l_prix4", within=0.5)

    def it_beats_in_the_shaker(game):
        _red_line(game)
        shaker = game.machine.coils["c_shaker_motor"]
        before = shaker.pulses
        game.advance(1.4286 * 6)
        expect(shaker.pulses - before).to_equal(12)

    def it_sends_the_driver_back_for_another_go(game):
        _red_line(game)
        game.machine.multiballs["red_line"].stop()
        game.drain(2)
        expect(game.mode("red_line")).to_be_stopped()
        expect(game.player.is_red_line_played).to_equal(1)
        expect(game.player.is_luxury_played).to_equal(1)
        expect(game.player.is_grooveline_played).to_equal(0)
        expect(game.player.is_grand_prix_played).to_equal(0)

    def it_brings_the_crowd_back_after(game):
        _red_line(game)
        expect(game).not_to_be_playing("at_the_track")
        game.machine.multiballs["red_line"].stop()
        game.drain(2)
        expect(game).to_be_playing("at_the_track")

    def it_ends_with_the_ball(game):
        _red_line(game)
        game.machine.multiballs["red_line"].stop()
        game.drain(2)
        game.player.extra_balls = 0       # a replay's
        game.drain(is_saved=False)
        expect(game.scene()).to_equal("results_board")
        game.advance(20)
        expect(game.player.ball).to_equal(2)
