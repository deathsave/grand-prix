"""Grand Prix Multiball, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.scenes import a_jackpot, a_super_jackpot, mode_slide, slide_pictures
from ..shared.theme import PINK, WHITE, title_text

PICTURE = "grand-prix"
ARRIVES_WITH = slide_pictures(PICTURE)


@scene
def grand_prix():
    return mode_slide(PICTURE, "Grand Prix Multiball")


@scene
def grand_prix_jackpot():
    return a_jackpot("grand_prix")


@scene
def grand_prix_super_jackpot():
    return a_super_jackpot("grand_prix")


@scene
def leader_bonus():
    words = title_text("Leader Bonus!", y=0.62, size=0.19, color=WHITE)
    worth = title_text("{grand_prix.leader_bonus:,}", y=0.35, size=0.23, color=WHITE)
    return Scene(words.blinks(every=0.25, will_fade=True), worth, background=PINK)
