"""Hold the right flipper in a game, and the Pit Crew's tip for what's being played slides in from
the right, with a word from the crew. Let go and it slides back out. A hint in the top right corner,
over whatever's showing, says so."""

from vukery import Mode, on

from ..shared.tips import tip_for
from .scenes import evil_tip_in_play, tip_hint, tip_in_play

HOLD_FOR = 3                  # seconds, so cradling a ball doesn't bring it up
CALLOUT_WAITS = 1             # seconds behind another callout: it's no use later


class HoldForTip(Mode):
    priority = 6000           # over every mode's scenes
    start_on = "mode_pit_started"
    scenes = (tip_in_play, evil_tip_in_play, tip_hint)

    def mode_start(self):
        self.shown = None
        self.show_scene(tip_hint, is_overlay=True)

    @on.event("sw_right_flipper")
    def held(self):
        if self.is_running("tire_change"):      # both flippers answer its question
            return
        self.delay("tip", HOLD_FOR, self.show_tip)

    @on.event("sw_right_flipper_inactive")
    def let_go(self):
        self.cancel_delay("tip")
        if self.shown is None:
            return
        self.remove_scene(self.shown, exits="right")
        self.shown = None
        self.show_scene(tip_hint, is_overlay=True)

    @on.event("mode_tire_change_started")
    def asked(self):
        self.remove_scene(tip_hint)               # its question has the flippers

    @on.event("mode_tire_change_stopped")
    def answered(self):
        if self.shown is None:
            self.show_scene(tip_hint, is_overlay=True)

    def show_tip(self):
        tip = self.current_tip()
        if tip is None or self.machine.game.is_tilted:
            return
        self.shown = evil_tip_in_play if tip.is_evil else tip_in_play
        self.remove_scene(tip_hint)
        self.show_scene(self.shown, enters="right")

        lines = {f"line{number}": "" for number in (1, 2, 3, 4)}
        lines |= {f"line{number}": line for number, line in enumerate(tip.held(), start=1)}
        self.publish(title=tip.title, color=tip.color, picture=tip.picture, **lines)
        self.play_sound("tip_callout", max_queue_time=CALLOUT_WAITS)

    def current_tip(self):
        """The tip for the highest mode that's running and has one."""
        running = [mode for mode in self.machine.modes.running() if not mode.is_stopping]
        tips = [tip_for(mode.name) for mode in running]          # the highest comes first
        return next((tip for tip in tips if tip is not None), None)
