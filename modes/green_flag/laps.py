"""Where the ball is on a lap: from the spinner (the start/finish line), through the Grooveline
lane, and back to the spinner."""

NEW_PASS = 1                  # seconds without a spin: the next spin is the ball crossing the line
AROUND_FOR = 0.5              # seconds from the Grooveline lane before a spinner pass ends the lap


class LapTimer:
    def __init__(self):
        self.started = None               # when the ball crossed the line
        self.is_coming_around = False     # it's through the lane: the spinner ends the lap
        self.came_around_at = None
        self.is_too_soon = False          # this spinner pass came too soon after the lane
        self.last_spin = None

    def is_crossing(self, now):
        """A pass spins the spinner many times: only its first spin crosses the line. A pass under
        half a second after the Grooveline lane doesn't count for laps, spin as it may: the next
        does."""
        is_new_pass = self.last_spin is None or now - self.last_spin > NEW_PASS
        self.last_spin = now
        if is_new_pass:
            self.is_too_soon = self.since_the_lane(now) < AROUND_FOR

        return not self.is_too_soon and (self.is_coming_around or is_new_pass)

    def since_the_lane(self, now):
        return now - self.came_around_at if self.is_coming_around else AROUND_FOR

    def cross(self, now):
        """Over the line: the lap's seconds, if the ball's been around; none, at its first."""
        seconds = now - self.started if self.is_coming_around else None
        self.is_coming_around = False
        self.started = now
        return seconds

    def come_around(self, now):
        """Through the Grooveline lane: whether that's turn 2 of a lap under way."""
        if self.started is None or self.is_coming_around:
            return False

        self.is_coming_around = True
        self.came_around_at = now
        return True
