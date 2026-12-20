"""The score displays between games: 1986, 15, 50 and 1337 turn up one at a time, then the four high
scores, with the Grand Champion's blinking."""

from vukery import Mode

from ..shared.score_displays import SCORE_DISPLAYS

MESSAGES = {                  # seconds in: the display, and what it says
    1.2: (1, "1986"),
    4.0: (2, "15"),
    6.6: (3, "50"),
    9.2: (4, "1337"),
}
BLANK_AT = 11.2
HIGH_SCORES_AT = 11.8


class AttractDisplays(Mode):
    priority = 100
    start_on = "mode_attract_started"
    stop_on = "mode_attract_will_stop"
    is_game = False         # it runs between games

    def mode_start(self):
        for at, (number, text) in MESSAGES.items():
            self.delay(f"message{number}", at, lambda n=number, t=text: self.say(n, t))
        self.delay("blank", BLANK_AT, lambda: self.segment_display(SCORE_DISPLAYS.values(), None))
        self.delay("high scores", HIGH_SCORES_AT, self.show_high_scores)

    def say(self, number, text, is_flashing=False):
        self.segment_display(SCORE_DISPLAYS[number], text, is_flashing=is_flashing)

    def show_high_scores(self):
        entries = self.machine.modes["high_score"].entries("score")
        for number, entry in enumerate(entries, start=1):
            self.say(number, str(entry.value), is_flashing=number == 1)
