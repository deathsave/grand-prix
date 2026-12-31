"""The pit, on the apron."""

from vukery.media.scenes import scene

from ..shared.pixels import pixelated
from ..shared.scenes import drivers_seat, seat_pictures

BACKGROUND = "pit-background"
MIRROR = "pit-mirror"
ARRIVES_WITH = seat_pictures(BACKGROUND, MIRROR)


@scene
def pit():
    # stopped in the pit: the view holds still
    return drivers_seat(pixelated(BACKGROUND), pixelated(MIRROR))
