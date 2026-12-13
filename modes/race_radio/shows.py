"""The chimes as a player joins."""

from vukery.shows import show, step


@show
def player_chimes():
    for _ in range(5):
        yield step(0.15, coils="c_chime1")
