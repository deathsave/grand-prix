"""Red Line: the wizard mode, once Grooveline, Luxury and Grand Prix have all been played. Three
balls, and a minute of ball save.

- **Rev it up:** every switch lights one more of the backbox's ten Rev Match lights, the tach. It
  loses one every ten seconds.
- **At the red line** (all ten) the tach stays full, for as long as it takes to shift. Until then
  everything else scores like the pit.
- **Shift** in the Backfire Hole: a jackpot worth more in each gear. Then it's the next gear.
- **Fifth gear:** the Grooveline lane, the Pot Hole and the Oil Slick are the checkered flag. Then
  it's first gear again.

There's no music: an engine, breathing, a heartbeat (in the shaker too) and the crowd. The breathing
gets a little louder with every switch that gets the driver closer to a shift, and settles down
after it. Green Flag keeps its sounds to itself while this runs.
"""

from typing import Any

from vukery import Award, Multiball, Score, on
from vukery.shows import flash

from ..multiballs.base import MultiballMode
from ..pit.theme import RED
from .scenes import red_line, red_line_jackpot, red_line_super_jackpot

JACKPOT = 250000              # x the gear
CHECKERED_FLAG = 2000000
TOP_GEAR = 5
DRAINS_EVERY = 10

TACH = [f"l_backbox_match{number}0" for number in range(1, 10)] + ["l_backbox_match00"]
GEARS = ["l_signal1", "l_signal2", "l_signal3", "l_signal4"]        # 2nd to 5th
SHIFT = "s_hole_backfire"
SHIFT_LIGHT = "l_backfire"
FINAL_RUN = {
    "s_grooveline": "l_grooveline01",
    "s_hole_grand": "l_grand1",
    "s_hole_prix": "l_prix4",
}
KEY = "red_line"

# The heartbeat's loop: six beats, each a lub and then a lighter dub
BEAT_EVERY = 1.4286
FIRST_LUB = 0.5714
DUB_AFTER = 0.22
LUB_MS = 60
DUB_MS = 35

BREATHING = 0.65              # how loud it is in a new gear
LOUDER_BY = 0.02              # with each step closer to the next one

PIT_SCORE = 10
SWITCHES = (
    "sw_tag_pops",
    "s_grooveline",
    "s_hole_prix",
    "s_hole_grand",
    "s_spinner",
    "s_target_save",
    "s_target_bonus",
    "s_swerve1",
    "s_swerve2",
    "s_slingshot1",
    "s_slingshot2",
    "s_inlane1",
    "s_inlane2",
    "s_outlane1",
    "s_outlane2",
    "s_target_multiball",
    "s_disqualifier",
)


def at_the_red_line(points: int) -> Score:
    """Only this many points at the red line. Below it, whatever the race pays."""
    return Score(
        lambda mode: points if mode.at_red_line else 0,
        block=lambda mode: mode.at_red_line,
    )


