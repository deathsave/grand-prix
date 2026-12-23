"""Grooveline's chain, when it's full."""

from vukery.shows import show, step

from ..shared.theme import CYAN

GROOVELINE = [f"l_grooveline{number:02}" for number in range(1, 11)]


@show
def grooveline_run():
    """Grooveline Multiball is ready: a light runs down its chain."""
    for light in GROOVELINE:
        yield step(0.1, lights={"grooveline_chain": "off", light: CYAN})
    yield step(0.1, lights={"grooveline_chain": "off"})
