"""The countdown on the apron: Get Ready, then 3, 2, 1, Race! over the flags."""

from vukery.media.scenes import Image, Scene, scene

from ..shared.pixels import pixelated
from ..shared.theme import DIMMED, LIME, WHITE, title_text


@scene
def get_ready():
    """Over the start line, darkened, so the words stand out."""
    words = title_text("Get Ready", size=0.25, color=WHITE)
    dimmed = Scene(background=DIMMED).placed()
    return Scene(pixelated("off-the-line"), dimmed, words.blinks(every=0.25, will_fade=True))


FLAGS_FADE = 1                # seconds: a flag fades into the next over the second between numbers
OVER_THE_FLAG = "00000080"    # 80: half black, so the flag shows through
OUTLINE = 5                   # pixels of black around the numbers, to read over the flag


@scene
def countdown():
    """3, 2, 1, Race!, each over its flag picture (flag-3 to flag-0), dimmed, fading from one flag
    into the next."""
    flag = Image("flag-{countdown.flag}", crossfade=FLAGS_FADE)
    dimmed = Scene(background=OVER_THE_FLAG).placed()
    # one of these says something at a time
    number = title_text(
        "{countdown.countdown}",
        size=0.625,
        color="{countdown.countdown_color}",
        outline_width=OUTLINE,
    )
    race = title_text("{countdown.race}", size=0.42, color=LIME, outline_width=OUTLINE)

    return Scene(flag, dimmed, number, race)
