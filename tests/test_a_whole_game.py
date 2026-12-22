"""Whole games, start to game over, played only with switches, the way a player would.

The other specs each start where their rule does. These go the long way round, so a mode that
leaves something behind for the next one, or a ball that goes missing between them, shows up.
Chance is seeded: the same game every time.
"""

from playing import drop_in, lap, lose, play_out, wait_for
from vukery.testing import expect

SEED = 86
PIT = ("s_pit_fuel", "s_pit_lube", "s_pit_tires")
GROOVELINE_SHOTS = ("s_grooveline", "s_target_multiball", "s_target_save")
LUXURY_SHOTS = ("s_target_bonus", "prix", "s_spinner", "s_grooveline", "grand", "s_target_save")


def _plunge(game, ball):
    """Ball ``ball`` gets to the shooter lane, and goes."""
    wait_for(game, lambda: game.machine.game and game.player.ball == ball)
    wait_for(game, lambda: game.machine.switches["s_shooter_lane"].state == 1)
    game.plunge()
    game.advance(1)


def _all_out(game, balls):
    """A multiball's balls are all in play: the game kicks them out, or the player plunges one."""
    for _ in range(40):
        waiting = game._waiting_to_plunge()
        if game.machine.game.balls_in_play >= balls and not waiting:
            break
        if waiting:
            game.plunge()
        game.advance(0.5)
    expect(game.machine.game.balls_in_play).to_equal(balls)
    game.advance(1)


def _shoot(game, shot):
    """A switch, or a hole by its name."""
    if shot.startswith("s_"):
        game.switch(shot)
    else:
        drop_in(game, shot)
    game.advance(1)


def _down_to_one(game, mode):
    """Balls drain, once its ball save's over, until ``mode`` is."""
    while game.mode(mode).active:
        game.advance(10)
        lose(game)
        game.advance(2)
    expect(game.machine.game.balls_in_play).to_equal(1)


def _race(game):
    """Back under green, from the pit if wear and tear sent the car there."""
    if not game.mode("green_flag").active:
        game.switch(*PIT)
        wait_for(game, lambda: game.mode("green_flag").active)
        game.advance(7)                            # the countdown


def describe_a_whole_game():
    def it_goes_from_start_to_game_over_through_a_multiball(game):
        game.random(seed=SEED)
        game.switch("s_start")
        _plunge(game, ball=1)
        expect(game.mode("pit").active).to_be_true()

        game.switch("s_pit_fuel")                       # a new game only needs fuel
        _race(game)
        expect(game.mode("green_flag").active).to_be_true()

        while game.player.grooveline_chain < 10:        # lap to light Grooveline
            _race(game)
            lap(game, seconds=8)
        expect(game).to_have_posted("lap_complete")

        game.switch("s_target_multiball")
        wait_for(game, lambda: game.machine.game.balls_in_play == 2)
        expect(game.mode("grooveline").active).to_be_true()
        wait_for(game, lambda: game.machine.switches["s_shooter_lane"].state == 1)
        game.plunge()                                    # its second ball

        for shot in range(10):                          # nine jackpots, then the super
            game.switch(GROOVELINE_SHOTS[shot % 3])
            game.advance(1)
        expect(game).to_have_posted("grooveline_jackpot", times=9)
        expect(game).to_have_posted("grooveline_super_jackpot", times=1)

        lose(game)
        wait_for(game, lambda: not game.mode("grooveline").active)
        expect(game.machine.game.balls_in_play).to_equal(1)

        expect(game).to_have_posted("replay_awarded", times=1)   # 500,000: an extra ball
        before = game.player.score
        lose(game)
        _plunge(game, ball=1)                           # the extra ball
        expect(game).to_have_posted("bonus_start", times=1)
        expect(game.player.score).to_be_greater_than(before)
        lose(game)

        _plunge(game, ball=2)
        expect(game.mode("green_flag").active).to_be_true()   # a ball ended under green
        lose(game)

        _plunge(game, ball=3)
        lose(game)

        play_out(game)
        expect(game).to_have_posted("high_score_enter_initials")   # 1,000,000 and more
        expect(game.machine.game).to_be_none()
        expect(game.machine.ball_devices["bd_trough"].balls).to_equal(3)

        game.switch("s_start")                           # and again
        game.advance(1)
        expect(game.machine.game).not_to_be_none()

    def it_takes_turns_with_two_players(game):
        game.random(seed=SEED)
        game.switch("s_start", times=2)
        players = game.machine.game.players
        expect(len(players)).to_equal(2)

        for ball in (1, 2, 3):
            for number in (1, 2):
                _plunge(game, ball=ball)
                expect(game.player.number).to_equal(number)
                game.switch("s_pit_fuel")
                _race(game)
                lap(game)
                lose(game)

        play_out(game)
        for player in players:
            expect(player.score).to_be_greater_than(25_000)   # a lap each ball, at least

    def it_races_through_every_multiball_to_the_checkered_flag(game):
        game.random(seed=SEED)
        game.switch("s_start")
        _plunge(game, ball=1)
        game.switch("s_pit_fuel")
        _race(game)

        while game.player.grooveline_chain < 10:         # Grooveline
            _race(game)
            lap(game, seconds=8)
        game.switch("s_target_multiball")
        _all_out(game, balls=2)
        for shot in range(10):
            _shoot(game, GROOVELINE_SHOTS[shot % 3])
        expect(game).to_have_posted("grooveline_super_jackpot", times=1)
        _down_to_one(game, "grooveline")

        while game.player.luxury_chain < 10:             # Lap of Luxury
            _race(game)
            lap(game, seconds=8)
        game.switch("s_target_multiball")
        _all_out(game, balls=2)
        expect(game.mode("luxury").active).to_be_true()
        for shot in LUXURY_SHOTS:
            _shoot(game, shot)
        expect(game).to_have_posted("luxury_super_jackpot", times=1)

        game.advance(6)                                  # Grooveline's full again: straight on
        expect(game.mode("grooveline").active).to_be_true()
        for shot in range(10):
            _shoot(game, GROOVELINE_SHOTS[shot % 3])
        _down_to_one(game, "grooveline")

        _race(game)                                      # Grand Prix
        game.switch("s_target_save", times=5)            # GRAND
        _shoot(game, "grand")
        _all_out(game, balls=1)
        game.switch("s_target_bonus", times=4)           # PRIX
        _shoot(game, "prix")
        _all_out(game, balls=1)
        _shoot(game, "backfire")
        _all_out(game, balls=3)
        expect(game.mode("grand_prix").active).to_be_true()
        game.advance(5)                                  # the holes have kicked their balls out
        for hole in ("grand", "prix", "backfire"):       # back in all three
            _shoot(game, hole)
        expect(game).to_have_posted("grand_prix_jackpot", times=2)
        expect(game).to_have_posted("grand_prix_super_jackpot", times=1)
        _down_to_one(game, "grand_prix")

        _race(game)                                      # Red Line: all three played
        _shoot(game, "grand")
        _all_out(game, balls=3)
        expect(game.mode("red_line").active).to_be_true()
        for _gear in range(4):
            game.switch("s_slingshot1", times=10)        # rev it up
            _shoot(game, "backfire")                     # shift
        expect(game.player.shift_count).to_equal(4)
        _shoot(game, "s_grooveline")
        for hole in ("grand", "prix"):
            _shoot(game, hole)
        expect(game).to_have_posted("red_line_checkered_flag", times=1)

        _down_to_one(game, "red_line")
        lose(game)
        play_out(game)
        expect(game.machine.ball_devices["bd_trough"].balls).to_equal(3)
