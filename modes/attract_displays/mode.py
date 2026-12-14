"""The score displays between games: 1986, 15, 50 and 1337 turn up one at a time, then the four high
scores, with the Grand Champion's blinking."""

from typing import Any

from vukery import Mode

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
    game_mode = False         # it runs between games
    stop_on_ball_end = False

    def mode_start(self, **_: Any) -> None:
        self.displays = self.machine.modes["score_displays"]
        for at, (number, text) in MESSAGES.items():
            self.delay(f"message{number}", at, lambda n=number, t=text: self.say(n, t))
        self.delay("blank", BLANK_AT, lambda: self.displays.remove("attract"))
        self.delay("high scores", HIGH_SCORES_AT, self.show_high_scores)

    def mode_stop(self, **_: Any) -> None:
        self.displays.remove("attract")

    def say(self, number: int, text: str, blinking: bool = False) -> None:
        self.displays.show("attract", text, on=[number], blinking=blinking)

    def show_high_scores(self) -> None:
        scores = self.machine.modes["high_score"].tables["score"]
        for number, (_, score) in enumerate(scores, start=1):
            self.say(number, str(score), blinking=number == 1)
