"""The inserts that show how the player's doing: the chains, the multiplier, the multiballs played,
the outlane save and the ball save. The pit's own inserts are the pit's.

The Luxury inserts build all game, but the bonus counts out only the ball's: so a spinner hit runs
up the ones lit, from the first, to show how far the game's Luxury has got."""

from vukery import Mode, on
from vukery.shows import flash

from ..shared.chains import count
from .shows import luxury_sweep, sweep_seconds

CHAINS = {
    "grooveline": "grooveline_chain",
    "luxury": "luxury_chain",
    "grand": "grand_letters",
}
PRIX = "tag_lights_prix"
MULTIPLIERS = {1: "l_multiplier1", 2: "l_multiplier2", 5: "l_multiplier3"}
ONE_EACH = {                  # a player variable, and the light that's on while it's 1
    "is_grooveline_played": "l_signal1",
    "is_luxury_played": "l_signal2",
    "is_grand_prix_played": "l_signal3",
    "is_red_line_played": "l_signal4",
    "is_outlane_save_lit": "l_outlane_bottom1",
}


class ProgressLights(Mode):
    priority = 100
    start_on = "mode_pit_started"

    def mode_start(self):
        self.lit = set()
        self.swept_until = 0.0            # once a shot: the spinner spins on
        self.update()

    @on.event(
        "player_multiplier",
        "player_grooveline_chain",
        "player_luxury_chain",
        "player_grand_chain",
        "player_prix_chain",
        "player_awareness_chain",
        "player_is_grooveline_played",
        "player_is_luxury_played",
        "player_is_grand_prix_played",
        "player_is_red_line_played",
        "player_is_outlane_save_lit",
    )
    def update(self):
        on = self.lights_on()
        self.light(on - self.lit)
        self.light(self.lit - on, None)
        self.lit = on

    def lights_on(self):
        lights = {MULTIPLIERS[self.player.multiplier]}
        lights |= {light for variable, light in ONE_EACH.items() if self.player.get(variable) == 1}
        for chain, group in CHAINS.items():
            lights |= set(self.names(group)[:count(self.player, chain)])

        # PRIX lights up letter by letter, then awareness puts them out again
        prix = self.names(PRIX)[:count(self.player, "prix")]
        return lights | set(prix[count(self.player, "awareness"):])

    # --- how far Luxury has got, on a spinner hit

    @on.switch("s_spinner")
    def spun(self):
        lit = self.names("luxury_chain")[:count(self.player, "luxury")]
        if not lit or self.is_running("luxury") or self.machine.now() < self.swept_until:
            return

        self.swept_until = self.machine.now() + sweep_seconds(len(lit))
        self.play_show(luxury_sweep(lit), loops=0, priority=1)       # over the steady ones

    def names(self, group):
        return [light.name for light in self.machine.light_groups[group]]

    # --- shoot again, while the ball start's save is on

    @on.event("ball_save_ball_start_timer_start")
    def save_on(self):
        self.flash_shoot_again(0.25)

    @on.event("ball_save_ball_start_hurry_up")
    def save_ending(self):
        self.flash_shoot_again(0.125)

    @on.event("ball_save_ball_start_grace_period", "ball_save_ball_start_disabled")
    def save_off(self):
        self.stop_show(flash)

    def flash_shoot_again(self, every):
        self.play_show(flash("tag_shoot_again", every=every))
