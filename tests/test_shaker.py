"""The shaker motor."""

from playing import in_the_pit, racing
from vukery.testing import expect


def _shakes(game):
    """How many times the shaker's run so far."""
    return game.machine.coils["c_shaker_motor"].pulses


def describe_the_shaker():
    def it_buzzes_on_the_spinner(game):
        racing(game)
        before = _shakes(game)
        game.switch("s_spinner")
        expect(_shakes(game) - before).to_equal(1)

    def it_kicks_for_a_jackpot(game):
        racing(game)
        game.post("grooveline_qualifier_hit")
        game.advance(5)
        before = _shakes(game)
        game.switch("s_target_save")              # a Grooveline shot, and a rev in the race
        expect(game).to_have_posted("grooveline_jackpot", times=1)
        expect(_shakes(game) - before).to_equal(2)

    def it_rumbles_three_times_as_a_multiball_starts(game):
        racing(game)
        before = _shakes(game)
        game.post("grooveline_qualifier_hit")
        game.advance(1)
        expect(_shakes(game) - before).to_equal(3)

    def it_shakes_for_a_lap(game):
        racing(game)
        game.switch("s_spinner")
        before = _shakes(game)
        game.advance(6)
        game.switch("s_grooveline")
        game.advance(6)
        game.switch("s_spinner")                  # the lap, and the spinner's buzz
        expect(game).to_have_posted("lap_complete", times=1)
        expect(_shakes(game) - before).to_equal(2)

    def it_doesnt_for_the_race_out_of_it(game):
        in_the_pit(game)
        before = _shakes(game)
        game.switch("s_target_save")              # a rev
        expect(_shakes(game) - before).to_equal(0)
