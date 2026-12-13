"""The inserts that show how the player's doing: the chains, the multiplier, the multiballs played,
the outlane save and the ball save. The pit's own inserts are the pit's."""

from typing import Any

from vukery import Mode, on

from ..green_flag.chains import count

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
KEY = "progress"


class ProgressLights(Mode):
    priority = 100
    start_on = "mode_pit_started"

    def mode_start(self, **_: Any) -> None:
        self.lit: set[str] = set()
        self.update()

    def mode_stop(self, **_: Any) -> None:
        for light in self.lit:
            self.machine.lights[light].remove(KEY)

    @on.event("player_multiplier")
    @on.event("player_grooveline_counter_count")
    @on.event("player_luxury_counter_count")
    @on.event("player_grand_counter_count")
    @on.event("player_prix_counter_count")
    @on.event("player_awareness_counter_count")
    @on.event("player_is_grooveline_played")
    @on.event("player_is_luxury_played")
    @on.event("player_is_grand_prix_played")
    @on.event("player_is_red_line_played")
    @on.event("player_is_outlane_save_lit")
    def update(self, **_: Any) -> None:
        on = self.lights_on()
        for light in on - self.lit:
            self.machine.lights[light].on(priority=self.priority, key=KEY)
        for light in self.lit - on:
            self.machine.lights[light].remove(KEY)
        self.lit = on

    def lights_on(self) -> set[str]:
        lights = {MULTIPLIERS[self.player.multiplier]}
        lights |= {light for variable, light in ONE_EACH.items() if self.player.get(variable) == 1}
        for chain, group in CHAINS.items():
            lights |= set(self.names(group)[:count(self.player, chain)])

        # PRIX lights up letter by letter, then awareness puts them out again
        prix = self.names(PRIX)[:count(self.player, "prix")]
        return lights | set(prix[count(self.player, "awareness"):])

    def names(self, group: str) -> list[str]:
        return [light.name for light in self.machine.light_groups[group]]

    # --- shoot again, while the ball start's save is on

    @on.event("ball_save_ball_start_timer_start")
    def save_on(self, **_: Any) -> None:
        self.flash_shoot_again(4)

    @on.event("ball_save_ball_start_hurry_up")
    def save_ending(self, **_: Any) -> None:
        self.flash_shoot_again(8)

    @on.event("ball_save_ball_start_grace_period")
    @on.event("ball_save_ball_start_disabled")
    def save_off(self, **_: Any) -> None:
        self.stop_show("shoot_again")

    def flash_shoot_again(self, speed: float) -> None:
        self.play_show(
            "flash",
            key="shoot_again",
            speed=speed,
            show_tokens={"lights": "tag_shoot_again"},
        )
