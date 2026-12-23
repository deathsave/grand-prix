"""The pit: Grand Prix's base mode. It runs under everything else, for as long as a ball is in play.

The car needs fuel, lube and tires to race. A pit target fills its resource if it's low, and once
all three are full the green flag drops (`green_flag`). The left inlane's Tune Up fills a low one
too. Under a red flag (`under_red`) filling up isn't enough.
"""

from vukery import BallSave, Mode, on
from vukery.shows import flash

from ..shared.resources import FULL, is_full, level
from ..shared.theme import YELLOW
from .scenes import pit

DRIVERS = ("Juan", "Deuce", "Trey", "Ford")   # by player number

ARROW_FLASH = 0.125

FUEL_REMINDER_EVERY = 45

# bridged on the machine (machine var is_left_lanes_working): they fire with no ball after coils
LEFT_LANES = ("s_inlane1", "s_outlane1")


class Pit(Mode):
    priority = 100
    start_on = "ball_starting"
    scenes = (pit,)

    player_vars = {
        "name": "",                   # smells fine: every mode's score scene shows it
        "level_fuel": 1,              # a game starts with a partly empty tank
        "level_lube": FULL,
        "level_tires": FULL,
        "resume_green_flag": 0,       # the last ball ended under green, so this one starts there
    }

    ball_save = BallSave(
        name="ball_start",
        active_time=10,
        hurry_up_time=5,              # part of active_time
        grace_period=2,
        is_last_ball_only=True,          # not while 2 or more balls are in play
        timer_start_events="sw_playfield_active",
        light="tag_shoot_again",      # flashes while it's on, faster for its last 5 seconds
    )

    scoring = {
        "s_pit_fuel": 100,
        "s_pit_lube": 100,
        "s_pit_tires": 100,
        "race_switches": 10,          # the driver's first job is getting out of the pit
        "sw_tag_pops": 10,            # so the race's pops block it
        "s_target_multiball": 0,      # other modes pay for these
        "s_disqualifier": 0,
    }

    sounds = {
        "sw_tag_bell": "bell",
        "pit_required": "pit",
        "pit_required_fuel": "fuel",
        "pit_required_lube": "lube",
        "pit_required_tires": "tires",
    }

    def mode_start(self):
        self.player.name = DRIVERS[self.player.number - 1]

        self.show_scene(pit)
        self.back_in_the_pit()
        self.every("fuel_reminder", FUEL_REMINDER_EVERY, self.remind_about_fuel)

    # --- in and out of the pit

    @on.event("ball_started")
    def race_on(self, ball=1):
        """A ball that ended under green starts the next one there, and ball 2 always does if the
        player hasn't raced yet."""
        never_raced = ball == 2 and not self.player.is_green_flag_completed
        if self.player.resume_green_flag or never_raced:
            self.post("green_flag", on_the_grid=1)      # the countdown waits for a flipper

    @on.event("mode_green_flag_stopped", "mode_backfire_stopped")
    def back_in_the_pit(self):
        if self.is_running("green_flag", "backfire", "under_red"):     # the car's elsewhere
            return
        arrows = flash("tag_lights_pit_arrow", YELLOW, every=ARROW_FLASH)
        self.play_show(arrows, key="arrows")
        self.play_sound("pit_ambience", loops=-1)

    @on.event("mode_green_flag_started", "mode_backfire_started", "mode_under_red_started")
    def left_the_pit(self):
        self.stop_show("arrows")
        self.stop_sound("pit_ambience")

    # --- fuel, lube and tires

    @on.switch("s_pit_fuel", "s_pit_lube", "s_pit_tires")
    def fill(self, switch):
        """Under green, the pit's targets are only a bell (Red Line's own sounds aside)."""
        if not self.is_running("green_flag"):
            self.fill_up(switch.removeprefix("s_pit_"))
        elif not self.is_running("red_line"):
            self.play_sound("bell")

    def fill_up(self, resource):
        if level(self.player, resource) == FULL:
            self.play_sound("bell")
        else:
            self.top_up(resource)
        if resource == "tires":
            self.post("tire_change_offered")        # hards or softs (`tire_change`)
        self.race_if_full()

    def top_up(self, resource):
        setattr(self.player, f"level_{resource}", FULL)
        self.post(f"pit_{resource}_filled")
        self.play_sound(f"pit_{resource}")

    @on.event("tune_up")
    def tuned_up(self, resource):
        """The left inlane's Tune Up picked a low one (`tune_up`)."""
        self.top_up(resource)
        self.race_if_full()

    def race_if_full(self):
        if is_full(self.player) and not self.is_running("under_red"):
            self.post("green_flag")

    def remind_about_fuel(self):
        """A player who hasn't scored yet hears what to shoot, every so often."""
        if self.player.score < 10:
            self.play_sound("fuel")

    def adjust_score(self, points, source):
        """The left lanes score nothing, in any mode, while they're bridged: a flip sets them
        off."""
        is_bridged = not self.machine.variables.get("is_left_lanes_working")
        if source in LEFT_LANES and is_bridged:
            return 0
        return points

    # --- sounds

    @on.event("ball_plunged")
    def rev(self):
        if self.player.score > 0:
            self.play_sound("rev")
