"""Spins: the spinner and the swerves light Luxury, in the pit or under green. Every 6 (each counts
as many times as the multiplier) are a Luxury step, with all three chimes. Under green, each spin
also rings one."""

from vukery import Mode, on

from ..shared.chains import step

SPINS_A_STEP = 6


class Spins(Mode):
    priority = 100
    start_on = "mode_pit_started"

    player_vars = {
        "spins_counted": 0,           # toward a Luxury step
    }

    @on.switch("s_spinner")
    def spun(self):
        complete = self.count()
        if not complete and self.is_running("green_flag"):
            chime = (self.player.spins_counted - 1) % 3 + 1
            self.pulse(f"c_chime{chime}")

    @on.switch("s_swerve1", "s_swerve2")
    def swerved(self):
        self.count()

    def count(self):
        """True if this one made a Luxury step."""
        spins = self.player.spins_counted + self.player.multiplier
        complete = spins >= SPINS_A_STEP
        self.player.spins_counted = 0 if complete else spins

        if complete:
            for chime in (1, 2, 3):
                self.pulse(f"c_chime{chime}")
            self.post("spins_complete")
            step(self.player, "luxury")
        return complete
