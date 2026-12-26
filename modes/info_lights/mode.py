"""The lamps behind the backglass, vukery's info lights (`config/lights.yaml`): the ball, the
players in, whose turn it is, shoot again, tilt and game over. Game over stays on, and a tilt
warning blinks the tilt lamp. The match number is `rev_match`'s."""

from vukery.modes import InfoLights
from vukery.shows import flash

BLINKS = 3                    # a warning's, for each one so far
FIRST_EVERY = 0.06
LATER_EVERY = 0.04


class GrandPrixInfoLights(InfoLights):
    def show_game_over(self, light):
        self.light(light)

    def show_tilt_warning(self, light, warnings):
        every = FIRST_EVERY if warnings == 1 else LATER_EVERY
        self.play_show(flash(light, every=every), loops=BLINKS * warnings, key="tilt")
