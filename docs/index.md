Grand Prix '86
==============

![Display](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/display.jpeg)

<span class="gh-only">[Read the documentation](https://grandprix.bhamdiy.com)</span>

Grand Prix '86 is Williams' 1976 electromechanical pinball machine
[Grand Prix](http://www.ipdb.org/machine.cgi?id=1072), converted to solid state and sent ten years into the
future by [Death Save Pinball Cult](https://github.com/deathsave).

It runs on [vukery](https://vukery.com).

<span class="gh-only">[**Learn how to play**](https://grandprix.bhamdiy.com/how-to-play/)</span>

Play it on your computer
------------------------

With [uv](https://docs.astral.sh/uv/) installed:

```console
git clone https://github.com/deathsave/grand-prix.git
cd grand-prix
uv run vuk me
```

That's a picture of the playfield to click, with the game's display beside it. `s` starts a game, `l` is the
shooter lane, and `f` fuels up.

What's here
-----------

| | |
|---|---|
| `modes/` | the rules, a folder for each mode |
| `config/` | the hardware, the displays and the sound settings |
| `assets/` | sounds, images, videos and fonts |
| `tests/` | the specs: `uv run vuk you` |
| `docs/` | this site |

The game came over from the [Mission Pinball Framework](https://missionpinball.org), which brought it back to life.
[MIGRATION.md](https://github.com/deathsave/grand-prix/blob/main/MIGRATION.md) lists what isn't here yet, like
credits and the score displays.
