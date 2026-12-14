"""Green Flag: the race. The main mode, under every multiball.

The car races until something wears out, then it's back to the pit. Laps (the spinner, then the
Grooveline lane), spins and the two standing targets fill the chains that light the multiballs.
Every third time around, the Racing Gods decide what happens (`racing_gods`).
"""

from typing import Any

from vukery import BLOCK, Mode, Score, on
from vukery.shows import flash

from ..multiballs.running import is_running, multiball_running
from ..pit.theme import LIME, ORANGE, RED, YELLOW
from .chains import FULL, count, is_full, step
from .scenes import countdown, get_ready, green_flag, race
from .shows import grooveline_run, lap_chaser, under_green

LAP = 5000
SPINS_A_STEP = 8              # of the spinner, or swerves, for a Luxury step
POPS_A_LAP = 20               # rubbing is racing
QUICK_LAP = 15                # two laps this close together light 2X
RESOURCES = ("fuel", "lube", "tires")

MUSIC_AFTER = 6               # the race's start, or a multiball's end
CROWD_AFTER = 7
TRACK_SOUND_AFTER = 1         # once the flag has dropped
NOTES = ("fn", "gn", "bb", "cn")      # the pops play one

COUNTDOWN_COLORS = {3: RED, 2: ORANGE, 1: YELLOW}
COUNTDOWN_FOR = 1.5           # past its second, so the next number always takes over
OVER_EVERYTHING = 2000        # the countdown's scenes, over a multiball's


