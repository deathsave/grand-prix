"""The four score displays in the backbox: the scores, and the games played with them."""

import pytest
from playing import in_lane, in_the_pit, racing
from vukery.testing import expect

ALL = ("display1", "display2", "display3", "display4")


def shown(game):
    return [game.segment_displays(name).text for name in ALL]


def blinking(game):
    return [number for number, name in enumerate(ALL, 1) if game.segment_displays(name).is_flashing]


def _sent(game):
    return game.serial_port("score_displays").written


def _show(game, name, text, is_flashing=False):
    game.segment_displays(name).add_text(text, priority=1000, key="spec", is_flashing=is_flashing)
    game.advance(0.01)


def describe_the_board():
    def it_is_blanked_first(game):
        expect(_sent(game)[:4]).to_equal([b"3:1\n", b"3:2\n", b"3:3\n", b"3:4\n"])

    def it_shows_digits_against_the_right(game):
        _show(game, "display2", "1234")
        expect(_sent(game)[-1]).to_equal(b"1:2:   1234\n")

    def it_blinks(game):
        _show(game, "display3", "50", is_flashing=True)
        expect(_sent(game)[-1]).to_equal(b"2:3:     50\n")

    def it_keeps_the_blanks_in_the_middle(game):
        _show(game, "display4", "666 666")
        expect(_sent(game)[-1]).to_equal(b"1:4:666 666\n")

    def it_goes_blank_with_nothing_to_show(game):
        _show(game, "display3", "50")
        game.segment_displays("display3").remove_text("spec")
        game.advance(0.01)
        expect(_sent(game)[-1]).to_equal(b"3:3\n")

    def it_only_hears_whats_new(game):
        in_the_pit(game)
        before = len(_sent(game))
        game.advance(5)
        expect(len(_sent(game))).to_equal(before)


def describe_between_games():
    def it_says_its_piece_then_the_high_scores(game):
        game.advance(1.1)
        expect(shown(game)).to_equal(["", "", "", ""])
        game.advance(0.2)
        expect(shown(game)).to_equal(["1986", "", "", ""])
        game.advance(8)
        expect(shown(game)).to_equal(["1986", "15", "50", "1337"])
        game.advance(2)
        expect(shown(game)).to_equal(["", "", "", ""])
        game.advance(1)
        expect(shown(game)).to_equal(["1000000", "650000", "350000", "150000"])
        expect(blinking(game)).to_equal([1])

    def it_keeps_the_high_scores_up_until_a_game_is_played(game):
        game.advance(60)
        expect(shown(game)).to_equal(["1000000", "650000", "350000", "150000"])

    def it_makes_way_for_a_game(game):
        game.advance(5)
        in_lane(game)
        game.advance(12)
        expect(shown(game)).to_equal(["0", "", "", ""])


def describe_the_scores():
    def it_blinks_for_whoevers_up_until_they_score(game):
        in_lane(game, players=2)
        expect(shown(game)).to_equal(["0", "0", "", ""])
        expect(blinking(game)).to_equal([1])
        game.player.score += 10
        game.advance(0.1)
        expect(shown(game)).to_equal(["10", "0", "", ""])
        expect(blinking(game)).to_equal([])

    def it_blinks_for_the_next_player(game):
        in_lane(game, players=2)
        game.player.score = 500
        game.machine.game.end_ball()
        game.advance(15)
        expect(game.player.number).to_equal(2)
        expect(blinking(game)).to_equal([2])
        expect(shown(game)[0]).to_equal("500")


def describe_a_big_award():
    def it_rolls_up_to_the_total(game):
        in_lane(game)
        game.player.score = 10000
        game.player.score += 75000
        seen = set()
        for _ in range(12):
            game.advance(0.05)
            seen.add(int(shown(game)[0]))
        expect(len(seen) > 5).to_be_true()
        expect(all(10000 < score <= 85000 and score % 10 == 0 for score in seen)).to_be_true()
        game.advance(0.2)
        expect(shown(game)[0]).to_equal("85000")

    def it_jumps_for_a_small_one(game):
        in_lane(game)
        game.player.score = 5000
        game.advance(0.01)
        expect(shown(game)[0]).to_equal("5000")

    def it_takes_in_what_else_scores_on_the_way(game):
        in_lane(game)
        game.player.score += 100000
        game.advance(0.1)
        game.player.score += 50
        game.advance(1)
        expect(shown(game)[0]).to_equal("100050")


