"""What every multiball shares: what lights them, what starts them, and what their jackpots sound
like. Each one is a mode of its own, built on `base.MultiballMode`.

- **The multiball target** starts Lap of Luxury or Grooveline, once its chain is full. With both
  full it's Luxury first, then Grooveline the moment it's over.
- **Any hole** starts Red Line, once the other three have been played.
- Grand Prix has its own way in: `grand_prix_locks`.
"""

from typing import Any

from vukery import Mode, on
from vukery.shows import flash

from ..green_flag.chains import empty, is_full
from .running import MULTIBALLS, is_running, multiball_running
from .shows import super_jackpot_chimes

FOR_RED_LINE = ("grooveline", "luxury", "grand_prix")


class Multiballs(Mode):
    priority = 2000
    start_on = "mode_pit_started"

    player_vars = {
        # the first three played light Red Line
        **{f"is_{name}_played": 0 for name in MULTIBALLS},
        # completed, with a super jackpot
        **{f"is_{name}_super": 0 for name in MULTIBALLS},
        # how many of each as the ball ends: for the bonus
        "multiballs_played": 0,
        "multiballs_completed": 0,
    }

    def mode_start(self, **_: Any) -> None:
        self.ball_ending = False
        self.show_ready()

    @on.event("ball_will_end")
    def ball_over(self, **_: Any) -> None:
        self.ball_ending = True
        self.player.multiballs_played = self.count("played")
        self.player.multiballs_completed = self.count("super")

    def count(self, what: str) -> int:
        return sum(self.player.get(f"is_{name}_{what}") for name in MULTIBALLS)

    # --- what's ready

    def luxury_ready(self) -> bool:     # once a game: its chain stays full, for the bonus
        return is_full(self.player, "luxury") and not self.player.is_luxury_played

    def grooveline_ready(self) -> bool:
        return is_full(self.player, "grooveline")

    def red_line_ready(self) -> bool:
        return all(self.player.get(f"is_{name}_played") for name in FOR_RED_LINE)

    @on.event("player_luxury_counter_count")
    @on.event("player_grooveline_counter_count")
    @on.event("player_is_luxury_played")
    @on.event("player_is_grooveline_played")
    @on.event("player_is_grand_prix_played")
    @on.event("mode_green_flag_started")
    @on.event("mode_green_flag_stopped")
    @on.event("multiball_started")
    @on.event("multiball_stopped")
    def show_ready(self, **_: Any) -> None:
        """The multiball lamp blinks while one is ready."""
        ready = self.luxury_ready() or self.grooveline_ready() or self.red_line_ready()
        racing = is_running(self.machine, "green_flag")

        if ready and racing and not multiball_running(self.machine):
            self.play_show(flash("l_multiball", every=1))
        else:
            self.stop_show(flash)

    # --- starting them

    @on.switch("s_target_multiball")
    def target(self) -> None:
        if not is_running(self.machine, "green_flag") or multiball_running(self.machine):
            return
        if self.luxury_ready():
            self.post("luxury_qualifier_hit")
        elif self.grooveline_ready():
            self.post("grooveline_qualifier_hit")

    @on.event("sw_tag_hole")
    def hole(self, **_: Any) -> None:
        if self.red_line_ready() and not multiball_running(self.machine):
            self.post("red_line_qualifier_hit")

    @on.event("mode_grooveline_started")
    def play_grooveline(self, **_: Any) -> None:
        empty(self.player, "grooveline")
        self.post("multiball_started")

    @on.event("mode_luxury_started")
    @on.event("mode_grand_prix_started")
    @on.event("mode_red_line_started")
    def play(self, **_: Any) -> None:
        self.post("multiball_started")

    # --- played, and what's next

    @on.event("mode_grooveline_stopped")
    def grooveline_over(self, **_: Any) -> None:
        self.over("grooveline")
        if self.luxury_ready() and self.goes_on():
            self.post("luxury_qualifier_hit")

    @on.event("mode_luxury_stopped")
    def luxury_over(self, **_: Any) -> None:
        self.over("luxury")
        if self.grooveline_ready() and self.goes_on():
            self.post("grooveline_qualifier_hit")

    @on.event("mode_grand_prix_stopped")
    def grand_prix_over(self, **_: Any) -> None:
        self.over("grand_prix")

    @on.event("mode_red_line_stopped")
    def red_line_over(self, **_: Any) -> None:
        """Back for another go at Grooveline and Grand Prix. Luxury stays played."""
        self.over("red_line")
        for name in ("grooveline", "grand_prix"):
            setattr(self.player, f"is_{name}_played", 0)
            setattr(self.player, f"is_{name}_super", 0)

    def over(self, name: str) -> None:
        setattr(self.player, f"is_{name}_played", 1)
        self.post("multiball_stopped")

    def goes_on(self) -> bool:
        """The ball's still in play: it isn't ending, and the game isn't tilted."""
        game = self.machine.game
        return not self.ball_ending and game.balls_in_play > 0 and not game.tilted

    # --- what they sound like

    @on.event("player_luxury_counter_count")
    def luxury_lit(self, change: int = 0, **_: Any) -> None:
        if change > 0 and self.luxury_ready():
            self.play_sound("luxury_multiball_ready", delay=0.5)

    @on.event("player_grooveline_counter_count")
    def grooveline_lit(self, change: int = 0, **_: Any) -> None:
        if change > 0 and self.grooveline_ready():
            self.play_sound("grooveline_multiball_ready", delay=0.5)

    @on.event("grooveline_super_jackpot")
    @on.event("luxury_super_jackpot")
    @on.event("grand_prix_super_jackpot")
    @on.event("red_line_checkered_flag")
    def super_jackpot(self, **_: Any) -> None:
        self.play_show(super_jackpot_chimes, loops=0)

    @on.event("super_jackpot_chimes_done")
    def super_jackpot_callout(self, **_: Any) -> None:
        self.play_sound(
            "super_jackpot",
            events_when_stopped=("super_jackpot_callout_stopped",),
        )
