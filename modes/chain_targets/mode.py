"""The chains' targets, under green: the GRAND target (`s_target_save`) steps GRAND, and lights the
outlane save as it completes; the PRIX target (`s_target_bonus`) steps PRIX, and calls for
awareness once it's full. A full Grooveline chain runs its lights, but not during a multiball.
Laps and spins step the rest (`green_flag`, `spins`).
"""

from vukery import Mode, on

from ..shared.chains import count, is_full, step
from ..shared.cues import fuel_up
from .shows import grooveline_run


class ChainTargets(Mode):
    priority = 2000           # with Green Flag
    start_on = "mode_green_flag_started"
    stop_on = "mode_green_flag_stopped"

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs
        fuel_up(cue)

    def mode_start(self):
        self.show_grooveline_ready()

    @on.switch("s_target_save")
    def grand_target(self):
        if step(self.player, "grand"):
            self.player.is_outlane_save_lit = 1
            self.post("chain_complete", chain="grand")

    @on.switch("s_target_bonus")
    def prix_target(self):
        if step(self.player, "prix"):
            self.post("chain_complete", chain="prix")
            if count(self.player, "awareness") == 0:
                self.play_sound("awareness", delay=2)

    @on.event("player_grooveline_chain", "mode_multiball_started", "mode_multiball_stopped")
    def show_grooveline_ready(self):
        if is_full(self.player, "grooveline") and not self.is_running("multiball"):
            self.play_show(grooveline_run)
        else:
            self.stop_show(grooveline_run)
