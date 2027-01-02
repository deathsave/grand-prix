"""What happens once the ball, or the game, is over."""

from itertools import pairwise
from pathlib import Path

from playing import HINT, in_the_pit, pictures, plunge, plunged
from vukery.testing import expect

from modes.shared.backgrounds import WORDLESS

CHIMES = ("c_chime1", "c_chime2", "c_chime3")


def _end_game(game, score=0, players=1, match=None):
    """The game's cut short, with nothing for the bonus. ``match``: what the match draws."""
    game.start_game(players=players)
    if match:
        game.random(*match)
    for player in game.machine.game.players:
        player.score = score
    game.machine.game.end()


def _chimes(game):
    """When each chime rings from now on."""
    hits = []
    chime = game.machine.coils["c_chime1"].hw_driver
    game.machine.platform.on_driver_fired(chime, lambda _driver: hits.append(game.clock.now()))
    return hits


def describe_the_bonus():
    def _drain(game, **earned):
        in_the_pit(game)
        for name, value in earned.items():
            setattr(game.player, name, value)
        before = game.player.score
        game.drain(is_saved=False)
        return before

    def it_puts_the_board_over_a_picture_without_words(game):
        in_the_pit(game)
        game.player.lap_count = 1
        game.random("mystery-smooth")
        game.drain(is_saved=False)
        expect(game.scene()).to_equal("results_board")
        expect(pictures(game)).to_equal(["mystery-smooth"])

    def it_puts_up_a_line_for_each_thing_earned(game):
        _drain(game, luxury_lit=3, lap_count=7, multiballs_played=1)
        expect(game.scene()).to_equal("results_board")
        expect(game).to_have_played("bonus")
        expect(game).to_be_playing("pit_ambience")
        expect(game).not_to_be_playing("engine_pace")

        game.advance(13)
        board = ["Luxury  x3", "30,000", "Laps  x7", "35,000", "Multiballs  x1", "10,000"]
        for text in board:
            expect(game.screen()).to_contain(text)
        expect(game.screen()).not_to_contain("Super Jackpots  x0")

    def it_adds_the_total_then_goes_on(game):
        before = _drain(game, lap_count=7, multiballs_played=1, multiballs_completed=1)
        player = game.player
        game.advance(16)
        expect(game.screen()).to_contain("75,000")
        expect(player.score - before).to_equal(75000)
        game.advance(5)
        expect(game.player.ball).to_equal(2)

    def it_pays_the_laps_every_ball_and_the_rest_once(game):
        in_the_pit(game)
        game.player.luxury_chain = 3              # three inserts lit, on this ball
        game.player.lap_count = 2
        game.advance(0.1)
        expect(game.player.luxury_lit).to_equal(3)

        game.drain(is_saved=False)
        game.advance(30)
        expect(game.player.ball).to_equal(2)
        expect(game.player.luxury_lit).to_equal(0)
        expect(game.player.lap_count).to_equal(2)

    def it_counts_the_luxury_inserts_out(game):
        _drain(game, luxury_chain=3)
        game.advance(3.5)
        expect(game.lights("l_bonus03")).to_be_off()
        expect(game.lights("l_bonus02")).to_be_on()
        game.advance(1)
        expect(game.lights("l_bonus02")).to_be_off()

    def it_beats_five_chimes_and_a_breath_for_each_insert(game):
        _drain(game, luxury_chain=3)
        hits = _chimes(game)
        game.advance(8)
        waits = [round(after - before, 2) for before, after in pairwise(hits)]
        beat = [0.15, 0.15, 0.15, 0.15, 0.4]
        expect(waits).to_equal((beat * 3)[:-1])

    def it_counts_every_insert_out(game):
        _drain(game, luxury_chain=10)
        hits = _chimes(game)
        game.advance(12.9)                  # until just before the next ball
        expect(len(hits)).to_equal(5 * 10)
        game.advance(0.5)
        expect(game.player.ball).to_equal(2)

    def it_goes_on_at_once_with_both_flippers_once_the_totals_up(game):
        _drain(game, luxury_chain=10)
        game.advance(9)
        expect(game.screen()).to_contain("Total")
        game.switch("s_flipper1", "s_flipper2", state="active")
        game.advance(0.5)
        expect(game.player.ball).to_equal(2)

    def it_hurries_with_both_flippers(game):
        _drain(game, lap_count=7)
        game.switch("s_flipper1", "s_flipper2", state="active")
        game.advance(4)
        expect(game.player.ball).to_equal(2)

    def it_skips_a_ball_that_earned_nothing(game):
        _drain(game)
        expect(game).not_to_have_posted("bonus_start")
        game.advance(1)
        expect(game.player.ball).to_equal(2)

    def it_starts_the_next_one_with_a_clean_board(game):
        _drain(game, lap_count=7)
        game.advance(15)
        expect(game.player.ball).to_equal(2)
        game.settle()
        plunge(game)
        game.advance(8)
        game.drain(is_saved=False)
        expect([text for text in game.screen() if text]).to_equal(["End of Ball Bonus"])


