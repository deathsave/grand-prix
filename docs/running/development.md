Working on the game
===================

None of this needs the machine, only [uv](https://docs.astral.sh/uv/).

Play it
-------

```console
uv run vuk me
```

The [dashboard](https://vukery.com/tools/dashboard/) has the playfield to click, the display, and what's going on
inside. It never fires a coil. The keys are in `config/keyboard.yaml`:

| Key | |
|---|---|
| `s` | start a game |
| `l` | the shooter lane |
| `f`, `o`, `t` | fuel, lube and tires |
| `,` then `.` | the spinner, then the Grooveline lane: a lap |
| `[` and `]` | the pop bumpers |
| `m` | the multiball target |
| `z` and `/` | the flippers |
| `shift+g`, `shift+l`, `shift+p`, `shift+r` | start Grooveline, Lap of Luxury, Grand Prix or Red Line |
| `shift+b`, `shift+u` | start Backfire Pops, or a red flag |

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
