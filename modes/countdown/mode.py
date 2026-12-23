"""The countdown, as Green Flag starts: Get Ready, then three dings count down with the signal
lights, on the apron (3, 2, 1, over the flags) and on the score displays, and the flag drops: Race!

A new ball's waits on the grid, in the shooter lane, until the player hits a flipper (or plunges).
"""

from vukery import Mode, on

from ..shared.cues import fuel_up
from ..shared.score_displays import SCORE_DISPLAYS
from ..shared.theme import ORANGE, RED, YELLOW
from .scenes import countdown, get_ready
from .shows import under_green

ON_THE_GRID_FOR = 1           # seconds in the shooter lane before a flipper starts the countdown
TRACK_SOUND_AFTER = 1         # once the flag has dropped
COLORS = {3: RED, 2: ORANGE, 1: YELLOW}
NUMBER_FOR = 1.5              # past its second, so the next number always takes over


class Countdown(Mode):
    priority = 4000           # over a multiball's scenes
    start_on = "green_flag_lined_up"
    stop_on = "mode_green_flag_stopped"
    scenes = (get_ready, countdown)

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs
        fuel_up(cue)

    def mode_start(self, on_the_grid=0):
        self.on_the_grid = bool(on_the_grid)     # a new ball's: the countdown waits for the player
        self.show_scene(get_ready)
        if not self.on_the_grid:
            self.play_show(under_green, loops=0)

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

    # the under_green show posts them, with its chimes
    @on.event(*(f"off_the_line_countdown{number}" for number in COLORS))
    def count_down(self, event):
        number = int(event.removeprefix("off_the_line_countdown"))

        self.remove_scene(get_ready)
        self.publish(
            flag=number,
            countdown=number,
            countdown_color=COLORS[number],
            race="",
        )
        self.show_scene(countdown)
        self.segment_display(SCORE_DISPLAYS.values(), str(number) * 7)
        self.delay("countdown", NUMBER_FOR, self.end_countdown)

    def end_countdown(self):
        self.remove_scene(countdown)
        self.segment_display(SCORE_DISPLAYS.values(), None)

    @on.event("green_flag_dropped")
    def go(self):
        self.segment_display(SCORE_DISPLAYS.values(), None)
        # the same scene, so flag-1 fades into flag-0 (they're off)
        self.publish(flag=0, countdown="", race="Race!")
        self.show_scene(countdown)
        self.delay("countdown", NUMBER_FOR, self.end_countdown)
        self.play_sound("real_pit", delay=TRACK_SOUND_AFTER)