def describe_rev_match():
    def it_revs_twice_then_settles_on_the_number(game):
        _end_game(game, score=10, match=(False, 40))
        game.advance(0.1)
        expect(game.scene()).to_equal("rev_match")
        expect(game).to_have_played("rev", times=1)
        game.advance(0.5)
        expect(pictures(game)).not_to_contain("match-none")

        game.advance(5)
        expect(game).to_have_played("rev", times=3)
        expect(pictures(game)).to_contain("match-40")
        expect(game.screen()).to_equal(["Rev Match", "40"])
        expect(game.lights("l_backbox_match40")).to_be_on()
        expect(game.lights("l_backbox_match50")).to_be_off()
        expect(game).not_to_have_played("you_matched")

        game.advance(5)
        expect(game.machine.game).to_be_none()

    def it_calls_out_who_matched(game):
        _end_game(game, score=120, players=2, match=(True, 20))
        game.advance(7)
        expect(pictures(game)).to_contain("match-20")
        said = [sound for sound in game.sounds() if sound.startswith(("you_matched", "name"))]
        expect(said[-3:]).to_equal(["you_matched", "name1", "name2"])

    def it_goes_all_the_way_up_for_00(game):
        _end_game(game, score=100, match=(True, 0))
        game.advance(6)
        expect(pictures(game)).to_contain("match-00")
        expect(game.lights("l_backbox_match00")).to_be_on()


def describe_high_scores():
    def it_asks_a_new_champion_for_initials(game):
        _end_game(game, score=2000000)
        game.advance(0.1)
        expect(game.scene()).to_equal("driver_initials")
        expect(game.screen()).to_contain("Grand Champion")
        game.switch("s_start", times=4)   # AAA, then END
        game.advance(0.5)
        expect(game.scene()).to_equal("driver_award")
        expect(game.screen()).to_contain("2,000,000")


    def it_picks_a_letter_the_way_of_the_flipper(game):
        _end_game(game, score=2000000)
        game.advance(0.1)
        game.switch("s_flipper2", times=2)
        expect(game.screen()).to_contain("C")
        game.switch("s_flipper1")
        expect(game.screen()).to_contain("B")

    def it_takes_initials_for_the_lap_record_and_shows_its_time(game):
        game.start_game()
        game.player.best_lap = 8400
        game.machine.game.end()
        game.advance(15)   # the bonus comes first
        expect(game.screen()).to_contain("Lap Record")
        game.switch("s_start", times=4)   # AAA, then END
        game.advance(0.5)
        expect(game.scene()).to_equal("driver_award")
        expect(game.screen()).to_contain("8.4 s")

    def it_keeps_the_faster_lap(game):
        tables = game.machine.modes["high_score"].tables
        tables["best_lap"] = [("RIX", 7900)]
        game.start_game()
        game.player.best_lap = 8400
        game.machine.game.end()
        game.advance(15)
        expect(game.screen()).not_to_contain("Lap Record")

    def it_crowns_the_first_laps_champ(game):
        game.start_game()
        game.player.lap_count = 1
        game.machine.game.end()
        game.advance(15)   # the bonus for the lap comes first
        expect(game.screen()).to_contain("Laps Champ")


