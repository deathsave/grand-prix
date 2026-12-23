"""Two skill shots, both 25,000 points and a Luxury step.

- **Backfire:** plunge from the pit into the Backfire Hole. Everything's filled, and it's racing.
- **Off the Line:** plunge under a green flag, right on the countdown's final ding.

Both are for the ball's initial launch only. A later plunge on the same ball (a ball save's, the
outlane save's, a multiball's) lights neither, and isn't late. A plunge that rolls back doesn't
count as the launch.
"""

from vukery import BLOCK, Mode, on

from ..shared.chains import step
from ..shared.resources import FULL, RESOURCES
from .scenes import off_the_line
from .shows import off_the_line_chimes, swerve

SKILL_SHOT = 25000
BACKFIRE_FOR = 7              # from the plunge
SHOWN_FOR = 3
OFF_THE_LINE_FOR = 0.9        # from 0.4 s before the ding. A plunge counts 0.08 s after it happens


class SkillShots(Mode):
    priority = 3500           # the hole's skill shot comes before its ordinary points
    start_on = "mode_pit_started"
    scenes = (off_the_line,)

    def mode_start(self):
        self.backfire_lit = False
        self.off_the_line_open = False
        self.launched = False     # the ball's initial launch is done: no more skill shots

    # --- Backfire

    @on.event("ball_plunged")
    def plunged(self):
        if self.launched:                # a save's ball, or a multiball's: not the launch
            self.close_window()
            return
        self.launched = True

        if self.off_the_line_open:
            self.made_off_the_line()
        elif not self.is_running("green_flag"):
            self.backfire_lit = True
            self.play_show(swerve)
            self.delay("backfire", BACKFIRE_FOR, self.backfire_over)

    @on.event(
        "ball_rolled_back",   # the next plunge gets the full time again
        "mode_green_flag_started",
    )
    def backfire_over(self):
        self.backfire_lit = False
        self.cancel_delay("backfire")
        self.stop_show(swerve)

    @on.switch("s_hole_backfire")
    def backfire_hole(self):
        if self.off_the_line_open:
            self.made_off_the_line()
            return None
        if not self.backfire_lit:
            return None

        self.made_backfire()
        return BLOCK

    def made_backfire(self):
        """A full car, and a Luxury step: Green Flag starts on it."""
        self.backfire_over()
        for resource in RESOURCES:
            setattr(self.player, f"level_{resource}", FULL)
        self.score(SKILL_SHOT, "skill_backfire_hit")
        step(self.player, "luxury")
        self.play_sound("skill_shot")
        self.post("skill_backfire_hit")

    # --- Off the Line

    @on.event("off_the_line_open")
    def open_window(self):
        self.off_the_line_open = True
        self.delay("off_the_line", OFF_THE_LINE_FOR, self.window_over)

    @on.event("ball_rolled_back")        # it never left: the next plunge is the launch
    def not_launched(self):
        self.launched = False

    def close_window(self):
        self.off_the_line_open = False
        self.cancel_delay("off_the_line")

    def window_over(self):
        self.off_the_line_open = False
        if self.launched:                # what's in the lane isn't the ball's launch
            return
        if self.machine.switches.is_active("s_shooter_lane"):
            self.play_sound("late")              # still sitting there
            self.post("off_the_line_late")

    def made_off_the_line(self):
        self.off_the_line_open = False
        self.cancel_delay("off_the_line")

        self.score(SKILL_SHOT, "off_the_line_hit")
        step(self.player, "luxury")
        self.play_sound("good")
        self.play_show(off_the_line_chimes, loops=0)
        self.show_scene(off_the_line, priority=1000, seconds=SHOWN_FOR)
        self.post("off_the_line_hit")
