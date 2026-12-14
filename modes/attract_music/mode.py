"""The Distance, twice, as the machine goes back to waiting for a driver, and every 24 minutes."""

from vukery import Mode

AGAIN_EVERY = 24 * 60


class AttractMusic(Mode):
    priority = 100
    start_on = "mode_attract_started"
    stop_on = "mode_attract_will_stop"
    game_mode = False         # it runs between games

    def mode_start(self):
        self.play()
        self.every("again", AGAIN_EVERY, self.play)

    def mode_stop(self):
        self.stop_sound("the_distance")

    def play(self):
        self.play_sound("the_distance", loops=1)
