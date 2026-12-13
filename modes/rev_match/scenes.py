"""The match, on the apron."""

from vukery.media.scenes import Image, Scene, Text, scene

from ..pit.theme import CYAN, READABLE


@scene
def rev_match():
    number = Text("{rev_match.number}", y=0.15, size=0.31, color=CYAN, font=READABLE)
    return Scene(Image("match-{rev_match.reading}"), number)
