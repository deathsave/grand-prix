"""Attract: the apron, the lights and the music while the machine waits for a driver."""

from vukery.testing import expect

from modes.tips.tips import TIPS


def _typed(game):
    game.advance(9)
    return game.screen()


def describe_the_apron():
    def it_shows_the_high_scores_first(game):
        game.advance(1)
        expect(game.scene()).to_equal("splash")
        expect(game.screen()).to_contain("DS: 1,000,000")
        expect(game.screen()).to_contain("3rd: RIX (150,000)")
        expect(game.screen()).to_contain("DS: 2 Shifts")

    def it_goes_on_to_the_tips_and_round_again(game):
        game.advance(16)
        expect(game.scene()).to_equal("tip")
        expect(game.images()).to_contain("green-flag-background")
        expect(game.screen()).to_contain("Get Under Green")

        game.advance(10 * len(TIPS))
        expect(game.scene()).to_equal("splash")

    def it_turns_with_the_flippers(game):
        game.advance(1)
        game.switch("s_flipper2")
        expect(game).to_have_played("whoosh")
        expect(_typed(game)).to_contain("Get Under Green")
        game.switch("s_flipper2")
        expect(_typed(game)).to_contain("Back... Fire... Pops! Alright?")

        game.switch("s_flipper1", times=3)
        expect(_typed(game)).to_contain("Replay")

    def it_types_a_word_at_a_time(game):
        game.advance(1)
        game.switch("s_flipper2")
        expect(game.screen()).to_contain("Get_")
        game.advance(0.15)
        expect(game.screen()).to_contain("Get Under_")

    def it_says_what_a_replay_takes_now(game):
        game.machine.variables.set("replay_score", 720000)
        game.advance(1)
        game.switch("s_flipper1")
        expect(_typed(game)).to_contain("Beat 720,000 for an extra ball!")

    def it_flashes_for_pure_evil(game):
        game.advance(1)
        game.switch("s_flipper1", times=2)
        expect(game.scene()).to_equal("evil_tip")

    def it_makes_way_for_a_game_and_comes_back(game):
        game.start_game()
        expect(game.scene()).to_equal("pit")
        game.machine.game.end_game()
        game.advance(15)
        expect(game.scene()).to_equal("splash")


def describe_the_music():
    def it_plays_then_waits_a_while(game):
        game.advance(1)
        expect(game).to_have_played("the_distance", times=1)
        game.advance(24 * 60)
        expect(game).to_have_played("the_distance", times=2)

    def it_stops_for_a_game(game):
        game.advance(1)
        game.start_game()
        playing = [message["sound"] for message in game.machine.media.playing()]
        expect(playing).not_to_contain("the_distance")


def describe_the_lights():
    def it_counts_the_signals_down(game):
        game.advance(1.1)
        expect(game.lights("l_signal1")).to_be_on()
        expect(game.lights("l_signal2")).to_be_off()
        game.advance(1)
        expect(game.lights("l_signal2")).to_be_on()

    def it_moves_everything_it_plays_with(game):
        show = game.mode("attract_lights").show
        lit = {change.target for step in show.steps() for change in step.lights}
        rest = {light.name for light in game.machine.light_groups["tag_lights"]} - lit
        alone = {"l_shoot_again", "l_backbox_shoot_again", "l_backbox_tilt", "l_backbox_game_over"}
        expect(rest).to_equal(alone)

    def it_hands_them_back_to_the_game(game):
        game.advance(6)
        game.start_game()
        expect(game.lights("l_signal4")).to_be_off()
