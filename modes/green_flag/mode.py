"""Green Flag: the race. The main mode, under every multiball.

The car races until something wears out, then it's back to the pit. Laps, spins and the two
standing targets fill the chains that light the multiballs. Every third time around, the Racing Gods
decide what happens (`racing_gods`).

A lap starts and ends at the spinner, the start/finish line, with the Grooveline lane in between:
spinner, lane, spinner. It's timed: a good one gets a callout and a bonus, and two good ones in a
row light 2X. A really slow one gets a diss.
"""

from vukery import BLOCK, Mode, Score, on
from vukery.shows import flash

from ..shared.chains import FULL, count, is_full, step
from ..shared.score_displays import SCORE_DISPLAYS
from ..shared.theme import LIME, ORANGE, RED, YELLOW
from .scenes import countdown, get_ready, good_lap, green_flag, turn
from .shows import grooveline_run, lap_chaser, under_green

LAP = 25000
GOOD_LAP = 10                 # seconds: faster is a good lap, with a callout and a bonus
GOOD_LAP_BONUS = 5000         # times the multiplier
GOOD_LAP_FOR = 2              # seconds its time is on the apron
ON_THE_GRID_FOR = 1           # seconds in the shooter lane before a flipper starts the countdown
TURN_FOR = 1                  # seconds each turn, and an ordinary lap, is on the apron
SLOW_LAP = 30                 # seconds: slower, and the driver hears about it
NEW_PASS = 1                  # seconds without a spin: the next spin is the ball crossing the line
AROUND_FOR = 0.5              # seconds from the Grooveline lane before a spinner pass ends the lap
POPS_A_LAP = 10               # rubbing is racing
RESOURCES = ("fuel", "lube", "tires")

MUSIC_AFTER = 6               # the race's start, or a multiball's end
CROWD_AFTER = 7
TRACK_SOUND_AFTER = 1         # once the flag has dropped
NOTES = ("fn", "gn", "bb", "cn")      # the pops play one

COUNTDOWN_COLORS = {3: RED, 2: ORANGE, 1: YELLOW}
COUNTDOWN_FOR = 1.5           # past its second, so the next number always takes over
OVER_EVERYTHING = 2000        # the countdown's scenes, over a multiball's


