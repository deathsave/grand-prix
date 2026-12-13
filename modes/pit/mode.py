"""The pit: Grand Prix's base mode. It runs under everything else, for as long as a ball is in play.

The car needs fuel, lube and tires to race. A pit target fills its resource if it's low, and once
all three are full the green flag drops (`green_flag`).
"""

from typing import Any

from vukery import Mode, on

from .scenes import pit
from .theme import AQUA, CYAN, LIME, MAGENTA, ORANGE, PINK, RED, WHITE, YELLOW

DRIVERS = ("Juan", "Deuce", "Trey", "Ford")   # by player number

FULL = 2                      # a resource is 2 (full), 1 (partial) or 0 (empty)
LEVEL_COLORS = {              # its insert, at 0, 1 and 2
    "fuel": (RED, PINK, AQUA),
    "lube": (RED, ORANGE, CYAN),
    "tires": (RED, MAGENTA, LIME),
}
LOW_FLASH_SPEED = 4
ARROW_FLASH_SPEED = 8

PLUNGED_AFTER = 0.08          # the shooter lane switch bounces open for a moment (34 ms seen) as a
                              # ball rolls in: it's a plunge once it has stayed open this long
ROLLED_BACK_WITHIN = 3        # a ball back this soon, having hit nothing, was a soft plunge
FUEL_REMINDER_EVERY = 45

# The driver's first job is getting out of the pit, so nothing else is worth much in here.
TEN_POINTS = (
    "sw_tag_pops",            # a switch tag: both pop bumpers
    "s_grooveline",
    "s_hole_backfire",
    "s_hole_prix",
    "s_hole_grand",
    "s_spinner",
    "s_target_save",
    "s_target_bonus",
    "s_swerve1",
    "s_swerve2",
    "s_slingshot1",
    "s_slingshot2",
    "s_inlane1",
    "s_inlane2",
    "s_outlane1",
    "s_outlane2",
)


class Pit(Mode):
    priority = 100
    start_on = "ball_starting"
    scenes = (pit,)

    scoring = {
        "s_pit_fuel": 100,
        "s_pit_lube": 100,
        "s_pit_tires": 100,
        **dict.fromkeys(TEN_POINTS, 10),
    }

    def mode_start(self, **_: Any) -> None:
        self.in_lane = False
        self.plunged_at: float | None = None
        self.player.name = DRIVERS[self.player.number - 1]
        self.player.is_playfield_active = 0

        self.show_scene(pit)
        self.show_levels()
        self.play_show(
            "flash_color",
            speed=ARROW_FLASH_SPEED,
            show_tokens={"lights": "tag_lights_pit_arrow", "color": YELLOW},
            key="arrows",
        )
        self.play_sound("pit_ambience", loops=-1)
        self.remind_about_fuel()

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("pit_ambience")

    # --- fuel, lube and tires

    @on.switch("s_pit_fuel")
    def fuel(self) -> None:
        self.fill("fuel")

    @on.switch("s_pit_lube")
    def lube(self) -> None:
        self.fill("lube")

    @on.switch("s_pit_tires")
    def tires(self) -> None:
        self.fill("tires")

    def fill(self, resource: str) -> None:
        if self.level(resource) == FULL:
            self.play_sound("bell")
            return

        setattr(self.player, f"level_{resource}", FULL)
        self.post(f"pit_{resource}_filled")
        self.play_sound(f"pit_{resource}")

        if all(self.level(each) == FULL for each in LEVEL_COLORS):
            self.post("green_flag")

    def level(self, resource: str) -> int:
        return self.player.get(f"level_{resource}", 0)

    @on.event("player_level_fuel")
    @on.event("player_level_lube")
    @on.event("player_level_tires")
    def show_levels(self, **_: Any) -> None:
        """Light each resource's insert in its level's color, flashing while it's low."""
        for resource, colors in LEVEL_COLORS.items():
            color = colors[self.level(resource)]
            low = self.level(resource) < FULL

            self.light(f"l_pit_{resource}", color, flashing=low)
            self.publish(**{f"{resource}_color": color})

        low_fuel = self.level("fuel") < FULL
        self.light("l_pit_shoot_fuel", WHITE if low_fuel else "off", flashing=low_fuel)

    def light(self, light: str, color: str, flashing: bool) -> None:
        self.play_show(
            "flash_color" if flashing else "led_color",
            speed=LOW_FLASH_SPEED,
            show_tokens={"lights": light, "color": color},
            key=light,        # replaces what the light was showing
        )

    def remind_about_fuel(self) -> None:
        """A player who hasn't scored yet hears what to shoot, every so often."""
        self.delay("fuel_reminder", FUEL_REMINDER_EVERY, self.fuel_reminder)

    def fuel_reminder(self) -> None:
        if self.player.score < 10:
            self.play_sound("fuel")
        self.remind_about_fuel()

    # --- the shooter lane: what a plunge is, for every mode

    @on.switch("s_shooter_lane")
    def ball_in_lane(self) -> None:
        if self.in_lane:
            return            # the switch bouncing as the ball settles
        self.in_lane = True

        if self.rolled_back():
            self.post("shooter_lane_rolled_back")

    @on.switch("s_shooter_lane", state="inactive", hold=PLUNGED_AFTER)
    def ball_left_lane(self) -> None:
        if not self.in_lane:
            return            # the lane was empty all along
        self.in_lane = False
        self.plunged_at = self.machine.clock.now()
        self.post("shooter_lane_plunged")

    def rolled_back(self) -> bool:
        if self.plunged_at is None or self.player.is_playfield_active:
            return False
        return self.machine.clock.now() - self.plunged_at < ROLLED_BACK_WITHIN

    @on.event("sw_playfield_active")
    def ball_hit_something(self, **_: Any) -> None:
        self.player.is_playfield_active = 1

    # --- sounds

    @on.event("sw_tag_bell")
    def bell(self, **_: Any) -> None:
        self.play_sound("bell")

    @on.event("shooter_lane_plunged")
    def rev(self, **_: Any) -> None:
        if self.player.score > 0:
            self.play_sound("rev")
