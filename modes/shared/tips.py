"""The Pit Crew's tips: what a mode is and how to get to it, between games (`about`), and how to
beat it, held for while it's played (`playing`). A line fits LONGEST characters across the apron."""

from dataclasses import dataclass

from .theme import CYAN, GOLD, LIGHT_RED, LIME, ORANGE, PINK, RED, YELLOW

LONGEST = 64


@dataclass(frozen=True)
class Tip:
    title: str
    picture: str              # in assets/images, dimmed behind the words
    color: str                # the title's
    about: tuple[str, ...]    # up to 4 lines
    playing: tuple[str, ...] = ()   # up to 4, while it's played; none: `about`
    is_evil: bool = False
    modes: tuple[str, ...] = ()     # the ones it explains: it's their tip while they're played

    def held(self):
        """What it says while one of its modes is played."""
        return self.playing or self.about


TIPS = (
    Tip(
        "Get Under Green",
        "green-flag-background",
        LIME,
        (
            "Fill fuel, lube and tires at their targets in the pit, and the",
            "green flag drops: a new game needs only fuel. Faster: plunge",
            "into the Backfire Hole, a skill shot that fills all three",
            "Softs: laps pay double, but the Racing Gods come every 2nd lap",
        ),
        (
            "The flashing gauges are low: hit the Fuel, Lube & Tires targets",
            "to fill them, and the green flag drops once all three are full",
            "Tires target, then hold both flippers 1 second: hards or softs",
            "Ball 1? Get under green before the pit stop's clock runs out",
        ),
        modes=("pit",),
    ),
    Tip(
        "Lost out there?",
        "pit-background",
        CYAN,
        (
            "Hold the right flipper for 3 seconds while you play, and the",
            "Pit Crew tells you how to beat the mode you're in",
            "It works in every mode, so just ask!",
            "Let go of the flipper to get back to the race",
        ),
    ),
    Tip(
        "Back, fire, pops... alright?",
        "backfire",
        ORANGE,
        (
            "Something ran out under green? Skip the pit: you've got 15",
            "seconds to hit the Spinner, then get into the Backfire Hole",
            "Then work the pops: 1K, 2K, 3K, up to 10K a hit. 10 pops in 30",
            "seconds fills everything, steps up 2X and puts you back racing",
        ),
        (
            "Quick! Hit the Spinner, then get into the Backfire Hole before",
            "the 15 seconds run out, or it's back to the pit",
            "Then hit the pop bumpers 10 times in 30 seconds: each pays more,",
            "up to 10K, and the 10th puts you back under green",
        ),
        modes=("backfire", "backfire_hurry_up"),
    ),
    Tip(
        "Under Green",
        "green-flag-background",
        LIME,
        (
            "A lap: over the Spinner, around through the Grooveline lane and",
            "back over the Spinner. 25K a lap, more under 10 seconds. Laps",
            "light the multiballs, and every 3rd lap the Racing Gods decide",
            "your fate. Two laps in a row under 10 seconds light 2X",
        ),
        (
            "Loop it: Spinner, Grooveline lane, Spinner. Two laps in a row",
            "under 10 seconds light 2X, and 10 pop bumper hits count as a lap",
            "Laps light Grooveline on the left and Luxury on the right",
            "Left target 5x lights GRAND, right 4x PRIX: lock their holes",
        ),
        modes=("green_flag",),
    ),
    Tip(
        "The Racing Gods",
        "mystery-safety-car",           # a god, handing a driver a ball
        LIME,
        (
            "Every 3rd lap (2nd on softs), the Racing Gods decide your fate:",
            "mostly wear & tear, sometimes a blessing: a Safety Car, Sponsor",
            "Money, a Slipstream or a Heart of a Champion. Now and then a",
            "wreck and the red flag, and once in a hundred, plain bad luck!",
        ),
    ),
    Tip(
        "Grooveline Multiball",
        "grooveline",
        CYAN,
        (
            "Under green, every pass through the Grooveline lane lights one",
            "of the 10 inserts on the left, so a lap lights two. All 10 lit?",
            "Hit the multiball target for 2-ball Grooveline Multiball",
            "Its Jackpots grow 5K a shot; the 10th is a 250K Super Jackpot",
        ),
        (
            "Shoot what's blinking on the left: the Grooveline lane, the",
            "multiball target, and the Pot Hole or the target below it",
            "Each one is a Jackpot: 30K, then 5K more every time",
            "The 10th is the 250K Super Jackpot, and it steps up 2X",
        ),
        modes=("grooveline",),
    ),
    Tip(
        "Lap of Luxury",
        "luxury",
        YELLOW,
        (
            "Light the 10 Luxury inserts on the right: every lap, every 6",
            "Spinner or swerve hits (double at 2X), skill shots and Backfire",
            "Pops light one each, and they never reset. All 10 lit? Hit the",
            "multiball target for 2-ball Lap of Luxury, once a game",
        ),
        (
            "Collect the 6 blinking shots, in any order",
            "The first 5 are Jackpots, 75K each",
            "The last one is the 300K Super Jackpot",
            "The pop bumpers pay 500 a hit while it's on",
        ),
        modes=("luxury",),
    ),
    Tip(
        "Grand Prix Multiball",
        "grand-prix",
        PINK,
        (
            "Hit the left target 5 times to light GRAND, then lock a ball in",
            "the Pot Hole. Hit the right target 4 times to light PRIX, then",
            "lock one in the Oil Slick. Get into the Backfire Hole to start",
            "the race: 3-ball Grand Prix Multiball. Your locks carry over",
        ),
        (
            "Fill the Pot Hole, the Oil Slick and the Backfire Hole again:",
            "the 1st and 2nd are 100K Jackpots, all 3 the 500K Super Jackpot",
            "Each one restarts a 30 second timer: run out and you lose one",
            "Every lap is a Leader Bonus: 20K, and more each lap, up to 100K",
        ),
        modes=("grand_prix",),
    ),
    Tip(
        "Extra Ball & 2X",
        "extra-ball",
        GOLD,
        (
            "With PRIX lit under green, hit the right target 4 more times,",
            "staying out of the Oil Slick, then roll through the right inlane",
            "2X for 30 seconds: 2 laps in a row under 10 seconds, 5 swerves",
            "in a multiball, or a Slipstream. Super Jackpots step it up too",
        ),
    ),
    Tip(
        "Red Line",
        "red-line",
        RED,
        (
            "The wizard mode! Play Grooveline, Lap of Luxury and Grand Prix,",
            "then get into any hole: 3 balls, with a full minute of ball save",
            "Rev it up, shift in the Backfire Hole for 250K times your gear,",
            "and in 5th gear, take the Checkered Flag for 2,000,000",
        ),
        (
            "Every switch revs the tach in the backbox, and it drops back if",
            "you don't. All 10 lit? Shift in the Backfire Hole: 250K x gear",
            "In 5th gear, hit the Grooveline lane, the Pot Hole and the Oil",
            "Slick for the Checkered Flag: 2,000,000. Then it's back to 1st!",
        ),
        modes=("red_line",),
    ),
    Tip(
        "Pure Evil",
        "pure-evil",
        LIGHT_RED,
        (
            "It shows up on a lap picked at random, and every second it's out",
            "costs you 1% of your score, for up to 40 seconds",
            "Its drop target pops up: hit it to stop the bleeding,",
            "but your car pays for it with a level of fuel, lube or tires",
        ),
        (
            "Every second costs you 1% of your score, for up to 40 seconds!",
            "Hit the drop target to stop the bleeding,",
            "but your car pays for it with a level of fuel, lube or tires",
        ),
        is_evil=True,
        modes=("pure_evil",),
    ),
)

UNDER_RED = Tip(            # only while it's played: it's no mode to go for
    "Red Flag",
    "red-flag",
    RED,
    (),
    (
        "A wreck stopped the race! Shoot the Pot Hole, where GRAND is",
        "flashing, for a fresh green flag: 100,000, counting down fast",
        "Filling up won't restart the race, and neither will Backfire",
        "Drain, and your next ball starts in the pit",
    ),
    modes=("under_red",),
)


def tip_for(mode):
    """The tip that explains a mode, if it has one."""
    return next((tip for tip in (*TIPS, UNDER_RED) if mode in tip.modes), None)
