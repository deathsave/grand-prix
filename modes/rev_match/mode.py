"""Rev Match: the backbox's match lamps are a tach. It revs to the red line twice, then settles on
the match number. Whoever's score ends in it is called out by name. The players' score displays spin
along, every digit the same."""

from vukery import Mode

from ..shared.score_displays import SCORE_DISPLAYS
from .shows import match_chimes, tach

RED_LINE = 10                 # 10, 20… 90, and 00 is the tenth
REVS = ((0.0, 1.0), (1.8, 0.7))                   # when each starts, and the seconds it climbs
SETTLES_AT = 3.0
SETTLES_FOR = 2.0
NAMES_AFTER = 1

SPINS = ((0.0, 1.8), (1.8, 1.2))                  # of the score displays: when, and for how long
UP_AND_DOWN = (*range(10), *range(8, 0, -1))


class RevMatch(Mode):
    priority = 450            # over the match itself
    start_on = ("match_has_match", "match_no_match")
    stop_on = "mode_match_stopped"
    is_game = False         # it runs as the game ends

    def cue(self, cue):         # the match's own event, in a game: no match, so no credit either
        cue.start_game()
        cue.post("match_no_match", winner_number=30, match_number0=40)

    def mode_start(self, winner_number=0, **numbers):
        self.number = winner_number
        players = range(1, self.machine.game.max_players + 1)
        theirs = {player: numbers.get(f"match_number{player - 1}") for player in players}
        self.matched = [player for player, number in theirs.items() if number == winner_number]

        self.publish(number="")
        for start, seconds in REVS:
            self.rev(start, seconds, RED_LINE)
        for start, seconds in SPINS:
            self.spin(start, seconds)
        self.settle()

    def rev(self, start, seconds, up_to):
        """Climb to a reading, with the engine and a kick from the shaker."""
        self.delay(f"rev{start}", start, self.engine)
        for reading in range(up_to + 1):
            self.read_at(start + seconds * reading / up_to, reading)

    def spin(self, start, seconds):
        for step, digit in enumerate(UP_AND_DOWN):
            at = start + seconds * step / len(UP_AND_DOWN)
            self.delay(f"spin{at}", at, lambda digit=digit: self.show_digit(digit))

    def show_digit(self, digit):
        playing = [SCORE_DISPLAYS[player.number] for player in self.machine.game.players]
        self.segment_display(playing, str(digit) * 7)

    def settle(self):
        """Climb to the match number, slowing down on the way."""
        self.delay("settling", SETTLES_AT, self.engine)
        last = self.number // 10 or RED_LINE
        for reading in range(last + 1):
            at = SETTLES_AT + SETTLES_FOR * (reading / last) ** 2
            self.read_at(at, reading)
            self.delay(f"digit{at}", at, lambda digit=reading % 10: self.show_digit(digit))
        self.delay("settled", SETTLES_AT + SETTLES_FOR, self.settled)

    def read_at(self, at, reading):
        self.delay(f"read{at}", at, lambda: self.read(reading))

    def read(self, reading):
        self.publish(reading=f"{reading * 10 % 100:02}" if reading else "none")
        self.play_show(tach(reading), key="tach")

    def engine(self):
        self.play_sound("rev")
        self.pulse("c_shaker_motor")

    def settled(self):
        self.publish(number=f"{self.number:02}")
        if not self.matched:
            # the scores again, the winner's blinking
            self.segment_display(SCORE_DISPLAYS.values(), None)
            return

        self.show_scores()
        self.play_show(match_chimes, loops=0)
        self.play_sound("you_matched")
        self.delay("names", NAMES_AFTER, self.call_names)

    def show_scores(self):
        """Each player's, blinking for whoever matched."""
        for player in self.machine.game.players:
            matched = player.number in self.matched
            display = SCORE_DISPLAYS[player.number]
            self.segment_display(display, str(player.score), is_flashing=matched)

    def call_names(self):
        for player in self.matched:
            self.play_sound(f"name{player}")
