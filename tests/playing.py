"""Getting the game to where a spec starts."""

from vukery.testing import expect

# over every scene in a game, in the corner (hold_for_tip)
HINT = "Hold right flipper for mode tips."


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
    game.post("pit_stop_over")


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


def wait_for(game, is_there, most=60):
    """Let time go by until ``is_there()``, for at most ``most`` seconds."""
    waited = 0.0
    while not is_there() and waited < most:
        game.advance(0.5)
        waited += 0.5
    expect(is_there()).to_be_true()


def lose(game):
    """The ball's gone, for good: down the middle with no save left."""
    game.drain(is_saved=False)


def play_out(game):
    """The rest of the game: each ball plunged and lost, each high score signed, then attract."""
    for _ in range(1200):
        if game.mode("attract").is_running():
            return
        if game.scene() == "driver_initials":
            game.switch("s_start", times=3)
        elif game.machine.game and game._waiting_to_plunge():
            game.plunge()
            game.advance(1)
            lose(game)
        game.advance(0.5)
    expect(game.mode("attract")).to_be_running()
