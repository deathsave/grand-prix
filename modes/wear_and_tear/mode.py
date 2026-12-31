"""Wear and tear: under green, the car wears out. The Racing Gods take a level of fuel, lube or
tires, or all three, and knocking down Pure Evil's target, to stop it, takes one at random. One
that runs out means a pit stop, but not during a multiball: there, nothing goes below its last
level.
"""

from vukery import Mode, on

from ..shared.cues import fuel_up
from ..shared.resources import RESOURCES


class WearAndTear(Mode):
    priority = 2000           # with Green Flag
    start_on = "mode_green_flag_started"
    stop_on = "mode_green_flag_stopped"

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs
        fuel_up(cue)

    @on.event("green_flag_degrade_fuel", "green_flag_degrade_lube", "green_flag_degrade_tires")
    def wear_one(self, event):
        self.wear(event.removeprefix("green_flag_degrade_"))

    @on.event("green_flag_degrade_all")
    def wear_everything(self):
        self.wear(*RESOURCES)

    @on.event("pure_evil_beaten")
    def beat_evil(self):
        self.wear(self.machine.random.choice(RESOURCES))

    def wear(self, *resources):
        """A level off each."""
        least = 1 if self.is_running("multiball") else 0
        for name in resources:
            level = self.player.get(f"level_{name}")
            setattr(self.player, f"level_{name}", max(level - 1, least))

        spent = [name for name in resources if self.player.get(f"level_{name}") == 0]
        self.call_the_pit(resources, spent)

    def call_the_pit(self, resources, spent):
        match resources, spent:
            case _, []:
                pass
            case (resource,), _:
                self.post(f"pit_required_{resource}")
            case _:
                self.post("pit_required")             # several at once
