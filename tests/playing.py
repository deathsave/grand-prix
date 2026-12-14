"""Getting the game to where a spec starts."""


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
    """Ball 1 is out, with its ball save and its skill shot over."""
    plunged(game)
    game.advance(8)
    game.machine.ball_saves["ball_start"].disable()


def racing(game):
    """Ball 1 is under green, with the countdown over. Pure Evil won't show up on its own."""
    in_the_pit(game)
    game.player.evil_number = 999999
    game.switch("s_pit_fuel")
    game.advance(7)


def lap(game):
    game.switch("s_spinner")
    game.switch("s_grooveline")


def drop_in(game, hole):
    """A ball falls into a hole."""
    game.switch(f"s_hole_{hole}", state="active")
    game.advance(1)


def looping(game):
    """The sounds still going (game.sounds() lists every sound ever played)."""
    return [message["sound"] for message in game.machine.media.playing()]
