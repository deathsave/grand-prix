"""A replay's chimes."""

from vukery.shows import show, step


@show
def replay_chimes():
    """They roll down, twice, as the callout plays."""
    yield step(0, sounds="replay")
    for _ in range(2):
        yield step(0.12, coils="c_chime3")
        yield step(0.12, coils="c_chime2")
        yield step(0.3, coils="c_chime1")
