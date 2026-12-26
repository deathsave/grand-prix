"""There are three balls. Whatever the locks and multiballs stack up to, they play with three."""

import pytest
from playing import drop_in, racing
from robot import TROUGH, Robot
from vukery.testing import expect

CHAINS = {"grooveline": 10, "luxury": 10, "grand": 5, "prix": 4}


def _fill(game, *chains):
    for chain in chains:
        setattr(game.player, f"{chain}_chain", CHAINS[chain])
    game.advance(0.1)


def _lock_both(game):
    racing(game)
    _fill(game, "grand", "prix")
    for hole in ("grand", "prix"):
        drop_in(game, hole)
        game.advance(4)
    expect(_locked(game)).to_equal(2)


def _locked(game):
    holds = game.machine.ball_holds
    return holds["grand"].balls_held + holds["prix"].balls_held


def _home(game):
    return sum(game.machine.switches[switch].state for switch in TROUGH)


def _asked_for(game):
    """Balls asked for that nobody has. One that drains would be kicked right back out."""
    return sum(len(device._requests) for device in game.machine.ball_devices.values())


def describe_the_locks():
    def it_locks_nothing_during_another_multiball(game):
        racing(game)
        _fill(game, "luxury", "grand")
        game.switch("s_target_multiball")
        game.advance(4)
        expect(game.mode("luxury")).to_be_running()
        drop_in(game, "grand")
        expect(_locked(game)).to_equal(0)
        expect(game.player.grand_locked).to_equal(0)

    def it_gives_a_ball_back_to_a_multiball_that_needs_it(game):
        _lock_both(game)
        _fill(game, "grooveline")
        game.switch("s_target_multiball")
        game.advance(4)
        expect(game.machine.game.balls_in_play).to_equal(2)
        expect(_locked(game)).to_equal(1)
        expect(_asked_for(game)).to_equal(0)
        expect(game.player.grand_locked + game.player.prix_locked).to_equal(2)

    def it_goes_from_one_multiball_into_grand_prix_with_three(game):
        _lock_both(game)
        _fill(game, "luxury")
        game.switch("s_target_multiball")
        game.advance(4)
        drop_in(game, "backfire")
        game.advance(4)
        expect(game.mode("grand_prix")).to_be_running()
        expect(game.machine.game.balls_in_play).to_equal(3)
        expect(_asked_for(game)).to_equal(0)

    def it_doesnt_start_grand_prix_once_the_ball_is_over(game):
        _lock_both(game)
        game.switch("s_start")                    # a second player
        game.drain()                              # the holes let go of the other two
        game.advance(3)
        drop_in(game, "backfire")
        expect(game).not_to_have_posted("mode_grand_prix_started")

    def it_starts_grand_prix_on_the_next_ball_when_playing_alone(game):
        _lock_both(game)
        game.drain()                              # the holes keep theirs
        game.advance(5)
        expect(game.player.ball).to_equal(2)

        game.plunge()
        game.advance(8)
        drop_in(game, "backfire")
        game.advance(4)
        expect(game.mode("grand_prix")).to_be_running()


def describe_grand_prix():
    def _start(game):
        _lock_both(game)
        drop_in(game, "backfire")
        game.advance(4)
        expect(game.mode("grand_prix")).to_be_running()

    def it_lets_go_of_a_held_ball_when_another_drains(game):
        _start(game)
        drop_in(game, "grand")
        expect(game.machine.ball_holds["grand_prix"].balls_held).to_equal(1)
        game.drain()
        expect(game.machine.ball_holds["grand_prix"].balls_held).to_equal(0)

    def it_never_holds_every_ball_thats_left(game):
        _start(game)
        game.advance(20)                          # no more shoot again
        game.drain()
        expect(game.machine.game.balls_in_play).to_equal(2)
        drop_in(game, "grand")
        expect(game.machine.ball_holds["grand_prix"].balls_held).to_equal(1)
        drop_in(game, "prix")
        expect(game.machine.ball_holds["grand_prix"].balls_held).to_equal(0)

    def it_ends_with_one_ball_left_and_the_letters_out(game):
        _start(game)
        game.advance(20)
        game.drain()
        game.drain()
        game.advance(2)
        expect(game.mode("grand_prix")).to_be_stopped()
        expect(game.machine.game.balls_in_play).to_equal(1)
        expect(game.player.grand_chain).to_equal(0)
        expect(game.player.prix_chain).to_equal(0)

        for hole in ("grand", "prix", "backfire"):
            drop_in(game, hole)
            game.advance(3)
        expect(_locked(game)).to_equal(0)
        expect(game).to_have_posted("mode_grand_prix_started", times=1)

    def it_puts_the_letters_out_even_if_the_race_ended_first(game):
        _start(game)
        game.post("pit_required_fuel")
        expect(game.mode("green_flag")).to_be_stopped()
        game.advance(20)
        game.drain(2)
        expect(game.mode("grand_prix")).to_be_stopped()
        expect(game.player.grand_chain).to_equal(0)


@pytest.mark.parametrize("seed", range(12))
def it_keeps_count_through_a_random_game(game, seed):
    """Everything at once: full chains, every hole, drains, outlanes, ball saves."""
    game.start_game()
    robot = Robot(game, seed)
    wrong = 0

    for _ in range(250):
        if game.machine.game is None:
            break
        if robot.dice.random() < 0.05:
            _fill(game, robot.dice.choice(list(CHAINS)))
        robot.move()
        if not game.machine.game or not game.machine.game.balls_in_play:
            continue

        # a ball between two places is counted late, so it has to stay wrong to be wrong
        expected = 3 - _home(game) - _locked(game)
        right = game.machine.game.balls_in_play == expected and not _asked_for(game)
        wrong = 0 if right else wrong + 1
        expect(wrong).to_be_less_than(12)
        expect(robot.idle).to_be_less_than(45)    # there's always a ball to play
