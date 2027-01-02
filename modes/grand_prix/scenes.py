"""Grand Prix Multiball, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.pixels import pixelated
from ..shared.scenes import a_jackpot, a_super_jackpot, mode_slide, slide_pictures
from ..shared.theme import OUTLINE, WHITE, title_text

PICTURE = "grand-prix"
LEADER_BONUS = "leader-bonus"     # the trophy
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
    # over the trophy's handles, and on its stand
    words = title_text("Leader Bonus!", y=0.86, size=0.19, color=WHITE, outline_width=OUTLINE)
    worth = title_text(
        "{grand_prix.leader_bonus:,}",
        y=0.17,
        size=0.23,
        color=WHITE,
        outline_width=OUTLINE,
    )
    return Scene(pixelated(LEADER_BONUS), words.blinks(every=0.25, will_fade=True), worth)
