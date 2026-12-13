"""The Distance, twice, as the machine goes back to waiting for a driver, and every 24 minutes."""

from typing import Any

from vukery import Mode

AGAIN_AFTER = 24 * 60


class AttractMusic(Mode):
    priority = 100
    start_on = "mode_attract_started"
    stop_on = "mode_attract_will_stop"
    game_mode = False         # it runs between games
    stop_on_ball_end = False

    def mode_start(self, **_: Any) -> None:
        self.play()

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("the_distance")

    def play(self) -> None:
        self.play_sound("the_distance", loops=1)
        self.delay("again", AGAIN_AFTER, self.play)
