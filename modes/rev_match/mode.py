"""Rev Match: the backbox's match lamps are a tach. It revs to the red line twice, then settles on
the match number. Whoever's score ends in it is called out by name."""

from typing import Any

from vukery import Mode

from .shows import match_chimes, tach

RED_LINE = 10                 # 10, 20… 90, and 00 is the tenth
REVS = ((0.0, 1.0), (1.8, 0.7))                   # when each starts, and the seconds it climbs
SETTLES_AT = 3.0
SETTLES_FOR = 2.0
LASTS = 8.0
NAMES_AFTER = 1


class RevMatch(Mode):
    priority = 450            # over the match itself
    start_on = ("match_has_match", "match_no_match")
    stop_on = "mode_match_stopped"
    game_mode = False         # it runs as the game ends
    stop_on_ball_end = False

    def mode_start(self, winner_number: int = 0, **numbers: Any) -> None:
        self.number = winner_number
        players = range(1, self.machine.game.max_players + 1)
        theirs = {player: numbers.get(f"match_number{player - 1}") for player in players}
        self.matched = [player for player, number in theirs.items() if number == winner_number]

        self.publish(number="")
        for start, seconds in REVS:
            self.rev(start, seconds, RED_LINE)
        self.settle()

    def rev(self, start: float, seconds: float, up_to: int) -> None:
        """Climb to a reading, with the engine and a kick from the shaker."""
        self.delay(f"rev{start}", start, self.engine)
        for reading in range(up_to + 1):
            self.read_at(start + seconds * reading / up_to, reading)

    def settle(self) -> None:
        """Climb to the match number, slowing down on the way."""
        self.delay("settling", SETTLES_AT, self.engine)
        last = self.number // 10 or RED_LINE
        for reading in range(last + 1):
            self.read_at(SETTLES_AT + SETTLES_FOR * (reading / last) ** 2, reading)
        self.delay("settled", SETTLES_AT + SETTLES_FOR, self.settled)

    def read_at(self, at: float, reading: int) -> None:
        self.delay(f"read{at}", at, lambda: self.read(reading))

    def read(self, reading: int) -> None:
        self.publish(reading=f"{reading * 10 % 100:02}" if reading else "none")
        self.play_show(tach(reading), key="tach")

    def engine(self) -> None:
        self.play_sound("rev")
        self.machine.coils["c_shaker_motor"].pulse()

    def settled(self) -> None:
        self.publish(number=f"{self.number:02}")
        if not self.matched:
            return

        self.play_show(match_chimes, loops=0)
        self.play_sound("you_matched")
        self.delay("names", NAMES_AFTER, self.call_names)

    def call_names(self) -> None:
        for player in self.matched:
            self.play_sound(f"name{player}")
