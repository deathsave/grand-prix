"""A player that never gets tired: it plays at random, with three balls that are really somewhere.

A ball is in the trough, in the shooter lane, in a hole, or loose on the playfield, and only a loose
one can hit a switch, fall into a hole or drain. So whatever the modes stack up to, the game has to
keep track of the same three balls the robot does.
"""

import random

BALLS = 3
TROUGH = ("s_trough1", "s_trough2", "s_trough3")
LANE = "s_shooter_lane"
HOLES = {
    "s_hole_grand": "bd_hole_grand",
    "s_hole_prix": "bd_hole_prix",
    "s_hole_backfire": "bd_hole_backfire",
}
SHOTS = (
    "s_spinner",
    "s_grooveline",
    "s_target_save",
    "s_target_bonus",
    "s_target_multiball",
    "s_pit_fuel",
    "s_pit_lube",
    "s_pit_tires",
    "s_swerve1",
    "s_swerve2",
    "s_pop1",
    "s_pop2",
    "s_slingshot1",
    "s_inlane2",
)
MOVING = 0.5                  # a ball leaving a device has got where it's going


class Robot:
    def __init__(self, game, seed, drains=0.04, falls=0.2):
        self.game = game
        self.dice = random.Random(seed)
        self.drains, self.falls = drains, falls     # how likely, each move
        self.idle = 0.0                             # seconds a ball's been due, with none to play
        self.log = []

    def has_ball(self, switch):
        return self.game.machine.switches[switch].state == 1

    @property
    def loose(self):
        """Balls on the playfield, by where the others are."""
        return BALLS - sum(self.has_ball(switch) for switch in (*TROUGH, LANE, *HOLES))

    def play(self, moves):
        for _ in range(moves):
            if self.game.machine.game is None:
                return
            self.move()

    def move(self):
        seconds = self.dice.uniform(MOVING, 2.5)
        self.game.advance(seconds)

        if self.has_ball(LANE) and self.game.machine.ball_devices["bd_shooter_lane"].counted:
            self.game.switch(LANE, state="inactive")
            self.note("plunge")
        elif self.loose > 0:
            self.idle = 0
            self.hit_something()
        elif self.game.machine.game and self.game.machine.game.balls_in_play:
            self.idle += seconds
        else:
            self.idle = 0                           # the bonus, or the end of the game

    def hit_something(self):
        roll = self.dice.random()
        empty = [hole for hole in HOLES if not self.has_ball(hole)]

        if roll < self.drains:
            self.drain()
        elif roll < self.drains + self.falls and empty:
            hole = self.dice.choice(empty)
            self.game.switch(hole, state="active")
            self.note(hole)
        else:
            self.game.switch(self.dice.choice(SHOTS))

    def drain(self):
        if self.dice.random() < 0.3:
            self.game.switch("s_outlane2")
            self.note("outlane")
            self.game.advance(1)
        trough = next(switch for switch in TROUGH if not self.has_ball(switch))
        self.game.switch(trough, state="active")
        self.note("drain")

    def note(self, what):
        game = self.game.machine.game
        self.log.append((round(self.game.clock.now(), 1), what, game and game.balls_in_play))
