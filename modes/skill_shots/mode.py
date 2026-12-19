"""Two skill shots, both 25,000 points and a Luxury step.

- **Backfire:** plunge from the pit into the Backfire Hole. Everything's filled, and it's racing.
- **Off the Line:** plunge under a green flag, right on the countdown's final ding. Not with a
  ball a save put back: its plunge doesn't count, and it isn't late.
"""

from vukery import BLOCK, Mode, on

from ..shared.chains import step
from ..shared.saves import SAVED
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
        self.saved = False        # the next ball plunged is one a save put back

    # --- Backfire

    @on.event("ball_plunged")
    def plunged(self):
        was_saved, self.saved = self.saved, False
        if self.off_the_line_open and was_saved:
            self.close_window()
        elif self.off_the_line_open:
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

        self.backfire_over()
        for resource in ("fuel", "lube", "tires"):
            setattr(self.player, f"level_{resource}", 2)
        self.score(SKILL_SHOT, "skill_backfire_hit")
        step(self.player, "luxury")
        self.play_sound("skill_shot")
        self.post("skill_backfire_hit")          # Green Flag starts on it
        return BLOCK

    # --- Off the Line

    @on.event("off_the_line_open")
    def open_window(self):
        self.off_the_line_open = True
        self.delay("off_the_line", OFF_THE_LINE_FOR, self.window_over)

    @on.event(*SAVED, "outlane_save_redeemed")
    def ball_saved(self):
        self.saved = True

    def close_window(self):
        self.off_the_line_open = False
        self.cancel_delay("off_the_line")

    def window_over(self):
        self.off_the_line_open = False
        if self.saved:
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
