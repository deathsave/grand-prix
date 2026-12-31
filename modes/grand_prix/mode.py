"""Grand Prix Multiball: three balls. Get them back into the three holes that started the race.

- Each hole keeps its ball, and its area stays lit. Every ball held starts a 30 second hurry-up for
  another. If it runs out, the last ball held is kicked back out.
- The first and the second ball held are jackpots, once each. All three held is the super jackpot
  instead: the holes let go, and it starts over.
- A drain empties the holes. So does holding every ball that's left: one is always in play.
- Every lap is a leader bonus, worth more each time.
"""

from vukery import BallHold, Multiball, Music, on

from ..shared.chains import FULL, empty
from ..shared.multiballs import OVER, GrandPrixMultiball
from ..shared.theme import PINK
from .scenes import (
    ARRIVES_WITH,
    grand_prix,
    grand_prix_jackpot,
    grand_prix_super_jackpot,
    leader_bonus,
)
from .shows import grand_chase, prix_chase, swerves

JACKPOT = 100000
SUPER_JACKPOT = 500000
LEADER_BONUS = 20000          # more each lap…
LEADER_BONUS_MOST = 100000    # …up to this

HURRY_UP = 30
CUE_HOLDS_FOR = 5             # seconds for a hole to take the ball, in its cue
BONUS_SCENE_FOR = 2

AREAS = {                     # a hole, and the lights that stay on while it holds a ball
    "bd_hole_grand": [f"l_grand{number}" for number in range(1, 6)],
    "bd_hole_prix": [f"l_prix{number}" for number in range(1, 5)],
    "bd_hole_backfire": ["l_swerve1", "l_swerve2"],
}


class GrandPrix(GrandPrixMultiball):
    priority = 3002
    start_on = "grand_prix_qualifier_hit"
    scenes = (grand_prix, grand_prix_jackpot, grand_prix_super_jackpot, leader_bonus)
    arrives_with = ARRIVES_WITH
    color = PINK
    music = Music("favourite_game", after=2)

    # the locked balls first (grand_prix_locks), then the trough; started once the scene's up
    multiball = Multiball(
        balls=3,
        shoot_again=20,
        ball_locks=("bd_hole_grand", "bd_hole_prix"),
        will_start_with_mode=False,
    )
    holes = BallHold(tuple(AREAS))

    def cue(self, cue):         # both locks, then the Backfire hole
        cue.mode("green_flag")
        cue.player(grand_chain=FULL["grand"], prix_chain=FULL["prix"])
        for hole in ("grand", "prix", "backfire"):
            cue.switch(f"s_hole_{hole}", state="active")
            cue.wait(CUE_HOLDS_FOR)

    def mode_start(self):
        self.jackpots = 0     # balls held at once, the most so far
        self.laps = 0

        self.multiball.start()
        super().mode_start()
        self.play_sound("grand_prix_starting")
        for chase in (grand_chase, prix_chase, swerves):
            self.play_show(chase)

    def mode_stop(self):
        self.empty_holes()
        # here and not in the race, which may have ended first: GRAND and PRIX are earned again
        empty(self.player, "grand")
        empty(self.player, "prix")

    # --- the holes

    @on.event("ball_hold_grand_prix_held_ball")
    def ball_held(self, total_balls_held=0):
        self.show_held()
        if total_balls_held == len(AREAS):
            self.win()
            return

        if total_balls_held > self.jackpots:
            self.jackpot(total_balls_held)

        if total_balls_held >= self.machine.game.balls_in_play:
            self.empty_holes()
        else:
            self.delay("hurry_up", HURRY_UP, self.too_late)

    def jackpot(self, holes):
        """A hole more than ever, this multiball."""
        self.jackpots = holes
        self.score(JACKPOT * self.player.multiplier, "grand_prix_jackpot")
        self.post("grand_prix_jackpot", holes=holes)
        self.call_jackpot()

    def win(self):
        self.jackpots = 0
        self.score(SUPER_JACKPOT, "grand_prix_super_jackpot")
        self.player.is_grand_prix_super = 1
        self.post("grand_prix_super_jackpot")          # the multiplier steps up
        self.show_super_jackpot()
        self.empty_holes()

    def too_late(self):
        self.holes.release_one()                       # the last one in
        self.show_held()
        self.post("grand_prix_hole_lost")
        self.play_sound("grand_prix_position_lost")
        if self.holes.balls_held > 0:
            self.delay("hurry_up", HURRY_UP, self.too_late)

    @on.event("ball_drain")
    def drained(self, balls=0):
        if balls > 0:
            self.empty_holes()

    def empty_holes(self):
        self.cancel_delay("hurry_up")
        self.holes.release_all()
        self.show_held()

    def show_held(self):
        for hole, lights in AREAS.items():
            self.light(lights, "on" if self.holes.is_holding(hole) else None, priority=10)

    # --- laps

    @on.event("lap_complete")
    def lap(self):
        self.laps += 1
        value = min(LEADER_BONUS * self.laps, LEADER_BONUS_MOST)
        self.score(value, "grand_prix_leader_bonus")
        self.post("grand_prix_leader_bonus", laps=self.laps, value=value)
        self.play_sound("leader_bonus")

        self.publish(leader_bonus=value)
        self.show_scene(leader_bonus, priority=OVER, seconds=BONUS_SCENE_FOR)
