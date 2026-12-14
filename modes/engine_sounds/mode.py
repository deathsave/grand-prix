"""The car's engine: it starts as the ball first reaches the shooter lane, idles there, and laps
the pit from the plunge until the green flag drops (the track has its own sounds), or the ball
ends."""

from typing import Any

from vukery import Mode, on

ENGINE_STARTS_FOR = 2.5       # then it idles
CROSSFADE = 0.75              # from starting up to idling


class EngineSounds(Mode):
    priority = 100
    start_on = "mode_pit_started"

    def mode_start(self, **_: Any) -> None:
        self.started = False
        self.racing = False

    def mode_stop(self, **_: Any) -> None:
        self.silence()

    @on.switch("s_shooter_lane")
    def ball_in_lane(self) -> None:
        self.stop_sound("engine_pace")
        if self.started:
            self.idle()
            return

        self.started = True
        self.play_sound("engine_start")
        self.delay("idle", ENGINE_STARTS_FOR, self.idle)

    def idle(self) -> None:
        for sound in ("engine_start", "engine_idle"):
            self.stop_sound(sound, fade_out=CROSSFADE)
        self.play_sound("engine_idle", loops=-1, fade_in=CROSSFADE)

    @on.event("shooter_lane_plunged")
    def pace(self, **_: Any) -> None:
        self.cancel_delay("idle")
        self.silence()
        if not self.racing:
            self.play_sound("engine_pace", loops=-1)

    @on.event("green_flag_dropped")
    def race(self, **_: Any) -> None:
        self.racing = True
        self.stop_sound("engine_pace")

    @on.event("mode_green_flag_stopped")
    def pit_stop(self, **_: Any) -> None:
        self.racing = False
        in_lane = self.machine.switches.is_active("s_shooter_lane")
        game = self.machine.game
        if not in_lane and game and game.balls_in_play > 0:
            self.stop_sound("engine_pace")
            self.play_sound("engine_pace", loops=-1)

    def silence(self) -> None:
        for sound in ("engine_start", "engine_idle", "engine_pace"):
            self.stop_sound(sound)