def racing(points):
    """Points times the multiplier, instead of the pit's."""
    return Score(lambda mode: points * mode.player.multiplier, block=True)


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
    scenes = (green_flag, get_ready, countdown, good_lap, turn)

    player_vars = {
        "lap_count": 0,
        "is_green_flag_completed": 0,     # has raced
        "rubs": 0,                        # pops toward a lap
        **{f"{chain}_chain": 0 for chain in FULL},
    }

    scoring = {
        # 500 for Luxury's pops: less than Backfire Pops', which block this
        "sw_tag_pops": Score(
            lambda mode: (500 if mode.is_running("luxury") else 50)
            * mode.player.multiplier,
            block=True,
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

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs: fuel up from the pit
        cue.start_game()
        cue.plunge()
        cue.switch("s_pit_fuel")

    def mode_start(self, on_the_grid=0):
        self.on_the_grid = bool(on_the_grid)     # a new ball's: the countdown waits for the player
        self.lap_started = None           # when the ball crossed the line, at the spinner
        self.coming_around = False        # it's through the Grooveline lane: the spinner ends it
        self.came_around_at = None
        self.is_too_soon = False          # this spinner pass came too soon after the lane
        self.last_spin = None
        self.good_laps = 0                # in a row
        self.times_around = 0

        self.player.is_green_flag_completed = 1
        self.player.resume_green_flag = 0

        self.show_scene(green_flag)
        self.show_scene(get_ready, priority=OVER_EVERYTHING)
        if not self.on_the_grid:
            self.play_show(under_green, loops=0)
        self.play_show(flash("tag_lights_mode", LIME, every=0.33))
        self.show_grooveline_ready()

        self.delay("music", MUSIC_AFTER, self.play_music)
        self.delay("crowd", CROWD_AFTER, self.play_crowd)

    def on_softs(self):
        """2 on soft tires, which make a lap worth twice as much (`tire_change`), or 1."""
        return 2 if self.player.tires == "Softs" else 1

    def mode_stop(self):
        self.stop_sound("blinding_lights")
        self.stop_sound("at_the_track")
        game = self.machine.game
        if game and game.balls_in_play > 0 and not self.is_running("under_red"):
            self.post("start_backfire_qualification")

    @on.event("ball_will_end")
    def carry_over(self):
        self.player.resume_green_flag = 1      # the pit starts it again with the next ball

    # --- laps

    @on.switch("s_spinner")
    def spinner(self):
        """A pass spins it many times: only its first spin crosses the line. A pass under half a
        second after the Grooveline lane doesn't count for laps, spin as it may: the next does."""
        now = self.machine.now()
        new_pass = self.last_spin is None or now - self.last_spin > NEW_PASS
        self.last_spin = now
        if new_pass:
            around = now - self.came_around_at if self.coming_around else AROUND_FOR
            self.is_too_soon = around < AROUND_FOR
        if self.is_too_soon:
            return

        if self.coming_around or new_pass:
            self.cross_the_line(now)

    @on.switch("s_grooveline")
    def came_around(self):
        """Through the Grooveline lane: a Grooveline step every pass (a lap lights another), and
        turn 2, heard and seen, so the player knows it counted."""
        step(self.player, "grooveline")
        if self.lap_started is None or self.coming_around:
            return

        self.coming_around = True
        self.came_around_at = self.machine.now()
        self.track_sound("whoosh")
        self.show_turn("Turn 2")

    def cross_the_line(self, now):
        """The end of a lap, if the ball's been around, and the start of the next (turn 1)."""
        if self.coming_around:
            self.coming_around = False
            self.finish_lap(now - self.lap_started)
        else:
            self.show_turn("Turn 1")
        self.lap_started = now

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

    # --- the other chains (spins light Luxury in their own mode, `spins`)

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

    @on.event("player_grooveline_chain", "multiball_started", "multiball_stopped")
    def show_grooveline_ready(self):
        if is_full(self.player, "grooveline") and not self.is_running("multiball"):
            self.play_show(grooveline_run)
        else:
            self.stop_show(grooveline_run)

    # --- wear and tear

    @on.event("green_flag_degrade_fuel", "green_flag_degrade_lube", "green_flag_degrade_tires")
    def wear_one(self, event):
        self.wear(event.removeprefix("green_flag_degrade_"))

    @on.event("green_flag_degrade_all")
    def wear_everything(self):
        self.wear(*RESOURCES)

    @on.switch("s_disqualifier")
    def drop_target(self):
        self.wear(self.machine.random.choice(RESOURCES))

    def wear(self, *resources):
        """A level off each. One that runs out means a pit stop, but not during a multiball: there,
        nothing goes below its last level."""
        in_multiball = self.is_running("multiball")
        least = 1 if in_multiball else 0
        spent = [
            name
            for name in resources
            if self.player.get(f"level_{name}") <= 1 and not in_multiball
        ]
        for name in resources:
            level = self.player.get(f"level_{name}")
            setattr(self.player, f"level_{name}", max(level - 1, least))

        match resources, spent:
            case _, []:
                pass
            case (resource,), _:
                self.post(f"pit_required_{resource}")
            case _:
                self.post("pit_required")

    # --- the countdown (the under_green show posts it, with its chimes)

    @on.event("sw_left_flipper", "sw_right_flipper")
    def flipped(self):
        """A ball starting under green sits on the grid until the player hits a flipper, once it's
        been in the shooter lane a moment: not a flip left over from the last ball or its bonus."""
        if self.machine.switches.is_active("s_shooter_lane", ON_THE_GRID_FOR):
            self.lights_out()

    @on.event("ball_plunged")         # without a flip first: it's racing anyway
    def lights_out(self):
        if not self.on_the_grid:
            return
        self.on_the_grid = False
        self.play_show(under_green, loops=0)

    @on.event(*(f"off_the_line_countdown{number}" for number in COUNTDOWN_COLORS))
    def count_down(self, event):
        number = int(event.removeprefix("off_the_line_countdown"))

        self.remove_scene(get_ready)
        self.publish(
            flag=number,
            countdown=number,
            countdown_color=COUNTDOWN_COLORS[number],
            race="",
        )
        self.show_scene(countdown, priority=OVER_EVERYTHING)
        self.segment_display(SCORE_DISPLAYS.values(), str(number) * 7)
        self.delay("countdown", COUNTDOWN_FOR, self.end_countdown)

    def end_countdown(self):
        self.remove_scene(countdown)
        self.segment_display(SCORE_DISPLAYS.values(), None)

    @on.event("green_flag_dropped")
    def go(self):
        self.segment_display(SCORE_DISPLAYS.values(), None)
        # the same scene, so flag-1 fades into flag-0 (they're off)
        self.publish(flag=0, countdown="", race="Race!")
        self.show_scene(countdown, priority=OVER_EVERYTHING)
        self.delay("countdown", COUNTDOWN_FOR, self.end_countdown)
        self.play_sound("real_pit", delay=TRACK_SOUND_AFTER)

    # --- music

    def play_music(self):
        if not self.is_running("multiball"):
            self.play_sound("blinding_lights", loops=-1)

    def play_crowd(self):
        if not self.is_running("red_line"):      # which has its own
            self.play_sound("at_the_track", loops=-1, priority=5000)

    @on.event("multiball_started")
    def multiball_music(self):
        self.cancel_delay("music")
        self.stop_sound("blinding_lights")

    @on.event("multiball_stopped")
    def race_music(self):
        self.delay("music", MUSIC_AFTER, self.play_music)

    @on.event("mode_red_line_started")
    def hush_crowd(self):
        self.stop_sound("at_the_track")

    @on.event("mode_red_line_stopped")
    def crowd_is_back(self):
        self.play_crowd()

    # --- the sounds of the track, instead of the pit's bell. Red Line makes its own

    def track_sound(self, sound):
        if not self.is_running("red_line"):
            self.play_sound(sound)

    @on.event("sw_tag_bell")
    def no_bell(self):
        return BLOCK

    @on.event("sw_tag_pops")
    def pops(self):
        if not self.is_running("luxury"):        # which rains coins
            self.track_sound(self.machine.random.choice(NOTES))

    @on.event("sw_tag_slings")
    def slings(self):
        self.track_sound("boing")

    @on.event("sw_tag_swerve")
    def swerve(self):
        self.track_sound("swerve")

    @on.event("sw_tag_rev")
    def rev(self):
        self.track_sound("rev")
        self.play_show(flash("l_tach", every=0.67), key="tach", loops=0)

    @on.switch("s_inlane2")
    def swoop(self):
        self.track_sound("swoop")

    @on.event("went_around")
    def fly_by(self):
        self.play_show(lap_chaser(LIME), loops=0)
        self.fly_past()

    @on.event("chain_complete")
    def fly_past(self):
        self.track_sound("fly_by")
