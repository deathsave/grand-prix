"""The Distance, twice, as the machine goes back to waiting for a driver, and every 24 minutes. It
starts with Death Save's animation (`tips`) and the score displays' 1986 (`attract_displays`): as a
game ends, or as attract starts without one."""

from vukery import Mode

AGAIN_EVERY = 24 * 60


class AttractMusic(Mode):
    priority = 100
    start_on = ("mode_attract_started", "mode_final_scores_started")
    stop_on = ("game_start", "service_mode_entered")
    is_game = False         # it runs between games

    def mode_start(self):
        self.play()
        self.every("again", AGAIN_EVERY, self.play)

    def play(self):
        self.play_sound("the_distance", loops=1)
