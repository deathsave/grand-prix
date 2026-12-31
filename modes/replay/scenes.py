"""A replay, on the apron."""

from vukery.media.scenes import Scene, scene

from ..shared.theme import GOLD, WHITE, pixel_text, title_text


@scene
def replay():
    words = title_text("Replay!", y=0.58, size=0.27, color=WHITE)
    award = pixel_text("{replay.award}", y=0.27, size=0.1, color=WHITE)

    return Scene(words.blinks(every=0.25, will_fade=True), award, background=GOLD)
