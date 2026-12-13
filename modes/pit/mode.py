"""The pit: Grand Prix's base mode. It runs under everything else, for as long as a ball is in play.

The car needs fuel, lube and tires to race. A pit target fills its resource if it's low, and once
all three are full the green flag drops (`green_flag`). The left inlane's Tune Up fills a low one
too. Under a red flag (`under_red`) filling up isn't enough.
"""

from typing import Any

from vukery import BallSave, Mode, on
from vukery.shows import flash, lit

from ..multiballs.running import is_running
from .scenes import pit
from .theme import AQUA, CYAN, LIME, MAGENTA, ORANGE, PINK, RED, WHITE, YELLOW

DRIVERS = ("Juan", "Deuce", "Trey", "Ford")   # by player number

FULL = 2                      # a resource is 2 (full), 1 (partial) or 0 (empty)
LEVEL_COLORS = {              # its insert, at 0, 1 and 2
    "fuel": (RED, PINK, AQUA),
    "lube": (RED, ORANGE, CYAN),
    "tires": (RED, MAGENTA, LIME),
}
LOW_FLASH = 0.25              # seconds on, and off
ARROW_FLASH = 0.125

PLUNGED_AFTER = 0.08          # the shooter lane switch bounces open for a moment (34 ms seen) as a
                              # ball rolls in: it's a plunge once it has stayed open this long
ROLLED_BACK_WITHIN = 3        # a ball back this soon, having hit nothing, was a soft plunge
FUEL_REMINDER_EVERY = 45

PURE_EVIL_WITHIN = 10         # laps: up to lap 10 x the ball, or 10 more once past that
NOT_AGAIN = 999999            # Pure Evil has been, this ball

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

    player_vars = {
        "name": "",
        "is_playfield_active": 0,     # the ball has hit something since the plunge
        "level_fuel": 1,              # a game starts with a partly empty tank
        "level_lube": FULL,
        "level_tires": FULL,
        "resume_green_flag": 0,       # the last ball ended under green, so this one starts there
        "evil_number": 0,             # the lap Pure Evil shows up on, this ball
    }

    ball_save = BallSave(
        name="ball_start",
        active_time=10,
        hurry_up_time=5,              # part of active_time
        grace_period=2,
        only_last_ball=True,          # not while 2 or more balls are in play
        timer_start_events="sw_playfield_active",
    )

    scoring = {
        "s_pit_fuel": 100,
        "s_pit_lube": 100,
        "s_pit_tires": 100,
        **dict.fromkeys(TEN_POINTS, 10),
    }

    def mode_start(self, **_: Any) -> None:
        self.in_lane = False
        self.ball_ending = False
        self.plunged_at: float | None = None
        self.player.name = DRIVERS[self.player.number - 1]
        self.player.is_playfield_active = 0

        # this ball's evil lap
        first = max(self.player.lap_count, 1)
        last = max(first + PURE_EVIL_WITHIN, self.player.ball * PURE_EVIL_WITHIN)
        self.player.evil_number = self.machine.random.randint(first, last)

        self.show_scene(pit)
        self.show_levels()
        self.back_in_the_pit()
        self.remind_about_fuel()

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("pit_ambience")

    # --- in and out of the pit

    @on.event("ball_started")
    def race_on(self, ball: int = 1, **_: Any) -> None:
        """A ball that ended under green starts the next one there, and ball 2 always does if the
        player hasn't raced yet."""
        never_raced = ball == 2 and not self.player.is_green_flag_completed
        if self.player.resume_green_flag or never_raced:
            self.post("green_flag")

    @on.event("ball_will_end")
    def ball_over(self, **_: Any) -> None:
        self.player.is_playfield_active = 0
        self.ball_ending = True
        self.machine.coils["c_disqualifier_down"].pulse()     # Pure Evil's target

    @on.event("mode_green_flag_stopped")
    @on.event("mode_backfire_stopped")
    def back_in_the_pit(self, **_: Any) -> None:
        elsewhere = ("green_flag", "backfire", "under_red")
        if self.ball_ending or any(is_running(self.machine, mode) for mode in elsewhere):
            return
        arrows = flash("tag_lights_pit_arrow", YELLOW, every=ARROW_FLASH)
        self.play_show(arrows, key="arrows")
        self.play_sound("pit_ambience", loops=-1)

    @on.event("mode_green_flag_started")
    @on.event("mode_backfire_started")
    @on.event("mode_under_red_started")
    def left_the_pit(self, **_: Any) -> None:
        self.stop_show("arrows")
        self.stop_sound("pit_ambience")

    @on.event("pit_required")
    def pit_stop(self, **_: Any) -> None:
        self.play_sound("pit")

    @on.event("pit_required_fuel")
    def needs_fuel(self, **_: Any) -> None:
        self.play_sound("fuel")

    @on.event("pit_required_lube")
    def needs_lube(self, **_: Any) -> None:
        self.play_sound("lube")

    @on.event("pit_required_tires")
    def needs_tires(self, **_: Any) -> None:
        self.play_sound("tires")

    @on.event("lap_complete")
    def evil_lap(self, **_: Any) -> None:
        if is_running(self.machine, "red_line"):      # it has a mood of its own
            return
        if self.player.lap_count >= self.player.evil_number:
            self.player.evil_number = NOT_AGAIN
            self.post("pure_evil_enters")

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
        if is_running(self.machine, "green_flag"):
            if not is_running(self.machine, "red_line"):
                self.play_sound("bell")
            return

        if self.level(resource) == FULL:
            self.play_sound("bell")
        else:
            self.top_up(resource)
        self.race_if_full()

    def top_up(self, resource: str) -> None:
        setattr(self.player, f"level_{resource}", FULL)
        self.post(f"pit_{resource}_filled")
        self.play_sound(f"pit_{resource}")

    def race_if_full(self) -> None:
        full = all(self.level(resource) == FULL for resource in LEVEL_COLORS)
        if full and not is_running(self.machine, "under_red"):
            self.post("green_flag")

    @on.switch("s_inlane1")
    def tune_up(self) -> None:
        """The left inlane fills a low one, picked at random."""
        if not self.machine.variables.get("is_left_lanes_working"):
            return
        low = [resource for resource in LEVEL_COLORS if self.level(resource) < FULL]
        if not low or is_running(self.machine, "green_flag"):
            return

        self.play_sound("tune_up")
        self.post("tune_up")
        self.top_up(self.machine.random.choice(low))
        self.race_if_full()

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

        low_fuel = self.level("fuel") < FULL
        self.light("l_pit_shoot_fuel", WHITE if low_fuel else "off", flashing=low_fuel)

    def light(self, light: str, color: str, flashing: bool) -> None:
        show = flash(light, color, every=LOW_FLASH) if flashing else lit(light, color)
        self.play_show(show, key=light)      # replaces what the light was showing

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
