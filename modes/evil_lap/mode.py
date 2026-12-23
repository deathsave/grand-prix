"""Pure Evil's lap: each ball, a lap picked at random, up to lap 10 times the ball (or 10 laps on,
once past that). Pure Evil shows up as the car completes it (`pure_evil`), once a ball, and not in
Red Line, which has a mood of its own: then it's the next lap after.
"""

from vukery import Mode, on

WITHIN = 10                   # laps
NOT_AGAIN = 999999            # Pure Evil has been, this ball


class EvilLap(Mode):
    priority = 100            # with the pit
    start_on = "mode_pit_started"

    player_vars = {"evil_number": 0}     # the lap Pure Evil shows up on, this ball

    def mode_start(self):
        first = max(self.player.lap_count, 1)
        last = max(first + WITHIN, self.player.ball * WITHIN)
        self.player.evil_number = self.machine.random.randint(first, last)

    @on.event("lap_complete")
    def evil_lap(self):
        if self.is_running("red_line"):      # it has a mood of its own
            return
        if self.player.lap_count >= self.player.evil_number:
            self.player.evil_number = NOT_AGAIN
            self.post("pure_evil_enters")
