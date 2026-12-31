"""Getting the game to where a spec starts."""

from vukery.core.mystery import SLIDE, SPINS_FOR

from modes.shared.arrivals import ARRIVES_IN

# over every scene in a game, in the corner (hold_for_tip)
HINT = "Hold right flipper for mode tips."


def arrived(game):
    """A scene that arrives (`modes/shared/arrivals.py`) has: it's on the apron."""
    game.advance(ARRIVES_IN)


def pictures(game):
    """The pictures on the apron, as the player sees them: the backgrounds, in blocks (shaders),
    then what's over them."""
    shaders = game.display.shaders_on(game.machine.media.default_display)
    return [shader.picture for shader in shaders if shader.picture] + game.images()


def in_lane(game, players=1):
    """Ball 1 is in the shooter lane."""
    game.start_game(players=players)
    game.settle()


def plunge(game):
    game.plunge()
    game.advance(0.1)


def plunged(game):
    """Ball 1 has just left the shooter lane."""
    in_lane(game)
    plunge(game)


def in_the_pit(game):
    """Ball 1 is out, with its ball save, its skill shot and its pit stop over."""
    plunged(game)
    game.advance(8)
    game.machine.ball_saves["ball_start"].disable()
    game.mode("pit_stop").stop()
    game.advance()


def racing(game):
    """Ball 1 is under green, with the countdown over. Pure Evil won't show up on its own."""
    in_the_pit(game)
    game.player.evil_number = 999999
    game.switch("s_pit_fuel")
    game.advance(7)


def lap(game, seconds=12):
    """Spinner, Grooveline lane, spinner: an ordinary lap, unless ``seconds`` says otherwise."""
    game.switch("s_spinner")
    game.advance(seconds / 2)
    game.switch("s_grooveline")
    game.advance(seconds / 2)
    game.switch("s_spinner")


def drop_in(game, hole):
    """A ball falls into a hole."""
    game.switch(f"s_hole_{hole}", state="active")
    game.advance(1)



def lose(game):
    """The ball's gone, for good: down the middle with no save left."""
    game.drain(is_saved=False)


def decided(game, fate):
    """The Racing Gods have come (as the third time around does), spun, and landed on ``fate``,
    whose picture has slid in."""
    game.random(fate)
    game.post("went_around", times=3)
    game.advance(SPINS_FOR + SLIDE + 0.1)