def racing(points: int) -> Score:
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
    scenes = (green_flag, get_ready, countdown, race)

    player_vars = {
        "lap_count": 0,
        "is_green_flag_completed": 0,     # has raced
        "spin_counter_count": 0,          # spins toward a Luxury step
        "rubs": 0,                        # pops toward a lap
        **{f"{chain}_counter_count": 0 for chain in FULL},
    }

    scoring = {
        # 500 for Luxury's pops: less than Backfire Pops', which block this
        "sw_tag_pops": Score(
            lambda mode: (500 if is_running(mode.machine, "luxury") else 50)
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
        "lap_complete": lambda mode: LAP * mode.player.multiplier,
    }

    def mode_start(self, **_: Any) -> None:
        self.coming_around = False        # the spinner's hit: the Grooveline lane makes it a lap
        self.times_around = 0
        self.last_lap: float | None = None

        self.player.is_green_flag_completed = 1
        self.player.resume_green_flag = 0

        self.show_scene(green_flag)
        self.show_scene(get_ready, priority=OVER_EVERYTHING)
        self.play_show(under_green, loops=0)
        self.play_show(flash("tag_lights_mode", LIME, every=0.33))
        self.show_grooveline_ready()

        self.delay("music", MUSIC_AFTER, self.play_music)
        self.delay("crowd", CROWD_AFTER, self.play_crowd)

    def mode_stop(self, **_: Any) -> None:
        self.stop_sound("blinding_lights")
        self.stop_sound("at_the_track")
        self.machine.modes["score_displays"].remove("countdown")

        game = self.machine.game
        if game and game.balls_in_play > 0 and not is_running(self.machine, "under_red"):
            self.post("start_backfire_qualification")

    @on.event("ball_will_end")
    def carry_over(self, **_: Any) -> None:
        self.player.resume_green_flag = 1      # the pit starts it again with the next ball

    # --- laps

    @on.switch("s_spinner")
    def spinner(self) -> None:
        self.coming_around = True
        if not self.count_spins():
            chime = (self.player.spin_counter_count - 1) % 3 + 1
            self.machine.coils[f"c_chime{chime}"].pulse()

    @on.switch("s_grooveline")
    def came_around(self) -> None:
        if not self.coming_around:
            return
        self.coming_around = False

        now = self.machine.clock.now()
        quick = self.last_lap is not None and now - self.last_lap <= QUICK_LAP
        twice = self.player.multiplier == 2        # at 2X a lap counts twice
        self.last_lap = now

        self.player.lap_count += 2 if twice else 1
        self.post("lap_complete", quick=quick)
        self.go_around()
        if twice:
            step(self.player, "grooveline")

    @on.event("lap_complete", priority=-1)         # after the lap has scored
    def quick_lap(self, quick: bool = False, **_: Any) -> None:
        if quick and self.player.multiplier == 1:
            self.player.multiplier = 2

    @on.switch("s_pop1")
    @on.switch("s_pop2")
    def rubbing_is_racing(self) -> None:
        rubs = self.player.rubs + 1
        self.player.rubs = rubs % POPS_A_LAP
        if rubs >= POPS_A_LAP:
            self.go_around()

    def go_around(self) -> None:
        """Once around the track: a lap, or enough rubbing."""
        self.times_around += 1
        step(self.player, "luxury")
        step(self.player, "grooveline")
        self.post("went_around", times=self.times_around)

    # --- the other chains

    @on.switch("s_swerve1")
    @on.switch("s_swerve2")
    def count_swerve(self) -> None:
        self.count_spins()

    def count_spins(self) -> bool:
        """With the multiplier, each spin counts that many times. True if that's a Luxury step."""
        spins = self.player.spin_counter_count + self.player.multiplier
        complete = spins >= SPINS_A_STEP
        self.player.spin_counter_count = 0 if complete else spins

        if complete:
            for chime in (1, 2, 3):
                self.machine.coils[f"c_chime{chime}"].pulse()
            self.post("spins_complete")
            step(self.player, "luxury")
        return complete

    @on.switch("s_target_save")
    def grand_target(self) -> None:
        if step(self.player, "grand"):
            self.player.is_outlane_save_lit = 1
            self.post("chain_complete", chain="grand")

    @on.switch("s_target_bonus")
    def prix_target(self) -> None:
        if step(self.player, "prix"):
            self.post("chain_complete", chain="prix")
            if count(self.player, "awareness") == 0:
                self.play_sound("awareness", delay=2)

    @on.event("player_grooveline_counter_count")
    @on.event("multiball_started")
    @on.event("multiball_stopped")
    def show_grooveline_ready(self, **_: Any) -> None:
        if is_full(self.player, "grooveline") and not multiball_running(self.machine):
            self.play_show(grooveline_run)
        else:
            self.stop_show(grooveline_run)

    # --- wear and tear

    @on.event("green_flag_degrade_fuel")
    def wear_fuel(self, **_: Any) -> None:
        self.wear("fuel")

    @on.event("green_flag_degrade_lube")
    def wear_lube(self, **_: Any) -> None:
        self.wear("lube")

    @on.event("green_flag_degrade_tires")
    def wear_tires(self, **_: Any) -> None:
        self.wear("tires")

    @on.event("green_flag_degrade_all")
    def wear_everything(self, **_: Any) -> None:
        self.wear(*RESOURCES)

    @on.switch("s_disqualifier")
    def drop_target(self) -> None:
        self.wear(self.machine.random.choice(RESOURCES))

    def wear(self, *resources: str) -> None:
        """A level off each. One that runs out means a pit stop."""
        spent = [name for name in resources if self.player.get(f"level_{name}") <= 1]
        for name in resources:
            level = self.player.get(f"level_{name}")
            setattr(self.player, f"level_{name}", max(level - 1, 0))

        match resources, spent:
            case _, []:
                pass
            case (resource,), _:
                self.post(f"pit_required_{resource}")
            case _:
                self.post("pit_required")

    # --- the countdown (the under_green show posts it, with its chimes)

    @on.event("off_the_line_countdown3")
    def three(self, **_: Any) -> None:
        self.count_down(3)

    @on.event("off_the_line_countdown2")
    def two(self, **_: Any) -> None:
        self.count_down(2)

    @on.event("off_the_line_countdown1")
    def one(self, **_: Any) -> None:
        self.count_down(1)

    def count_down(self, number: int) -> None:
        self.remove_scene(get_ready)
        self.publish(countdown=number, countdown_color=COUNTDOWN_COLORS[number])
        self.show_scene(countdown, priority=OVER_EVERYTHING)
        self.machine.modes["score_displays"].show("countdown", str(number) * 7)
        self.delay("countdown", COUNTDOWN_FOR, self.end_countdown)

    def end_countdown(self) -> None:
        self.remove_scene(countdown)
        self.machine.modes["score_displays"].remove("countdown")

    @on.event("green_flag_dropped")
    def go(self, **_: Any) -> None:
        self.end_countdown()
        self.show_scene(race, priority=OVER_EVERYTHING)
        self.delay("race", COUNTDOWN_FOR, lambda: self.remove_scene(race))
        self.play_sound("real_pit", delay=TRACK_SOUND_AFTER)

    # --- music

    def play_music(self) -> None:
        if not multiball_running(self.machine):
            self.play_sound("blinding_lights", loops=-1)

    def play_crowd(self) -> None:
        if not is_running(self.machine, "red_line"):      # which has its own
            self.play_sound("at_the_track", loops=-1, priority=5000)

    @on.event("multiball_started")
    def multiball_music(self, **_: Any) -> None:
        self.cancel_delay("music")
        self.stop_sound("blinding_lights")

    @on.event("multiball_stopped")
    def race_music(self, **_: Any) -> None:
        self.delay("music", MUSIC_AFTER, self.play_music)

    @on.event("mode_red_line_started")
    def hush_crowd(self, **_: Any) -> None:
        self.stop_sound("at_the_track")

    @on.event("mode_red_line_stopped")
    def crowd_is_back(self, **_: Any) -> None:
        self.play_crowd()

    # --- the sounds of the track, instead of the pit's bell. Red Line makes its own

    def track_sound(self, sound: str) -> None:
        if not is_running(self.machine, "red_line"):
            self.play_sound(sound)

    @on.event("sw_tag_bell")
    def no_bell(self, **_: Any) -> object:
        return BLOCK

    @on.event("sw_tag_pops")
    def pops(self, **_: Any) -> None:
        if not is_running(self.machine, "luxury"):        # which rains coins
            self.track_sound(self.machine.random.choice(NOTES))

    @on.event("sw_tag_slings")
    def slings(self, **_: Any) -> None:
        self.track_sound("boing")

    @on.event("sw_tag_swerve")
    def swerve(self, **_: Any) -> None:
        self.track_sound("swerve")

    @on.event("sw_tag_rev")
    def rev(self, **_: Any) -> None:
        self.track_sound("rev")
        self.play_show(flash("l_tach", every=0.67), key="tach", loops=0)

    @on.switch("s_inlane2")
    def swoop(self) -> None:
        self.track_sound("swoop")

    @on.event("went_around")
    def fly_by(self, **_: Any) -> None:
        self.play_show(lap_chaser(LIME), loops=0)
        self.fly_past()

    @on.event("chain_complete")
    def fly_past(self, **_: Any) -> None:
        self.track_sound("fly_by")
