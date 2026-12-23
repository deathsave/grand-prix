"""The race's sounds, under green: the track's (the pops' notes, the slings, swerves, revs and
whooshes, a fly-by each time around), the tach on a rev, and the crowd. Red Line makes its own.
"""

from vukery import Mode, on
from vukery.shows import flash

from ..shared.cues import fuel_up
from ..shared.theme import LIME
from .shows import lap_chaser

CROWD_AFTER = 7               # seconds, once the race starts
NOTES = ("fn", "gn", "bb", "cn")      # the pops play one


class RaceSounds(Mode):
    priority = 2000           # with Green Flag
    start_on = "mode_green_flag_started"
    stop_on = "mode_green_flag_stopped"

    sounds = {
        "sw_tag_bell": None,                                # not the pit's bell
        "sw_tag_pops": lambda mode: mode.machine.random.choice(NOTES),
        "sw_tag_slings": "boing",
        "sw_tag_swerve": "swerve",
        "sw_tag_rev": "rev",
        "s_inlane2": "swoop",
        "chain_complete": "fly_by",
    }

    def cue(self, cue):         # vuk me's mode list, and game.cue in specs
        fuel_up(cue)

    def mode_start(self):
        self.delay("crowd", CROWD_AFTER, self.play_crowd)

    @on.switch("s_grooveline")
    def whoosh(self):
        self.track_sound("whoosh")

    @on.event("sw_tag_rev")
    def rev(self):
        self.play_show(flash("l_tach", every=0.67), key="tach", loops=0)

    @on.event("went_around")
    def fly_by(self):
        self.play_show(lap_chaser(LIME), loops=0)
        self.track_sound("fly_by")

    def track_sound(self, sound):
        """One its sounds table can't say: Red Line makes its own."""
        if not self.is_running("red_line"):
            self.play_sound(sound)

    # --- the crowd

    def play_crowd(self):
        if not self.is_running("red_line"):      # which has its own
            self.play_sound("at_the_track", loops=-1, priority=5000)

    @on.event("mode_red_line_started")
    def hush_crowd(self):
        self.stop_sound("at_the_track")

    @on.event("mode_red_line_stopped")
    def crowd_is_back(self):
        self.play_crowd()