def describe_the_start_tree():
    def it_counts_down_on_all_four(game):
        in_the_pit(game)
        game.switch("s_pit_fuel")
        seen = []
        for _ in range(80):
            game.advance(0.1)
            if shown(game)[2] not in seen:
                seen.append(shown(game)[2])
        expect(seen).to_equal(["", "3333333", "2222222", "1111111"])
        expect(shown(game)[2]).to_equal("")


def describe_pure_evil():
    def _begin(game):
        game.post("pure_evil_enters")
        game.advance(0.1)

    def it_possesses_the_other_displays(game):
        racing(game)
        game.player.score = 4560
        _begin(game)
        expect(shown(game)).to_equal(["4560", "    666", "666 666", "666    "])

    def it_wanders_out_of_step(game):
        racing(game)
        _begin(game)
        game.advance(0.3)                          # 0.37, 0.43 and 0.5 s: only the first moved
        expect(shown(game)[1:]).to_equal(["666 666", "666 666", "666    "])

    def it_leaves_whoevers_up_alone(game):
        in_lane(game, players=2)
        game.machine.game.end_ball()
        game.advance(15)
        _begin(game)
        expect(shown(game)).to_equal(["    666", "0", "666 666", "666    "])

    def it_gives_them_back(game):
        racing(game)
        _begin(game)
        game.post("pure_evil_exits")
        game.advance(0.6)
        expect(shown(game)[1:]).to_equal(["", "", ""])


def describe_the_end_of_a_game():
    def _end(game, scores, match):
        in_lane(game, players=len(scores))
        game.random(*match)
        for player, score in zip(game.machine.game.players, scores, strict=True):
            player.score = score
        game.machine.game.end()

    def it_spins_with_the_match(game):
        _end(game, [120, 80], match=(False, 40))
        seen = []
        for _ in range(49):
            game.advance(0.1)
            seen.append(shown(game)[0])
            expect(shown(game)[2:]).to_equal(["", ""])        # nobody's playing on these
        expect({str(digit) * 7 for digit in range(10)} <= set(seen)).to_be_true()
        expect(seen[-1]).to_equal("3333333")                  # nearly there

    def it_blinks_whoever_matched(game):
        _end(game, [120, 80], match=(True, 80))
        game.advance(6)
        expect(shown(game)).to_equal(["120", "80", "", ""])
        expect(blinking(game)).to_equal([2])

    @pytest.mark.parametrize("scores, winners", [([120, 80], [1]), ([80, 80], [1, 2]), ([80], [])])
    def it_blinks_the_winner_otherwise(game, scores, winners):
        _end(game, scores, match=(False, 40))
        game.advance(6)
        expect(blinking(game)).to_equal(winners)

    def it_starts_the_next_game_with_only_its_own_players(game):
        game.switch("s_start", times=2)
        game.play_out()
        game.switch("s_start")
        game.advance(1)
        expect(shown(game)).to_equal(["0", "", "", ""])

    def it_keeps_the_scores_up_until_the_match_is_over(game):
        _end(game, [120, 80], match=(False, 40))
        game.advance(7.5)                     # the match's 5 s, and most of its 8

        expect(game.mode("final_scores")).to_be_stopped()
        expect(shown(game)).to_equal(["120", "80", "", ""])

    def it_says_its_piece_as_death_saves_animation_starts(game):
        _end(game, [120, 80], match=(False, 40))
        game.advance(8.2)
        expect(game.scene()).to_equal("death_save")
        expect(shown(game)).to_equal(["", "", "", ""])
        game.advance(1.2)
        expect(shown(game)).to_equal(["1986", "", "", ""])

    def it_shows_the_last_games_scores_for_20_seconds_after_its_piece(game):
        _end(game, [120, 80], match=(False, 40))
        game.advance(20)                      # as the drums come in
        expect(game.mode("attract")).to_be_running()
        expect(shown(game)).to_equal(["120", "80", "", ""])
        expect(blinking(game)).to_equal([])
        game.advance(19.5)
        expect(shown(game)).to_equal(["120", "80", "", ""])

    def it_takes_turns_with_the_high_scores_every_10_seconds(game):
        _end(game, [120, 80], match=(False, 40))
        game.advance(40)
        expect(shown(game)).to_equal(["1000000", "650000", "350000", "150000"])
        game.advance(10)
        expect(shown(game)).to_equal(["120", "80", "", ""])
        game.advance(10)
        expect(shown(game)).to_equal(["1000000", "650000", "350000", "150000"])


def describe_a_ball_that_drains():
    def it_leaves_the_score_up(game):
        in_the_pit(game)
        game.player.score = 1230
        game.drain(is_saved=False)
        game.advance(15)
        expect(int(shown(game)[0]) >= 1230).to_be_true()
