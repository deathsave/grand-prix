"""The shaker's rumble, for the big moments."""

from vukery.shows import show, step


@show
def long_rumble():
    """Its longest pulse, three times back to back."""
    for _ in range(3):
        yield step(0.25, coils="c_shaker_motor")
