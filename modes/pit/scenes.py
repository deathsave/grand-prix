"""The pit, on the apron."""

from vukery.media.scenes import scene

from ..shared.scenes import drivers_seat


@scene
def pit():
    return drivers_seat("pit-background", "pit-mirror")
