"""What every spec gets: the game, as `game`."""

from pathlib import Path

import pytest
from vukery.testing import GameRig

GAME = Path(__file__).parents[1]


@pytest.fixture
def game():
    rig = GameRig(GAME)
    yield rig
    rig.stop()
