"""The Pit Crew's tips. A line fits about 48 characters on the apron."""

from dataclasses import dataclass

from .theme import CYAN, GOLD, LIGHT_RED, LIME, ORANGE, PINK, RED, YELLOW


@dataclass(frozen=True)
class Tip:
    title: str
    picture: str              # in assets/images, dimmed behind the words
    color: str                # the title's
    lines: tuple[str, ...]    # up to 4. {replay_score} and {replay_award} are filled in
    is_evil: bool = False
    modes: tuple[str, ...] = ()     # the ones it explains: it's their tip while they're played


TIPS = (
    Tip(
        "Get Under Green",
        "green-flag-background",
        LIME,
        (
            "Plunge into the Backfire Hole, or fill fuel,",
            "lube & tires in the pit to go under green",
            "Tires target + hold both flippers: Softs pay",
            "2X laps, but the Racing Gods come every 2nd",
        ),
        modes=("pit",),
    ),
    Tip(
        "Lost out there?",
        "pit-background",
        CYAN,
        (
            "Hold the right flipper for 3 seconds in play",
            "and the Pit Crew shows you what to do",
            "It works in every mode, so just ask!",
            "Let go to get back to the race",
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
        modes=("backfire", "backfire_hurry_up"),
    ),
    Tip(
        "Under Green",
        "green-flag-background",
        LIME,
        (
            "A lap: Spinner, Grooveline lane, Spinner",
            "Lane & laps light Grooveline, spins Luxury:",
            "then the multiball target. GRAND & PRIX lock",
            "Racing Gods every 3rd lap. Wreck? Pot Hole 100K",
        ),
        modes=("green_flag",),
    ),
    Tip(
        "The Racing Gods",
        "green-flag-background",
        LIME,
        (
            "Every 3 laps, the Racing Gods decide your",
            "fate: wear & tear, a wreck, or a blessing",
            "(a safety car, sponsor money, a slipstream",
            "or a heart of a champion)... or plain bad luck!",
        ),
    ),
    Tip(
        "Grooveline Multiball",
        "grooveline",
        CYAN,
        (
            "Under green, the Grooveline lane and laps",
            "light its 10 inserts. Then hit the target!",
            "Blinking shots relight them from the bottom:",
            "growing Jackpots, then Super Jackpot + 2X",
        ),
        modes=("grooveline",),
    ),
    Tip(
        "Lap of Luxury",
        "luxury",
        YELLOW,
        (
            "Light Luxury with laps, every 6 spins or",
            "swerves (anywhere, 2X counts double), skill",
            "shots & Backfire Pops. It never resets!",
            "Light all 10, then hit the multiball target",
        ),
        modes=("luxury",),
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
        modes=("grand_prix",),
    ),
    Tip(
        "Extra Ball & 2X",
        "extra-ball",
        GOLD,
        (
            "PRIX lit? Hit the bonus target 4 more times",
            "(skip the Prix Hole), collect at right inlane",
            "Swerve 5x in multiball or 2 laps under 10s in",
            "a row: 2X scoring and bonus for 30 seconds",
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
        modes=("red_line",),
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
        modes=("pure_evil",),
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

UNDER_RED = Tip(
    "Red Flag",
    "red-flag",
    RED,
    (
        "A wreck stopped the race!",
        "Shoot the Pot Hole, where GRAND is flashing,",
        "for a fresh green flag: 100,000, going fast!",
        "Drain, and the next ball starts in the pit",
    ),
    modes=("under_red",),
)


def tip_for(mode):
    """The tip that explains a mode, if it has one."""
    return next((tip for tip in (*TIPS, UNDER_RED) if mode in tip.modes), None)
