"""Each mode's cue gets there the way a player would: vuk me's mode list runs them."""

import pytest
from vukery.testing import expect

CUED = (
    "green_flag",
    "tire_change",
    "grooveline",
    "luxury",
    "grand_prix",
    "red_line",
    "backfire_hurry_up",
    "backfire",
    "under_red",
    "pure_evil",
    "pit_stop",
    "rev_match",
    "countdown",
    "wear_and_tear",
    "chain_targets",
    "race_sounds",
    "red_line_heart",
)


def describe_cues():
    @pytest.mark.parametrize("mode", CUED)
    def it_starts_the_mode(game, mode):
        game.cue(mode)
        expect(game.mode(mode)).to_be_running()
