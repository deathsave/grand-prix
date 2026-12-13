"""What every multiball's super jackpot plays."""

from vukery.shows import show, step


@show
def super_jackpot_chimes():
    """The chimes roll up three times, then the callout."""
    for _ in range(3):
        yield step(0.08, coils="c_chime1")
        yield step(0.08, coils="c_chime2")
        yield step(0.3, coils="c_chime3")
    yield step(0.1, events="super_jackpot_chimes_done")
