"""The score displays between games, in time with Death Save's animation and the music: 1986, 15,
50 and 1337 turn up one at a time, and as the drums come in, the four high scores, with the Grand
Champion's blinking. Once a game's been played, its scores come first, for 20 seconds, then the
high scores and its scores take turns, 10 seconds each."""

from vukery import Mode

from ..shared.score_displays import SCORE_DISPLAYS

MESSAGES = {                  # seconds in: the display, and what it says
    1.2: (1, "1986"),
    4.0: (2, "15"),
    6.6: (3, "50"),
    9.2: (4, "1337"),
}
BLANK_AT = 11.2
SCORES_AT = 11.8              # the drums
LAST_GAME_FOR = 20
TURNS_EVERY = 10


class AttractDisplays(Mode):
    priority = 100
    start_on = ("mode_attract_started", "mode_final_scores_started")      # with `tips`
    stop_on = ("game_start", "service_mode_entered")
    is_game = False         # it runs between games

    def __init__(self, machine):
        super().__init__(machine)
        self.last_game = []         # its scores, once one's been played since the machine started

    def mode_start(self):
        if self.is_running("final_scores"):     # a game's just ended
            self.last_game = self.final_scores()
        self.blank()

        for at, (number, text) in MESSAGES.items():
            self.delay(f"message{number}", at, lambda n=number, t=text: self.say(n, t))
        self.delay("blank", BLANK_AT, self.blank)
        self.delay("scores", SCORES_AT, self.show_scores)

    def final_scores(self):
        variables = self.machine.variables
        scores = (variables.get(f"player{number}_score") for number in SCORE_DISPLAYS)
        return [score for score in scores if score is not None]

    def say(self, number, text, is_flashing=False):
        self.segment_display(SCORE_DISPLAYS[number], text, is_flashing=is_flashing)

    def blank(self):
        self.segment_display(SCORE_DISPLAYS.values(), "")

    def show_scores(self):
        """The high scores, or the last game's first, then each in turn."""
        if not self.last_game:
            self.show_high_scores()
            return

        self.is_last_game_up = True
        self.show_last_game()
        self.delay("turns", LAST_GAME_FOR, self.start_turns)

    def start_turns(self):
        self.take_turns()
        self.every("turns", TURNS_EVERY, self.take_turns)

    def take_turns(self):
        self.is_last_game_up = not self.is_last_game_up
        if self.is_last_game_up:
            self.show_last_game()
        else:
            self.show_high_scores()

    def show_last_game(self):
        self.blank()
        for number, score in enumerate(self.last_game, start=1):
            self.say(number, str(score))

    def show_high_scores(self):
        self.blank()
        entries = self.machine.modes["high_score"].entries("score")
        for number, entry in enumerate(entries, start=1):
            self.say(number, str(entry.value), is_flashing=number == 1)
