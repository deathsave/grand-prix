"""The drop target (`s_disqualifier`): it goes down when it's told to, trying again until it is.

Pure Evil raises it. As it leaves, and as every ball ends, `drop_target_down` lowers it: the coil
fires, and if the switch doesn't say it's down a second later, it fires again, up to three times.
It runs all the time, so a ball's end doesn't cut its tries short.
"""

from vukery import Mode, on

TARGET = "s_disqualifier"     # closed while the target's down
TRIES = 3
TRY_FOR = 1                   # seconds before looking again


class DropTarget(Mode):
    priority = 50
    start_on = "reset_complete"
    game_mode = False         # runs between balls too

    @on.event("drop_target_down")
    def lower(self):
        self.cancel_delay("look")
        self.try_lowering(1)

    def try_lowering(self, attempt):
        if self.machine.switches.is_active(TARGET):
            return

        self.pulse("c_disqualifier_down")
        if attempt < TRIES:
            self.delay("look", TRY_FOR, lambda: self.try_lowering(attempt + 1))
        else:
            self.delay("look", TRY_FOR, self.check)

    def check(self):
        if not self.machine.switches.is_active(TARGET):
            self.warning_log("The drop target didn't go down in %s tries", TRIES)
