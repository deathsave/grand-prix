"""Danger, then Danger, Danger, then tilt."""

from vukery.modes import Tilt
from vukery.modes.tilt import Moment
from vukery.shows import sound

from .scenes import danger, danger_danger, tilted_out


class GrandPrixTilt(Tilt):
    warnings_to_tilt = 3
    multiple_hit_window = 0.5
    settle_time = 5
    look = Tilt.Look(
        warnings=(
            Moment(danger, 0.75, sound("tilt1")),
            Moment(danger_danger, 1.5, sound("tilt2")),
        ),
        tilt=Moment(tilted_out, show=sound("tilt3")),
    )
