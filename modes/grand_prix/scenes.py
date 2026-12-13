"""Grand Prix Multiball, on the apron."""

from vukery.media.scenes import Scene, Text, scene

from ..multiballs.scenes import jackpot_on, super_jackpot_on
from ..pit.scenes import mode_slide
from ..pit.theme import PINK, WHITE


@scene
def grand_prix():
    return mode_slide("grand-prix", "Grand Prix Multiball")


@scene
def grand_prix_jackpot():
    return jackpot_on(PINK, "grand-prix-shot")


@scene
def grand_prix_super_jackpot():
    return super_jackpot_on(PINK)


@scene
def leader_bonus():
    words = Text("Leader Bonus!", y=0.62, size=0.19, color=WHITE)
    worth = Text("{grand_prix.leader_bonus:,}", y=0.35, size=0.23, color=WHITE)
    return Scene(words.blinks(every=0.25, fade=True), worth, background=PINK)
