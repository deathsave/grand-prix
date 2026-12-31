"""The pit's inserts: fuel, lube and tires, each in its level's color, flashing while it's low, and
the arrow to the fuel target while the tank's low. On the driver's seat, their gauges, flashing
while they're low too, and hards or softs.
"""

from vukery import Mode, on

from ..shared.resources import FULL, LOW_FLASH, level
from ..shared.theme import AQUA, CYAN, LIME, MAGENTA, ORANGE, PINK, RED, WHITE
from ..shared.tires import compound

LEVEL_COLORS = {              # its insert, at 0, 1 and 2
    "fuel": (RED, PINK, AQUA),
    "lube": (RED, ORANGE, CYAN),
    "tires": (RED, MAGENTA, LIME),
}


class PitGauges(Mode):
    priority = 100            # with the pit
    start_on = "mode_pit_started"

    def mode_start(self):
        self.show_tires()
        self.show_levels()

    @on.event("player_is_on_softs")
    def show_tires(self):
        """Hards or softs, on the driver's seat (`tire_change`)."""
        self.publish(**compound(self.player.is_on_softs))

    @on.event("player_level_fuel", "player_level_lube", "player_level_tires")
    def show_levels(self):
        """Light each resource's insert in its level's color, flashing while it's low, and show its
        gauge."""
        for resource, colors in LEVEL_COLORS.items():
            now = level(self.player, resource)
            self.show_level(f"l_pit_{resource}", colors[now], flashing=now < FULL)
            self.show_gauge(resource, now)

        low_fuel = level(self.player, "fuel") < FULL
        self.show_level("l_pit_shoot_fuel", WHITE if low_fuel else "off", flashing=low_fuel)

    def show_gauge(self, resource, now):
        """Its gauge's picture, as `steady` while it's full, or as `low`, which flashes."""
        picture = f"{resource}-{now}"
        is_low = now < FULL
        self.publish(
            **{
                f"{resource}_steady": "" if is_low else picture,
                f"{resource}_low": picture if is_low else "",
            }
        )

    def show_level(self, light, color, flashing):
        self.light(light, color, flash=LOW_FLASH if flashing else None)
