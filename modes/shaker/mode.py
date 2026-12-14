"""The shaker motor: a buzz from the spinner, a kick for a jackpot, a rumble for the big moments.
Backfire Pops and Red Line's heartbeat have their own."""

from vukery import Mode, on

from .shows import long_rumble

SPIN_MS = 100
KICK_MS = 150


class Shaker(Mode):
    priority = 50
    start_on = "mode_pit_started"

    @on.switch("s_spinner")
    def spin(self):
        self.shake(SPIN_MS)

    @on.event(
        "grooveline_jackpot",
        "luxury_jackpot",
        "grand_prix_jackpot",
        "red_line_shift",
        "off_the_line_hit",
        "skill_backfire_hit",
        "replay_awarded",
    )
    def kick(self):
        self.shake(KICK_MS)

    @on.event("sw_tag_rev", "sw_tag_swerve", "lap_complete", "spins_complete")
    def race(self):
        if self.machine.modes["green_flag"].active:
            self.shake()

    @on.event(
        "multiball_started",
        "grooveline_super_jackpot",
        "luxury_super_jackpot",
        "grand_prix_super_jackpot",
        "red_line_checkered_flag",
        "mode_under_red_started",
    )
    def rumble(self):
        self.play_show(long_rumble, loops=0)

    def shake(self, pulse_ms=None):
        self.machine.coils["c_shaker_motor"].pulse(pulse_ms)
