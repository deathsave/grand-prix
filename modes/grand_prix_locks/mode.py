"""Grand Prix's locks: light GRAND and the Pot Hole keeps a ball, light PRIX and the Oil Slick does.

Each lock kicks out another ball to play on with. With both locked, the Backfire Hole starts Grand
Prix Multiball. Nothing locks during a multiball: there are only three balls. The holes let go of
theirs as the player's ball ends, or when another multiball needs them, but the locks still count:
Grand Prix takes what it's missing from the trough.
"""

from typing import Any

from vukery import BallHold, Mode, on

from ..green_flag.chains import is_full
from ..multiballs.running import is_running, multiball_running


class GrandPrixLocks(Mode):
    priority = 2000
    start_on = "mode_pit_started"

    player_vars = {"is_grand_locked": 0, "is_prix_locked": 0}

    pot_hole = BallHold("bd_hole_grand", balls_to_hold=1, name="grand_hole", with_mode=False)
    oil_slick = BallHold("bd_hole_prix", balls_to_hold=1, name="prix_hole", with_mode=False)

    def mode_start(self, **_: Any) -> None:
        self.locks = {"grand": self.pot_hole, "prix": self.oil_slick}      # by chain
        self.update()

    @on.event("player_grand_counter_count")
    @on.event("player_prix_counter_count")
    @on.event("player_is_grand_locked")
    @on.event("player_is_prix_locked")
    @on.event("mode_green_flag_started")
    @on.event("mode_green_flag_stopped")
    @on.event("multiball_started")
    @on.event("multiball_stopped")
    @on.event("ball_drain", priority=-2000)      # once it's been counted
    def update(self, **_: Any) -> None:
        """Each hole holds a ball only while its lock is lit."""
        for chain, hole in self.locks.items():
            if self.is_lit(chain):
                hole.enable()
            else:
                hole.disable()

    def is_lit(self, chain: str) -> bool:
        racing = is_running(self.machine, "green_flag")
        # the balls are all busy: a multiball's on, or still has two of them out
        busy = multiball_running(self.machine) or self.machine.game.balls_in_play > 1
        # any hole starts Red Line when it's ready
        red_line_next = self.machine.modes["multiballs"].red_line_ready()
        if not racing or busy or red_line_next:
            return False
        return is_full(self.player, chain) and not self.player.get(f"is_{chain}_locked")

    @on.event("ball_hold_grand_hole_held_ball")
    def grand_locked(self, **_: Any) -> None:
        self.lock("grand")

    @on.event("ball_hold_prix_hole_held_ball")
    def prix_locked(self, **_: Any) -> None:
        self.lock("prix")

    def lock(self, chain: str) -> None:
        setattr(self.player, f"is_{chain}_locked", 1)
        self.machine.playfield.add_ball(balls=1, player_controlled=False)
        callout = "ball_two_locked" if self.is_ready() else "grand_prix_ball_locked"
        self.play_sound(callout, delay=0.5)

    def release(self) -> int:
        """Let the locked balls go. How many there were."""
        released = 0
        for hole in self.locks.values():
            hole.disable()
            released += hole.release_all()
        return released

    def is_ready(self) -> bool:
        return bool(self.player.is_grand_locked and self.player.is_prix_locked)

    @on.event("balldevice_bd_hole_backfire_ball_entered")
    def backfire_hole(self, **_: Any) -> None:
        if self.is_ready() and not is_running(self.machine, "red_line"):
            self.post("grand_prix_qualifier_hit")
