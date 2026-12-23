"""Green Flag: the race. The main mode, under every multiball.

The car races until something wears out, then it's back to the pit. Laps, spins and the two
standing targets fill the chains that light the multiballs. Every third time around, the Racing Gods
decide what happens (`racing_gods`).

A lap starts and ends at the spinner, the start/finish line, with the Grooveline lane in between:
spinner, lane, spinner. It's timed: a good one gets a callout and a bonus, and two good ones in a
row light 2X. A really slow one gets a diss.
"""

from vukery import Mode, Music, Score, on
from vukery.shows import flash

from ..shared.chains import FULL, step
from ..shared.cues import fuel_up
from ..shared.theme import LIME
from .laps import LapTimer
from .scenes import good_lap, green_flag, turn

LAP = 25000
GOOD_LAP = 10                 # seconds: faster is a good lap, with a callout and a bonus
GOOD_LAP_BONUS = 5000         # times the multiplier
GOOD_LAP_FOR = 2              # seconds its time is on the apron
TURN_FOR = 1                  # seconds each turn, and an ordinary lap, is on the apron
SLOW_LAP = 30                 # seconds: slower, and the driver hears about it
POPS_A_LAP = 10               # rubbing is racing

MUSIC_AFTER = 6               # the race's start, or a multiball's end


def racing(points):
    """Points times the multiplier, instead of the pit's."""
    return Score(lambda mode: points * mode.player.multiplier, will_block=True)


SCORING = {
    # 500 for Luxury's pops: less than Backfire Pops', which block this
    "sw_tag_pops": Score(
        lambda mode: (500 if mode.is_running("luxury") else 50)
        * mode.player.multiplier,
        will_block=True,
    ),
    "s_grooveline": racing(500),
    "s_hole_backfire": racing(2500),
    "s_hole_prix": racing(500),
    "s_hole_grand": racing(500),
    "s_spinner": racing(50),
    "s_target_save": racing(50),
    "s_target_bonus": racing(50),
    "s_swerve1": racing(50),
    "s_swerve2": racing(50),
    "s_slingshot1": racing(50),
    "s_slingshot2": racing(50),
    "s_inlane1": racing(150),
    "s_inlane2": racing(150),
    "s_outlane1": racing(250),
    "s_outlane2": racing(250),
    "lap_complete": lambda mode: LAP * mode.on_softs() * mode.player.multiplier,
}


class GreenFlag(Mode):
    priority = 2000
    start_on = (
        "green_flag",
        "skill_backfire_hit",
        "backfire_complete",
        "under_red_cleared",
    )
    stop_on = (
        "pit_required_fuel",
        "pit_required_lube",
        "pit_required_tires",
        "pit_required",           # several at once
        "green_flag_bad_luck",
        "mode_under_red_started",
    )
    scenes = (green_flag, good_lap, turn)
    music = Music("blinding_lights", after=MUSIC_AFTER)    # a multiball's takes over

    player_vars = {
        "lap_count": 0,
        "is_green_flag_completed": 0,     # has raced
        "rubs": 0,                        # pops toward a lap
        **{f"{chain}_chain": 0 for chain in FULL},
    }

    scoring = SCORING

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs
        fuel_up(cue)

    def mode_start(self, on_the_grid=0):
        self.lap = LapTimer()
        self.good_laps = 0                # in a row
        self.times_around = 0

        self.player.is_green_flag_completed = 1
        self.player.resume_green_flag = 0

        self.show_scene(green_flag)
        self.post("green_flag_lined_up", on_the_grid=on_the_grid)     # the countdown starts
        self.play_show(flash("tag_lights_mode", LIME, every=0.33))

    def on_softs(self):
        """2 on soft tires, which make a lap worth twice as much (`tire_change`), or 1."""
        return 2 if self.player.is_on_softs else 1

    def mode_stop(self):
        game = self.machine.game
        if game and game.balls_in_play > 0 and not self.is_running("under_red"):
            self.post("start_backfire_qualification")

    @on.event("ball_will_end")
    def carry_over(self):
        self.player.resume_green_flag = 1      # the pit starts it again with the next ball

    # --- laps

    @on.switch("s_spinner")
    def spinner(self):
        """The start/finish line: the end of a lap, if the ball's been around, and the start of
        the next (turn 1)."""
        now = self.machine.now()
        if not self.lap.is_crossing(now):
            return

        seconds = self.lap.cross(now)
        if seconds is None:
            self.show_turn("Turn 1")
        else:
            self.finish_lap(seconds)

    @on.switch("s_grooveline")
    def came_around(self):
        """Through the Grooveline lane: a Grooveline step every pass (a lap lights another), and
        turn 2, seen, so the player knows it counted."""
        step(self.player, "grooveline")
        if self.lap.come_around(self.machine.now()):
            self.show_turn("Turn 2")

    def show_turn(self, words):
        # over the race, under a multiball's scenes
        self.publish(turn=words)
        self.show_scene(turn, priority=1, seconds=TURN_FOR)

    def finish_lap(self, seconds):
        good = seconds < GOOD_LAP
        twice = self.player.multiplier == 2        # at 2X a lap counts twice
        self.good_laps = self.good_laps + 1 if good else 0

        self.player.lap_count += 2 if twice else 1
        if not good:                               # a good lap has its own scene
            self.show_turn(f"Lap {self.player.lap_count} complete!")
        self.post("lap_complete", seconds=seconds, good=good)
        self.go_around()
        if twice:
            step(self.player, "grooveline")

    @on.event("lap_complete", priority=-1)         # after the lap has scored
    def lap_time(self, seconds=0.0, good=False):
        if good:
            self.good_lap(seconds)
        elif seconds > SLOW_LAP:
            self.play_sound("diss")

    def good_lap(self, seconds):
        bonus = GOOD_LAP_BONUS * self.player.multiplier

        self.score(bonus, "good_lap")
        self.publish(lap_time=f"{seconds:.1f}", lap_bonus=bonus)
        # over the race, under a multiball's scenes
        self.show_scene(good_lap, priority=1, seconds=GOOD_LAP_FOR)
        self.play_sound("compliment")
        if self.good_laps >= 2 and self.player.multiplier == 1:
            self.player.multiplier = 2

    @on.switch("s_pop1", "s_pop2")
    def rubbing_is_racing(self):
        rubs = self.player.rubs + 1
        self.player.rubs = rubs % POPS_A_LAP
        if rubs >= POPS_A_LAP:
            self.go_around()

    def go_around(self):
        """Once around the track: a lap, or enough rubbing."""
        self.times_around += 1
        step(self.player, "luxury")
        step(self.player, "grooveline")
        self.post("went_around", times=self.times_around)