def describe_replay():
    def _score(game, points):
        game.player.score = points
        game.advance(0.1)

    def it_gives_an_extra_ball_once_a_game(game):
        in_the_pit(game)
        _score(game, 499990)
        expect(game.player.extra_balls).to_equal(0)
        _score(game, 500000)
        expect(game.player.extra_balls).to_equal(1)
        expect(game.screen()).to_equal(["Replay!", "Extra ball", HINT])
        expect(game).to_have_played("replay")
        _score(game, 900000)
        expect(game.player.extra_balls).to_equal(1)

    def it_rolls_down_the_chimes_twice(game):
        in_the_pit(game)
        before = {chime: game.machine.coils[chime].pulses for chime in CHIMES}
        _score(game, 500000)
        game.advance(2)
        for chime in CHIMES:
            expect(game.machine.coils[chime].pulses - before[chime]).to_equal(2)

    def it_raises_the_next_one(game):
        in_the_pit(game)
        _score(game, 612340)
        game.machine.game.end()
        game.advance(1)
        expect(game.mode("replay").current_score).to_equal(920000)

    def it_halves_after_50_games_without_one(game):
        game.machine.variables.set("replay_games_without", 49)
        _end_game(game)
        game.advance(1)
        expect(game.mode("replay").current_score).to_equal(250000)

    def it_never_goes_below_150000(game):
        game.machine.variables.set("replay_score", 200000)
        game.machine.variables.set("replay_games_without", 49)
        _end_game(game)
        game.advance(1)
        expect(game.mode("replay").current_score).to_equal(150000)


def describe_tilt():
    def it_blinks_the_backbox_tilt_light_for_a_warning(game):
        in_the_pit(game)
        game.switch("s_tilt")
        expect(game).to_be_flashing("l_backbox_tilt", within=0.5)

    def it_warns_twice_then_ends_the_ball(game):
        in_the_pit(game)
        for scene, sound in (("danger", "tilt1"), ("danger_danger", "tilt2")):
            game.switch("s_tilt")
            expect(game.scene()).to_equal(scene)
            expect(game).to_have_played(sound)
            game.advance(2)

        game.switch("s_tilt")
        expect(game.screen()).to_equal(["TILT"])
        expect(game.lights("l_backbox_tilt")).to_be_on()

    def it_pays_no_bonus(game):
        in_the_pit(game)
        game.player.lap_count = 7
        game.switch("s_tilt", times=3, every=1)
        game.drain()
        game.advance(8)
        expect(game.player.ball).to_equal(2)
        expect(game).not_to_have_posted("bonus_start")
        expect(game.lights("l_backbox_tilt")).to_be_off()


def describe_the_backbox():
    def it_says_game_over_between_games(game):
        expect(game.lights("l_backbox_game_over")).to_be_on()
        game.start_game()
        expect(game.lights("l_backbox_game_over")).to_be_off()

    def it_says_game_over_again_after_a_game(game):
        game.start_game()
        game.machine.game.end()
        game.advance(30)
        expect(game.lights("l_backbox_game_over")).to_be_on()
        expect(game.lights("l_backbox_ball1")).to_be_off()

    def it_shows_the_ball_and_whos_playing(game):
        game.start_game(players=2)
        for light in ("ball1", "players_in1", "players_in2", "player_up1"):
            expect(game.lights(f"l_backbox_{light}")).to_be_on()
        expect(game.lights("l_backbox_player_up1")).to_have_color("ffffff")
        expect(game.lights("l_backbox_player_up2")).to_be_off()

    def it_has_rgb_leds_for_whos_up(game):
        order = list(game.machine.lights["l_backbox_player_up1"].hw_drivers)
        expect(order).to_equal(["red", "green", "blue"])

    def it_flashes_shoot_again_while_the_ball_start_save_is_on(game):
        plunged(game)
        game.switch("s_pit_fuel")                       # on the playfield: its clock starts
        expect(game).to_be_flashing("l_shoot_again", within=1)
        expect(game).to_be_flashing("l_backbox_shoot_again", within=1)
        game.advance(10)                                # its 10 seconds, and the grace period
        expect(game).not_to_be_flashing("l_shoot_again", within=1)

    def it_lights_shoot_again_for_an_extra_ball(game):
        in_the_pit(game)
        game.player.extra_balls = 1
        game.advance(0.1)
        expect(game.lights("l_backbox_shoot_again")).to_be_on()


def describe_the_team_radio():
    def it_says_the_name_first(game):
        game.start_game()
        game.advance(2)
        said = [sound for sound in game.sounds() if sound.startswith(("name", "player_up"))]
        expect(said[0]).to_equal("name1")
        expect(said[1]).to_start_with("player_up")


def describe_the_pictures_without_words():
    def it_has_each_one(game):
        folder = Path(__file__).parent.parent / "assets" / "images"
        missing = [name for name in WORDLESS if not list(folder.glob(f"{name}.*"))]
        expect(missing).to_equal([])
