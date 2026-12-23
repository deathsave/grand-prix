"""The loop gate: open for the plunge, and for a lap under green, so the ball goes all the way
round. Then shut.

MPF's `loop_gate` diverter, as a mode.
"""

from vukery import Mode, on

OPEN_FOR = 5                  # long enough for a soft plunge to get there
COOL_DOWN = 1                 # shut this long before it opens again


class LoopGate(Mode):
    priority = 100
    start_on = "mode_pit_started"

    def mode_start(self):
        self.is_open = False
        self.shut_at = None
        self.has_hit_something = False        # since the plunge

    def mode_stop(self):
        self.shut()

    @on.event("ball_plunged")
    def plunged(self):
        if not self.has_hit_something:        # only for the ball's first plunge
            self.open()

    @on.switch("s_spinner", priority=-1)           # after the pit's shut, below
    def lap_started(self):
        if self.is_running("green_flag"):
            self.open()

    def open(self):
        now = self.machine.now()
        if self.shut_at is not None and now - self.shut_at < COOL_DOWN:
            return
        self.is_open = True
        self.machine.coils["c_loop_gate"].enable()
        self.delay("shut", OPEN_FOR, self.shut)

    @on.event("sw_playfield_active")               # the plunge went somewhere else
    def hit_something(self):
        self.has_hit_something = True
        if not self.is_running("green_flag"):
            self.shut()

    @on.switch("s_grooveline")                     # the ball is through it
    @on.event(
        "mode_green_flag_stopped",
        "ball_rolled_back",   # it came back: the next plunge opens it again
    )
    def shut(self):
        if not self.is_open:
            return
        self.is_open = False
        self.shut_at = self.machine.now()
        self.cancel_delay("shut")
        self.machine.coils["c_loop_gate"].disable()
