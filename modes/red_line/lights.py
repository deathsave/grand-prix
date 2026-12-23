"""Red Line's lights: the tach (the backbox's Rev Match lights), the gears (the signal lights), the
shift light at the red line, and in fifth gear the checkered flag's shots, blinking until made.
"""

from vukery.shows import flash

TACH = [f"l_backbox_match{number}0" for number in range(1, 10)] + ["l_backbox_match00"]
GEARS = ["l_signal1", "l_signal2", "l_signal3", "l_signal4"]        # 2nd to 5th
SHIFT_LIGHT = "l_backfire"
BLINK_EVERY = 0.17


class Dashboard:
    """What Red Line lights, for the mode it's in."""

    def __init__(self, mode):
        self.mode = mode
        self.blinking = set()

    def show(self, revs, gear, is_at_red_line):
        for number, light in enumerate(TACH):
            self.show_light(light, on=number < revs, blinking=is_at_red_line)
        for number, light in enumerate(GEARS):
            self.show_light(light, on=number < gear - 1)
        self.show_light(SHIFT_LIGHT, on=False, blinking=is_at_red_line)

    def show_run(self, shots, made, is_final):
        """The final run's shots (switch: light): blinking in fifth gear until made, then lit."""
        for switch, light in shots.items():
            is_made = switch in made
            self.show_light(light, on=is_final and is_made, blinking=is_final and not is_made)

    def show_light(self, name, on, blinking=False):
        if blinking:
            if name in self.blinking:
                return                                 # in step, not from the start again
            self.blinking.add(name)
            self.mode.play_show(flash(name, every=BLINK_EVERY), key=name, priority=11)
            return

        if name in self.blinking:
            self.blinking.discard(name)
            self.mode.stop_show(name)
        self.mode.light(name, "on" if on else "off", priority=10)
