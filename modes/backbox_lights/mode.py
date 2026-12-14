"""The lamps behind the backglass: the ball, the players in, whose turn it is, shoot again, tilt and
game over. The match number is `rev_match`'s."""

from vukery import Mode, on
from vukery.shows import flash

from ..shared.theme import WHITE

GAME_OVER = "l_backbox_game_over"


class BackboxLights(Mode):
    priority = 50
    start_on = "reset_complete"
    game_mode = False         # between games too

    def mode_start(self):
        self.lit = set()
        self.update()

    @on.event("game_started", "player_added", "ball_starting", "player_extra_balls", "ball_ended")
    def update(self):
        self.show(self.lights_on())

    @on.event("game_ended")               # the machine still has the game at that moment
    def game_over(self):
        self.show({GAME_OVER})

    def show(self, lights):
        self.light(self.lit - lights, None)
        self.light(lights - self.lit, WHITE)
        self.lit = lights

    def lights_on(self):
        game = self.machine.game
        if not game or not game.player or not game.player.ball:
            return {GAME_OVER}

        player = game.player
        lights = {
            f"l_backbox_ball{player.ball}",
            f"l_backbox_player_up{player.number}",        # the translite makes it cyan
            *(f"l_backbox_players_in{other.number}" for other in game.players),
        }
        return lights | {"l_backbox_shoot_again"} if player.extra_balls else lights

    # --- tilt: it blinks for a warning, and stays on for a tilt

    @on.event("tilt_warning")
    def tilt_warning(self, warnings):
        every = 0.06 if warnings == 1 else 0.04
        self.play_show(flash("l_backbox_tilt", every=every), loops=3 * warnings, key="tilt")

    @on.event("tilt")
    def tilt(self):
        self.stop_show("tilt")
        self.light("l_backbox_tilt")

    @on.event("ball_starting", "game_ended")
    def tilt_over(self):
        self.light("l_backbox_tilt", None)
