"""The team radio: who's up, the hiss from the plunge to the end of the ball, and a word as a ball
is saved or a bad one ends. It runs all the time, so it can talk between balls."""

from typing import Any

from vukery import Mode, on

from .shows import player_chimes

CHIMES_FIRST = 1              # after the chimes of a player joining
HISS_AFTER = 1.5              # once the channel's opening noise is over


class RaceRadio(Mode):
    priority = 50
    start_on = "reset_complete"
    game_mode = False         # runs outside games too
    stop_on_ball_end = False

    @on.event("player_will_add")
    def chime(self, **_: Any) -> None:
        self.play_show(player_chimes, loops=0)

    @on.event("ball_starting")
    def call_driver(self, **_: Any) -> None:
        self.delay("call", CHIMES_FIRST, self.call)

    def call(self) -> None:
        """One sentence: the driver's name, then why. The voice track plays them in turn."""
        self.play_sound(f"name{self.player.number}")
        self.play_sound("player_up")

    @on.event("shooter_lane_plunged")
    def open_channel(self, **_: Any) -> None:
        self.play_sound("comm_noise_on")
        self.delay("hiss", HISS_AFTER, self.hiss)

    def hiss(self) -> None:
        self.play_sound("comm_noise_loop", loops=-1)

    @on.event("ball_ending")
    def close_channel(self, **_: Any) -> None:
        self.cancel_delay("hiss")                  # a ball can end before it starts
        self.stop_sound("comm_noise_loop")
        self.play_sound("comm_noise_off", delay=1.5)

        no_laps = self.player.get("lap_count", 0) == 0
        no_luxury = self.player.get("luxury_counter_count", 0) == 0
        if no_laps and no_luxury:
            self.play_sound("quote", volume=0.9)

    @on.event("ball_save_ball_start_saving_ball")
    @on.event("ball_save_safety_car_saving_ball")
    @on.event("multiball_grooveline_shoot_again")
    @on.event("multiball_luxury_shoot_again")
    @on.event("multiball_grand_prix_shoot_again")
    @on.event("multiball_red_line_shoot_again")
    def ball_saved(self, **_: Any) -> None:
        self.play_sound("ball_saves", max_queue_time=1)
