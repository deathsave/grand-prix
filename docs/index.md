Grand Prix '86
==============

<img src="https://github.com/deathsave/grand-prix/raw/main/misc/vuk-me.gif" alt="Output from vuk me" width="100%">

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

![vuk me mid-race: the modes, switches, backbox, apron display and playfield, with balls on it](https://github.com/deathsave/grand-prix/raw/main/docs/images/vuk-me.webp)

That's the playfield, with balls to flip and switches to click, and the game's backbox and display
beside it. `s` starts a game, `l` is the shooter lane, and `f` fuels up.

Keys in `vuk me`
----------------

From `config/keyboard.yaml`. Where both games have the switch, the key is the same as in
[COMBAT](https://github.com/deathsave/combat).

| Key | |
|---|---|
| `s` | start a game |
| `c` | drop a quarter in |
| `l` | the shooter lane |
| `z` and `/` | the flippers |
| `1`, `2`, `3` | a ball in the trough (each press flips it) |
| `4` | the trough jam |
| `x` | tilt |
| `,` then `.` then `,` | the spinner, the Grooveline lane and the spinner: a lap |
| `[` and `]` | the pop bumpers |
| `'` and `;` | the slingshots |
| `f`, `o` and `t` | fuel, lube and tires |
| `v` | the swerve |
| `m` | the multiball target |
| `shift+g`, `shift+l`, `shift+p`, `shift+r` | start Grooveline, Lap of Luxury, Grand Prix or Red Line |
| `shift+b` | start Backfire Pops |
| `shift+u` | a red flag |
| `shift+d` | Pure Evil leaves |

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
[MIGRATION.md](https://github.com/deathsave/grand-prix/blob/main/MIGRATION.md) lists what isn't here yet.
