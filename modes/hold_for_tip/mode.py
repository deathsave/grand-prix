"""Hold both flippers in a game, and the Pit Crew's tip for what's being played slides in from the
right, with a word from the crew. Let go of either one and it slides back out."""

from typing import Any

from vukery import Mode, on

from ..tips.tips import Tip, tip_for
from .scenes import evil_tip_in_play, tip_in_play

HOLD_FOR = 5                  # seconds, so cradling a ball doesn't bring it up
CALLOUT_WAITS = 1             # seconds behind another callout: it's no use later


class HoldForTip(Mode):
    priority = 6000           # over every mode's scenes
    start_on = "mode_pit_started"
    scenes = (tip_in_play, evil_tip_in_play)

    def mode_start(self, **_: Any) -> None:
        self.shown: Any = None

    @on.event("flipper_cancel")
    def both_down(self, **_: Any) -> None:
        self.delay("tip", HOLD_FOR, self.show_tip)

    @on.event("sw_left_flipper_inactive")
    @on.event("sw_right_flipper_inactive")
    def let_go(self, **_: Any) -> None:
        self.cancel_delay("tip")
        if self.shown is None:
            return
        self.remove_scene(self.shown, exits="right")
        self.shown = None

    def show_tip(self) -> None:
        tip = self.current_tip()
        if tip is None or self.machine.game.tilted:
            return
        self.shown = evil_tip_in_play if tip.is_evil else tip_in_play
        self.show_scene(self.shown, enters="right")

        lines = {f"line{number}": "" for number in (1, 2, 3, 4)}
        lines |= {f"line{number}": line for number, line in enumerate(tip.lines, start=1)}
        self.publish(title=tip.title, color=tip.color, picture=tip.picture, **lines)
        self.play_sound("tip_callout", max_queue_time=CALLOUT_WAITS)

    def current_tip(self) -> Tip | None:
        """The tip for the highest mode that's running and has one."""
        running = [mode for mode in self.machine.modes.running() if not mode.stopping]
        tips = [tip_for(mode.name) for mode in running]          # the highest comes first
        return next((tip for tip in tips if tip is not None), None)
