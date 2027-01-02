"""Pit Stop: the first ball's hurry-up, from the plunge to getting under green."""

from playing import arrived, in_lane, plunge, plunged
from vukery.testing import expect


def describe_pit_stop():
    def it_counts_down_from_the_first_plunge(game):
        plunged(game)
        arrived(game)
        expect(game.mode("pit_stop")).to_be_running()
        expect(game.scene()).to_equal("pit_stop")
        expect(game.screen()).to_contain("Pit Stop!")
        expect(game).to_have_played("pit_stop", times=1)

    def it_keeps_its_clock_over_the_pit(game):
        plunged(game)
        game.advance(2.5)
        expect(game.scene()).to_equal("pit")
        expect(game.screen()).to_contain("PIT STOP  46,250")    # 2.5 seconds down

    def it_pays_whats_left_for_getting_under_green(game):
        plunged(game)
        game.advance(9.9)
        before = game.player.score

        game.switch("s_pit_fuel")                 # full: under green

        points = game.last_posted("pit_stop_made")["points"]
        expect(points).to_be_close_to(35000, within=200)
        expect(game.player.score - before).to_equal(100 + points)
        expect(game).to_have_played("pit_done", times=1)
        expect(game.mode("pit_stop")).to_be_stopped()

    def it_runs_out_after_30_seconds(game):
        plunged(game)
        game.machine.ball_saves["ball_start"].disable()
        game.advance(31)
        expect(game.mode("pit_stop")).to_be_stopped()

        game.switch("s_pit_fuel")

        expect(game).not_to_have_posted("pit_stop_made")

    def it_is_lost_to_a_drain_the_ball_save_puts_back(game):
        plunged(game)
        game.advance(5)

        game.drain()

        expect(game.mode("pit_stop")).to_be_stopped()
        expect(game.player.ball).to_equal(1)            # the ball was saved

        game.switch("s_pit_fuel")

        expect(game).not_to_have_posted("pit_stop_made")

    def it_pays_nothing_under_green_as_its_clock_runs_out(game):
        plunged(game)
        game.machine.ball_saves["ball_start"].disable()
        game.advance(29.9)

        game.mode("pit_stop").stop()                       # the same moment
        game.machine.events.post("green_flag")
        game.advance()

        expect(game.mode("green_flag")).to_be_running()
        expect(game).not_to_have_posted("pit_stop_made")

    def it_pays_the_backfire_skill_shot_too(game):   # the fastest pit stop there is
        plunged(game)
        game.advance(3)
        before = game.player.score

        game.switch("s_hole_backfire", state="active")
        game.advance(1)

        expect(game.mode("pit_stop")).to_be_stopped()
        expect(game).to_have_posted("pit_stop_made", times=1)
        # the skill shot, and the pit stop's 45,500 at 3 s in
        expect(game.player.score - before).to_be_close_to(25000 + 45500, within=100)

    def it_doesnt_count_down_on_ball_2(game):
        plunged(game)
        game.advance(31)
        game.machine.ball_saves["ball_start"].disable()
        game.drain(is_saved=False)
        game.advance(2)

        plunge(game)

        expect(game).to_have_posted("pit_stop_hurry_up", times=1)    # ball 1's

    def it_counts_down_for_each_player(game):
        in_lane(game, players=2)
        plunge(game)
        game.advance(31)
        game.machine.ball_saves["ball_start"].disable()
        game.drain(is_saved=False)
        game.advance(2)

        plunge(game)                              # player 2's first ball

        expect(game).to_have_posted("pit_stop_hurry_up", times=2)
