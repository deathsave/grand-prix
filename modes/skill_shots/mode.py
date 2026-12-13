"""Two skill shots, both 25,000 points and a Luxury step.

- **Backfire:** plunge from the pit into the Backfire Hole. Everything's filled, and it's racing.
- **Off the Line:** plunge under a green flag, right on the countdown's final ding.
"""

from typing import Any

from vukery import BLOCK, Mode, on

from ..green_flag.chains import step
from ..multiballs.running import is_running
from .scenes import off_the_line
from .shows import off_the_line_chimes, swerve

SKILL_SHOT = 25000
BACKFIRE_FOR = 7              # from the plunge
OFF_THE_LINE_FOR = 0.9        # from 0.4 s before the ding. A plunge counts 0.08 s after it happens


class SkillShots(Mode):
    priority = 3500           # the hole's skill shot comes before its ordinary points
    start_on = "mode_pit_started"
    scenes = (off_the_line,)

    def mode_start(self, **_: Any) -> None:
        self.backfire_lit = False
        self.off_the_line_open = False

    # --- Backfire

    @on.event("shooter_lane_plunged")
    def plunged(self, **_: Any) -> None:
        if self.off_the_line_open:
            self.made_off_the_line()
        elif not is_running(self.machine, "green_flag"):
            self.backfire_lit = True
            self.play_show(swerve)
            self.delay("backfire", BACKFIRE_FOR, self.backfire_over)

    @on.event("shooter_lane_rolled_back")        # the next plunge gets the full time again
    @on.event("mode_green_flag_started")
    def backfire_over(self, **_: Any) -> None:
        self.backfire_lit = False
        self.cancel_delay("backfire")
        self.stop_show(swerve)

    @on.switch("s_hole_backfire")
    def backfire_hole(self) -> object:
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
    def open_window(self, **_: Any) -> None:
        self.off_the_line_open = True
        self.delay("off_the_line", OFF_THE_LINE_FOR, self.window_over)

    def window_over(self) -> None:
        self.off_the_line_open = False
        if self.machine.switches.is_active("s_shooter_lane"):
            self.play_sound("late")              # still sitting there
            self.post("off_the_line_late")

    def made_off_the_line(self) -> None:
        self.off_the_line_open = False
        self.cancel_delay("off_the_line")

        self.score(SKILL_SHOT, "off_the_line_hit")
        step(self.player, "luxury")
        self.play_sound("good")
        self.play_show(off_the_line_chimes, loops=0)
        self.show_scene(off_the_line, priority=1000)
        self.delay("scene", 3, lambda: self.remove_scene(off_the_line))
        self.post("off_the_line_hit")
