"""Attract: the apron, the lights and the music while the machine waits for a driver."""

import pytest
from playing import pictures
from vukery.testing import expect

from modes.shared.tips import TIPS
from modes.tips.mode import TIP_FOR, WORD_EVERY


def _typed(game):
    game.advance(9)
    return game.screen()


def _words(page):
    return [item.text for item in page.draws if hasattr(item, "text")]


def _high_scores(game):
    """Past the animation, to the first page."""
    game.advance(12.1)


def describe_the_apron():
    def it_begins_with_death_saves_animation_and_the_music(game):
        expect(game.scene()).to_equal("death_save")
        expect(game).to_have_played("the_distance", times=1)
        game.advance(11)
        expect(game.scene()).to_equal("death_save")
        game.advance(2)
        expect(game.scene()).to_equal("splash")

    def it_lets_a_flipper_skip_the_animation(game):
        game.advance(1)
        game.switch("s_flipper2")
        expect(game.scene()).to_equal("splash")
        game.advance(12)
        expect(game.scene()).to_equal("splash")           # its own 15 s, not the animation's

    def it_shows_the_high_scores_next(game):
        _high_scores(game)
        expect(game.scene()).to_equal("splash")
        expect(game.screen()).to_contain("DS: 1,000,000")
        expect(game.screen()).to_contain("3rd: RIX (150,000)")
        expect(game.screen().count("Nobody yet")).to_equal(3)     # laps, shifts and the record

    def it_names_the_champs_once_there_are_any(game):
        tables = game.machine.modes["high_score"].tables
        tables["lap_count"], tables["shift_count"] = [("RYE", 12)], [("DS", 4)]
        _high_scores(game)
        expect(game.screen()).to_contain("RYE: 12 Laps")
        expect(game.screen()).to_contain("DS: 4 Shifts")

    def it_names_the_lap_record_with_its_time(game):
        game.machine.modes["high_score"].tables["best_lap"] = [("RIX", 7900)]
        _high_scores(game)
        expect(game.screen()).to_contain("RIX: 7.9 s")

    def it_goes_on_to_the_tips_and_round_again(game):
        _high_scores(game)
        game.advance(16)
        expect(game.scene()).to_equal("tip")
        expect(pictures(game)).to_contain("green-flag-background")
        expect(game.screen()).to_contain("Get Under Green")

        game.advance(TIP_FOR * len(TIPS))
        expect(game.scene()).to_equal("splash")

    def it_turns_with_the_flippers(game):
        _high_scores(game)
        game.switch("s_flipper2")
        expect(game).to_have_played("whoosh")
        expect(_typed(game)).to_contain("Get Under Green")
        game.switch("s_flipper2")
        expect(_typed(game)).to_contain("Lost out there?")

        game.switch("s_flipper1", times=3)
        expect(_typed(game)).to_contain("Pure Evil")              # round to the last

    @pytest.mark.parametrize(("flipper", "side"), [("s_flipper2", 1), ("s_flipper1", -1)])
    def it_slides_in_from_the_flippers_side(game, flipper, side):
        _high_scores(game)
        game.switch(flipper)
        game.advance(9)

        game.switch(flipper)
        game.advance(0.1)
        old, new = game.display.pages("apron")
        expect(old.dx * side).to_be_less_than(0)
        expect(new.dx * side).to_be_greater_than(0)
        expect(_words(old)).not_to_equal(_words(new))

        game.advance(0.3)
        expect(len(game.display.pages("apron"))).to_equal(1)

    def it_slides_in_from_the_right_on_its_own(game):
        _high_scores(game)
        game.advance(15)
        splash, tip = game.display.pages("apron")
        expect(splash.dx).to_be_less_than(0)
        expect(tip.dx).to_be_greater_than(0)

    def it_types_a_word_at_a_time(game):
        _high_scores(game)
        game.switch("s_flipper2")
        expect(game.screen()).to_contain("Get_")
        game.advance(WORD_EVERY)
        expect(game.screen()).to_contain("Get Under_")

    def it_tells_what_a_mode_is_and_how_to_get_to_it(game):
        _high_scores(game)
        game.switch("s_flipper2", times=6)
        expect(_typed(game)).to_contain("Hit the multiball target for 2-ball Grooveline Multiball")

    def it_flashes_for_pure_evil(game):
        _high_scores(game)
        game.switch("s_flipper1")
        expect(game.scene()).to_equal("evil_tip")

    def it_makes_way_for_a_game_and_comes_back(game):
        game.start_game()
        expect(game.scene()).to_equal("pit")
        game.machine.game.end()
        game.advance(15)
        expect(game.scene()).to_equal("death_save")

    def it_begins_with_the_music_as_a_game_ends(game):
        game.start_game()
        game.machine.game.end()
        game.advance(7.5)                # the match
        expect(game).to_have_played("the_distance", times=1)         # at power-on

        game.advance(0.6)

        expect(game.scene()).to_equal("death_save")
        expect(game).to_have_played("the_distance", times=2)

    def it_carries_on_as_attract_starts_after_the_final_scores(game):
        game.start_game()
        game.machine.game.end()
        game.advance(25)                 # the match, Death Save's 12 s, and attract at 15

        expect(game.mode("attract")).to_be_running()
        expect(game.scene()).to_equal("splash")         # not Death Save again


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

    def it_keeps_the_player_up_lights_white(game):       # the translite makes them cyan
        show = game.mode("attract_lights").show
        colors = {
            change.color
            for step in show.steps()
            for change in step.lights
            if change.target.startswith("l_backbox_player_up") and change.color != "off"
        }
        expect(colors).to_contain("ffffff")
        expect({color for color in colors if color != color[:2] * 3}).to_equal(set())

    def it_hands_them_back_to_the_game(game):
        game.advance(6)
        game.start_game()
        expect(game.lights("l_signal4")).to_be_off()
