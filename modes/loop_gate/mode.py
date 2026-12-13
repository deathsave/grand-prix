"""The loop gate: open for the plunge, so the ball goes all the way round, then shut.

MPF's `loop_gate` diverter, as a mode.
"""

from typing import Any

from vukery import Mode, on

OPEN_FOR = 5                  # long enough for a soft plunge to get there


class LoopGate(Mode):
    priority = 100
    start_on = "mode_pit_started"

    def mode_stop(self, **_: Any) -> None:
        self.shut()

    @on.event("shooter_lane_plunged")
    def open(self, **_: Any) -> None:
        if self.player.is_playfield_active:
            return            # only for the ball's first plunge

        self.machine.coils["c_loop_gate"].enable()
        self.delay("shut", OPEN_FOR, self.shut)

    @on.switch("s_grooveline")                 # the ball is through it
    @on.event("sw_playfield_active")           # or went somewhere else
    @on.event("shooter_lane_rolled_back")      # or came back: the next plunge opens it again
    def shut(self, **_: Any) -> None:
        self.cancel_delay("shut")
        self.machine.coils["c_loop_gate"].disable()
