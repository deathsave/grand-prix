Working on the game
===================

None of this needs the machine, only [uv](https://docs.astral.sh/uv/).

Play it
-------

```console
uv run vuk me
```

The [dashboard](https://vukery.com/tools/dashboard/) has the playfield to click, the display, and what's going on
inside. It never fires a coil. [Its keys](../index.md#keys-in-vuk-me) are in `config/keyboard.yaml`.

Check it
--------

```console
uv run vuk you        # the specs
uv run ruff check
```

These docs
----------

```console
uv run mkdocs serve             # read them as you write
uv run mkdocs build --strict    # what the site is built with, into site/
```

A change to a rule changes its page in the same commit, and [How to play](../how-to-play.md) if a player would
notice. After changing a screen, [take its picture again](../media/displays.md#taking-the-pictures-again).
