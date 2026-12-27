"""The docs keep up with the game: every mode is named on a page about how the game works."""

import re
from pathlib import Path

from vukery.testing import expect

ROOT = Path(__file__).parents[1]


def named_in_the_docs() -> str:
    pages = [*(ROOT / "docs" / "modes").rglob("*.md"), ROOT / "docs" / "how-to-play.md"]
    return "\n".join(page.read_text() for page in pages)


def describe_the_docs():
    def it_names_every_mode():
        text = named_in_the_docs()
        modes = sorted(path.parent.name for path in (ROOT / "modes").glob("*/mode.py"))
        missing = [mode for mode in modes if not re.search(rf"\b{mode}\b", text)]
        expect(missing).to_equal([])