class RedLine(MultiballMode):
    priority = 4000
    start_on = ("red_line_qualifier_hit", "debug_red_line")
    stop_on = "multiball_red_line_ended"
    scenes = (red_line, red_line_jackpot, red_line_super_jackpot)
    color = RED
    flash_every = 0.1

    player_vars = {"shift_count": 0}              # this game, for the Shift Champ
    multiball = Multiball(ball_count=3, shoot_again=60)

    scoring = {
        **dict.fromkeys(SWITCHES, at_the_red_line(PIT_SCORE)),
        "lap_complete": at_the_red_line(0),
        "red_line_shift": Award(shift_count=1),
    }

    def mode_start(self, **_: Any) -> None:
        self.gear = 1
        self.tach = 0
        self.at_red_line = False
        self.run: set[str] = set()                     # the final run's shots made
        self.blinking: set[str] = set()

        super().mode_start()
        self.publish(shift="")
        self.steps = 0                                 # since the last shift
        self.play_sound("red_line_breathing", loops=-1, volume=BREATHING)
        for sound in ("red_line_heartbeat", "red_line_at_the_track"):
            self.play_sound(sound, loops=-1)

        self.started_at = self.machine.clock.now()
        self.next_beat(0)
        self.delay("drain", DRAINS_EVERY, self.drain)
        self.update_lights()

    def mode_stop(self, **_: Any) -> None:
        super().mode_stop()
        for light in [*TACH, *GEARS, SHIFT_LIGHT, *FINAL_RUN.values()]:
            self.machine.lights[light].remove(KEY)

    # after the scoring: what a switch pays is what was lit when it was hit
    @on.switch("race_switches", priority=-1)
    def hit(self, switch: str) -> None:
        if self.gear == TOP_GEAR:
            self.final_run(switch)
        elif self.at_red_line and switch == SHIFT:
            self.shift()
        elif self.at_red_line:
            self.play_sound("bell")
            self.post("red_line_bell")
        else:
            self.rev()
        self.update_lights()

    # --- the tach

    def rev(self) -> None:
        self.tach += 1
        self.breathe(self.steps + 1)
        self.play_sound("rev")
        self.post("red_line_rev", tach=self.tach)
        if self.tach < len(TACH):
            return

        self.at_red_line = True
        self.publish(shift="SHIFT!")
        self.play_sound("red_line_drums", loops=-1)
        self.post("red_line_redline", gear=self.gear)

    def drain(self) -> None:
        if self.tach and not self.at_red_line and self.gear < TOP_GEAR:
            self.tach -= 1
            self.update_lights()
        self.delay("drain", DRAINS_EVERY, self.drain)

    # --- the gears

    def shift(self) -> None:
        self.at_red_line = False
        self.publish(shift="")
        self.stop_sound("red_line_drums")

        value = JACKPOT * self.gear
        self.score(value * self.player.multiplier, "red_line_shift")
        self.post("red_line_shift", gear=self.gear, value=value)
        for sound in ("max_rev_end", "backfire", "jackpot"):
            self.play_sound(sound)
        self.show_jackpot()

        self.gear += 1
        self.tach = 0
        self.breathe(0)
        if self.gear == TOP_GEAR:
            self.run = set()
            self.post("red_line_final_run")

    def final_run(self, switch: str) -> None:
        self.play_sound("rev")
        self.post("red_line_rev", tach=len(TACH))
        if switch in FINAL_RUN and switch not in self.run:
            self.run.add(switch)
            self.breathe(self.steps + 1)
        if len(self.run) == len(FINAL_RUN):
            self.checkered_flag()

    def checkered_flag(self) -> None:
        self.score(CHECKERED_FLAG, "red_line_checkered_flag")
        self.player.is_red_line_super = 1
        self.post("red_line_checkered_flag")           # the multiplier steps up
        self.show_super_jackpot()

        self.gear = 1
        self.tach = 0
        self.run = set()
        self.breathe(0)

    # --- the breathing

    def breathe(self, steps: int) -> None:
        """As loud as it is this many steps after a shift. The tach losing one doesn't calm it."""
        self.steps = steps
        volume = min(BREATHING + LOUDER_BY * steps, 1.0)
        self.set_sound_volume("red_line_breathing", volume)

    # --- the heartbeat, in the shaker

    def next_beat(self, beat: int) -> None:
        """Timed from the start, so it stays with the sound."""
        lub_at = self.started_at + FIRST_LUB + beat * BEAT_EVERY
        wait = lub_at - self.machine.clock.now()
        self.delay("lub", wait, lambda: self.lub(beat))

    def lub(self, beat: int) -> None:
        self.machine.coils["c_shaker_motor"].pulse(LUB_MS)
        self.delay("dub", DUB_AFTER, self.dub)
        self.next_beat(beat + 1)

    def dub(self) -> None:
        self.machine.coils["c_shaker_motor"].pulse(DUB_MS)

    # --- the lights

    def update_lights(self) -> None:
        final = self.gear == TOP_GEAR
        revs = len(TACH) if final else self.tach
        for number, light in enumerate(TACH):
            self.light(light, on=number < revs, blinking=self.at_red_line)
        for number, light in enumerate(GEARS):
            self.light(light, on=number < self.gear - 1)

        self.light(SHIFT_LIGHT, on=False, blinking=self.at_red_line)
        for switch, light in FINAL_RUN.items():
            made = switch in self.run
            self.light(light, on=final and made, blinking=final and not made)

    def light(self, name: str, on: bool, blinking: bool = False) -> None:
        lamp = self.machine.lights[name]
        if blinking:
            if name in self.blinking:
                return                                 # in step, not from the start again
            self.blinking.add(name)
            self.play_show(flash(name, every=0.17), key=name, priority=11)
            return

        if name in self.blinking:
            self.blinking.discard(name)
            self.stop_show(name)
        if on:
            lamp.on(priority=self.priority + 10, key=KEY)
        else:
            lamp.off(priority=self.priority + 10, key=KEY)
