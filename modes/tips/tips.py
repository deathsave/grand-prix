"""The Pit Crew's tips. A line fits about 48 characters on the apron."""

from dataclasses import dataclass

from ..pit.theme import CYAN, GOLD, LIGHT_RED, LIME, ORANGE, PINK, RED, YELLOW


@dataclass(frozen=True)
class Tip:
    title: str
    picture: str              # in assets/images, dimmed behind the words
    color: str                # the title's
    lines: tuple[str, ...]    # up to 4. {replay_score} and {replay_award} are filled in
    is_evil: bool = False


TIPS = (
    Tip(
        "Get Under Green",
        "green-flag-background",
        LIME,
        (
            "1. Skill shot: plunge into the Backfire Hole",
            "2. Fill up fuel, lube & tires in the pit",
            "3. Backfire: hit the Spinner, then the",
            "    Backfire Hole, then 10 pop bumpers",
        ),
    ),
    Tip(
        "Back... Fire... Pops! Alright?",
        "backfire",
        ORANGE,
        (
            "Leaving Green Flag? Quick! Hit the Spinner,",
            "then get into the Backfire Hole",
            "Pops score 1K, 2K, 3K... up to 10K",
            "10 pops and you're back under green",
        ),
    ),
    Tip(
        "The Racing Gods",
        "green-flag-background",
        LIME,
        (
            "Every 3 laps, the Racing Gods decide your",
            "fate: wear & tear, a wreck, or a blessing",
            "(a safety car, sponsor money, a slipstream",
            "or a lucky charm)... or plain bad luck!",
        ),
    ),
    Tip(
        "Grooveline Multiball",
        "grooveline",
        CYAN,
        (
            "Laps under green light the 10 Grooveline",
            "inserts. Then hit the multiball target!",
            "Blinking shots relight them from the bottom:",
            "growing Jackpots, then Super Jackpot + 2X",
        ),
    ),
    Tip(
        "Lap of Luxury",
        "luxury",
        YELLOW,
        (
            "Light Luxury inserts under green with laps,",
            "8 spins/swerves (2X counts double), skill",
            "shots & Backfire Pops. It never resets!",
            "Light all 10, then hit the multiball target",
        ),
    ),
    Tip(
        "Grand Prix Multiball",
        "grand-prix",
        PINK,
        (
            "1. Left target 5x for GRAND, lock Grand Hole",
            "2. Right target 4x for PRIX, lock Prix Hole",
            "3. Shoot the Backfire Hole to start the race",
            "4. Fill all 3 holes again for the Super Jackpot",
        ),
    ),
    Tip(
        "Extra Ball & 2X",
        "extra-ball",
        GOLD,
        (
            "PRIX lit? Hit the bonus target 4 more times",
            "(skip the Prix Hole), collect at right inlane",
            "Swerve 5x in multiball or chain 2 laps in",
            "15s for 2X scoring and bonus for 30 seconds",
        ),
    ),
    Tip(
        "Red Line",
        "red-line",
        RED,
        (
            "Play all 3 multiballs, then enter any hole",
            "Every switch revs the tach. At the red line,",
            "shift in the Backfire Hole for a Jackpot!",
            "5th gear: Grooveline, Grand & Prix to win",
        ),
    ),
    Tip(
        "Pure Evil",
        "pure-evil",
        LIGHT_RED,
        (
            "Every second costs you points",
            "Hit the drop target to stop the bleeding",
        ),
        is_evil=True,
    ),
    Tip(
        "Replay",
        "splash",
        CYAN,
        (
            "Beat {replay_score} for {replay_award}!",
            "Once a game for every driver",
            "Beat it and the next is 1.5x your score",
            "50 games without one and it's halved",
        ),
    ),
)
