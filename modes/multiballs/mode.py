"""What every multiball shares: what lights them, what starts them, and what their jackpots sound
like. Each one is a mode of its own, built on `MultiballMode` (`shared/multiballs.py`).

- **The multiball target** starts Lap of Luxury or Grooveline, once its chain is full. With both
  full it's Luxury first, then Grooveline the moment it's over.
- **Any hole** starts Red Line, once the other three have been played.
- Grand Prix has its own way in: `grand_prix_locks`.
"""

from vukery import Mode, on
from vukery.shows import flash

from ..shared.chains import empty, is_full
from .shows import super_jackpot_chimes

FOR_RED_LINE = ("grooveline", "luxury", "grand_prix")
MULTIBALLS = (*FOR_RED_LINE, "red_line")       # each is kept track of for the bonus


class Multiballs(Mode):   # smells fine: picking which multiball goes is its job
    priority = 2000
    start_on = "mode_pit_started"

    player_vars = {
        # the first three played light Red Line
        **{f"is_{name}_played": 0 for name in MULTIBALLS},
        # completed, with a super jackpot
        **{f"is_{name}_super": 0 for name in MULTIBALLS},
        # this ball's, for the bonus: only its laps count the whole game
        "multiballs_played": 0,
        "multiballs_completed": 0,       # with a super jackpot
        "luxury_lit": 0,                 # Luxury inserts
    }

    def mode_start(self):
        self.ball_ending = False
        self.player.multiballs_played = 0
        self.player.multiballs_completed = 0
        self.player.luxury_lit = 0
        self.show_ready()

    @on.event("ball_will_end")
    def ball_over(self):
        self.ball_ending = True

    # --- this ball's, for the bonus

    @on.event(*(f"mode_{name}_started" for name in MULTIBALLS))
    def played(self):
        self.player.multiballs_played += 1

    @on.event(*(f"player_is_{name}_super" for name in MULTIBALLS))
    def completed(self, change=0):
        if change > 0:
            self.player.multiballs_completed += 1

    @on.event("player_luxury_chain")
    def luxury_counted(self, change=0):
        if change > 0:
            self.player.luxury_lit += change

    # --- what's ready

    def luxury_ready(self):     # once a game: its chain stays full, for the bonus
        return is_full(self.player, "luxury") and not self.player.is_luxury_played

    def grooveline_ready(self):
        return is_full(self.player, "grooveline")

    def red_line_ready(self):
        return all(self.player.get(f"is_{name}_played") for name in FOR_RED_LINE)

    @on.event(
        "player_luxury_chain",
        "player_grooveline_chain",
        "player_is_luxury_played",
        "player_is_grooveline_played",
        "player_is_grand_prix_played",
        "mode_green_flag_started",
        "mode_green_flag_stopped",
        "multiball_started",
        "multiball_stopped",
    )
    def show_ready(self):
        """The multiball lamp blinks while one is ready."""
        ready = self.luxury_ready() or self.grooveline_ready() or self.red_line_ready()
        racing = self.is_running("green_flag")

        if ready and racing and not self.is_running("multiball"):
            self.play_show(flash("l_multiball", every=1))
        else:
            self.stop_show(flash)

    # --- starting them

    @on.switch("s_target_multiball")
    def target(self):
        if not self.is_running("green_flag") or self.is_running("multiball"):
            return
        if self.luxury_ready():
            self.post("luxury_qualifier_hit")
        elif self.grooveline_ready():
            self.post("grooveline_qualifier_hit")

    @on.event("sw_tag_hole")
    def hole(self):
        if self.red_line_ready() and not self.is_running("multiball"):
            self.post("red_line_qualifier_hit")

    @on.event("mode_grooveline_started")
    def play_grooveline(self):
        empty(self.player, "grooveline")
        self.post("multiball_started")

    @on.event("mode_luxury_started", "mode_grand_prix_started", "mode_red_line_started")
    def play(self):
        self.post("multiball_started")

    # --- played, and what's next

    @on.event("mode_grooveline_stopped")
    def grooveline_over(self):
        self.over("grooveline")
        if self.luxury_ready() and self.goes_on():
            self.post("luxury_qualifier_hit")

    @on.event("mode_luxury_stopped")
    def luxury_over(self):
        self.over("luxury")
        if self.grooveline_ready() and self.goes_on():
            self.post("grooveline_qualifier_hit")

    @on.event("mode_grand_prix_stopped")
    def grand_prix_over(self):
        self.over("grand_prix")

    @on.event("mode_red_line_stopped")
    def red_line_over(self):
        """Back for another go at Grooveline and Grand Prix. Luxury stays played."""
        self.over("red_line")
        for name in ("grooveline", "grand_prix"):
            setattr(self.player, f"is_{name}_played", 0)
            setattr(self.player, f"is_{name}_super", 0)

    def over(self, name):
        setattr(self.player, f"is_{name}_played", 1)
        self.post("multiball_stopped")

    def goes_on(self):
        """The ball's still in play: it isn't ending, and the game isn't tilted."""
        game = self.machine.game
        return not self.ball_ending and game.balls_in_play > 0 and not game.is_tilted

    # --- what they sound like

    @on.event("player_luxury_chain")
    def luxury_lit(self, change=0):
        if change > 0 and self.luxury_ready():
            self.play_sound("luxury_multiball_ready", delay=0.5)

    @on.event("player_grooveline_chain")
    def grooveline_lit(self, change=0):
        if change > 0 and self.grooveline_ready():
            self.play_sound("grooveline_multiball_ready", delay=0.5)

    @on.event(
        "grooveline_super_jackpot",
        "luxury_super_jackpot",
        "grand_prix_super_jackpot",
        "red_line_checkered_flag",
    )
    def super_jackpot(self):
        self.play_show(super_jackpot_chimes, loops=0)

    @on.event("super_jackpot_chimes_done")
    def super_jackpot_callout(self):
        self.play_sound(
            "super_jackpot",
            events_when_stopped=("super_jackpot_callout_stopped",),
        )
