"""Grand Prix's locks: light GRAND and the Pot Hole keeps a ball, light PRIX and the Oil Slick does.

Each lock kicks out another ball to play on with. With both locked, the Backfire Hole starts Grand
Prix Multiball. Nothing locks during a multiball: there are only three balls. Alone, a player's
balls stay in the holes from ball to ball. With more players, the holes let go of theirs as each
ball ends, as when another multiball needs them, but the locks still count: Grand Prix takes what
it's missing from the trough.
"""

from vukery import Mode, MultiballLock, on

from ..shared.arrivals import arrive
from ..shared.chains import is_full
from .scenes import ARRIVES_WITH, ball_locked

LOCKED_FOR = 3                # seconds on the display


def lock(hole, chain):
    """``hole``'s lock, lit by ``chain``: player.<chain>_locked. Grand Prix starts it over."""
    return MultiballLock(
        hole,
        name=chain,
        reset_on="multiball_grand_prix_started",
        will_start_with_mode=False,
    )


class GrandPrixLocks(Mode):
    priority = 2000
    start_on = "mode_pit_started"
    scenes = (ball_locked,)

    grand = lock("bd_hole_grand", "grand")      # the Pot Hole
    prix = lock("bd_hole_prix", "prix")         # the Oil Slick

    def mode_start(self):
        self.update()

    @on.event(
        "player_grand_chain",
        "player_prix_chain",
        "player_grand_locked",
        "player_prix_locked",
        "mode_green_flag_started",
        "mode_green_flag_stopped",
        "mode_multiball_started",
        "mode_multiball_stopped",
    )
    @on.event("ball_drain", priority=-2000)      # once it's been counted
    def update(self):
        """Each hole holds a ball only while its lock is lit."""
        for chain, hole in (("grand", self.grand), ("prix", self.prix)):
            if self.is_lit(chain):
                hole.enable()
            else:
                hole.disable()

    def is_lit(self, chain):
        racing = self.is_running("green_flag")
        # the balls are all busy: a multiball's on, or still has two of them out
        busy = self.is_running("multiball") or self.machine.game.balls_in_play > 1
        # any hole starts Red Line when it's ready
        red_line_next = self.machine.modes["multiballs"].red_line_ready()
        return racing and not busy and not red_line_next and is_full(self.player, chain)

    @on.event("multiball_lock_grand_locked_ball", "multiball_lock_prix_locked_ball")
    def locked(self):
        callout = "ball_two_locked" if self.is_ready() else "grand_prix_ball_locked"
        self.play_sound(callout, delay=0.5)
        arrive(self, ball_locked, ARRIVES_WITH, priority=1, seconds=LOCKED_FOR)   # over the race's

    def is_ready(self):
        return self.grand.is_lock_full() and self.prix.is_lock_full()

    @on.event("balldevice_bd_hole_backfire_ball_entered")
    def backfire_hole(self):
        if self.is_ready() and not self.is_running("red_line"):
            self.post("grand_prix_qualifier_hit")
