"""The tip for what's being played, on the apron."""

from vukery.media.scenes import scene

from ..shared.tip_pages import evil_tip_page, tip_page


@scene
def tip_in_play():
    return tip_page("hold_for_tip")


@scene
def evil_tip_in_play():
    return evil_tip_page("hold_for_tip")
