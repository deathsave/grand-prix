"""Two skill shots, both 25,000 points and a Luxury step.

- **Backfire:** plunge from the pit into the Backfire Hole, hitting one other switch at most on the
  way. Everything's filled, and it's racing.
- **Off the Line:** plunge under a green flag, right on the countdown's final ding.

Both are for the ball's initial launch only. A later plunge on the same ball (a ball save's, the
outlane save's, a multiball's) lights neither, and isn't late. A plunge that rolls back doesn't
count as the launch.
"""

from vukery import Mode, SkillShot, on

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
    scoring = {"skill_backfire_hit": SKILL_SHOT, "off_the_line_hit": SKILL_SHOT}

    backfire = SkillShot(           # off the launch, from the pit: not under green
        "s_hole_backfire",
        lasts=BACKFIRE_FOR,
        hits_before=1,              # one other switch on the way still counts
        show=swerve,
        will_block=True,
        name="skill_backfire",
    )
    on_the_ding = SkillShot(        # the hole too: a plunge the lane didn't see
        ("ball_plunged", "s_hole_backfire"),
        lit_on="off_the_line_open",
        lasts=OFF_THE_LINE_FOR,
        name="off_the_line",
    )

    @on.event("mode_green_flag_started")
    def racing(self):
        self.backfire.disable()

    @on.event("mode_green_flag_stopped")
    def pitted(self):
        self.backfire.enable()

    @on.event("skill_backfire_hit")
    def made_backfire(self):
        """A full car, and a Luxury step: Green Flag starts on it."""
        for resource in RESOURCES:
            setattr(self.player, f"level_{resource}", FULL)
        step(self.player, "luxury")
        self.play_sound("skill_shot")

    @on.event("off_the_line_hit")
    def made_off_the_line(self):
        step(self.player, "luxury")
        self.play_sound("good")
        self.play_show(off_the_line_chimes, loops=0)
        self.show_scene(off_the_line, priority=1000, seconds=SHOWN_FOR)

    @on.event("off_the_line_missed")
    def late(self):
        if self.machine.switches.is_active("s_shooter_lane"):     # still sitting there
            self.play_sound("late")
            self.post("off_the_line_late")
