"""The shaker motor: a buzz from the spinner, a kick for a jackpot, a rumble for the big moments.
Backfire Pops and Red Line's heartbeat have their own."""

from typing import Any

from vukery import Mode, on

from .shows import long_rumble

SPIN_MS = 100
KICK_MS = 150


class Shaker(Mode):
    priority = 50
    start_on = "mode_pit_started"

    @on.switch("s_spinner")
    def spin(self) -> None:
        self.shake(SPIN_MS)

    @on.event("grooveline_jackpot")
    @on.event("luxury_jackpot")
    @on.event("grand_prix_jackpot")
    @on.event("red_line_shift")
    @on.event("off_the_line_hit")
    @on.event("skill_backfire_hit")
    @on.event("replay_awarded")
    def kick(self, **_: Any) -> None:
        self.shake(KICK_MS)

    @on.event("sw_tag_rev")
    @on.event("sw_tag_swerve")
    @on.event("lap_complete")
    @on.event("spins_complete")
    def race(self, **_: Any) -> None:
        if self.machine.modes["green_flag"].active:
            self.shake()

    @on.event("multiball_started")
    @on.event("grooveline_super_jackpot")
    @on.event("luxury_super_jackpot")
    @on.event("grand_prix_super_jackpot")
    @on.event("red_line_checkered_flag")
    @on.event("mode_under_red_started")
    def rumble(self, **_: Any) -> None:
        self.play_show(long_rumble, loops=0)

    def shake(self, pulse_ms: int | None = None) -> None:
        self.machine.coils["c_shaker_motor"].pulse(pulse_ms)
