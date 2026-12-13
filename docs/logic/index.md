Overview
========

Running the Game
----------------

- **Development:** `uv run vuk me` runs the game on this computer, with a picture of the playfield
  to click and the display beside it.
- **Production:** `VUK_ENV=production uv run vuk us` runs it on the machine, and `uv run vuk on`
  starts it with the machine.
- **Specs:** `uv run vuk you` runs all of them. Add a file (`tests/test_multiballs.py`) to run one.

**The tools below** (`bin/`) still write to the MPF version's folders (see `MIGRATION.md`).

Screenshots
-----------

The display's pictures in these docs are drawn by the game itself, 640 wide. After changing a screen,
take them again: `uv run python scripts/screenshots.py`, or with names for only some (`pit bonus`). It
needs `ffmpeg`.

Synthesis Call outs
-------------------

The synth call outs are made from text with `bin/voice-callout`. Every one
is listed in `./misc/voice-callouts.yaml` (the voice to use, then each file
name and what's said). It says each with macOS `say`, compresses and
bit-crushes it (an approximation of the "Tritik Krush" VST the originals were
made with), EQs and loudness matches it to the original call outs, then gives
it the same saturation, crush, de-esser, loudness normalization and limiter
as the rest of the voice audio.

- Rebuild all of them: `bin/voice-callout`
- Rebuild some (and hear them): `bin/voice-callout jackpot tilt1 --play`
- Add a new one (also added to `./config/common/sounds.yaml`):
  `bin/voice-callout add grand-prix-position-lost "Lost position!"`
- Try another voice: `bin/voice-callout jackpot --voice Ralph --play`

Then play it from a `sound_player` by its sound name (the file name with
underscores, e.g. `grand_prix_position_lost`). To change a call out (or the
voice for all of them), edit `./misc/voice-callouts.yaml` and re-run.

The rest of the voice audio (Steve, and the synth `bonus3` which has custom
audio mixed in) is lightly distorted, bit-crushed and de-essed by
`bin/voice-crush`, working from untouched copies in `./misc/voice-originals`
so it can be re-run with new settings (`bin/voice-crush --help`).

Both then normalize every call out to the same loudness (-15 LUFS, so none
jumps out over the others) and lightly limit the peaks (a -1 dBFS ceiling,
5ms attack, 50ms release). Change them with `bin/voice-crush --lufs` and
`--ceiling`; `bin/voice-callout` uses `bin/voice-crush`'s defaults, so change
those to keep the two the same.

Reverb
------

MPF can't add reverb as sounds play, so `bin/reverb` makes reverbed copies of
the sounds listed in `./misc/reverb.yaml` (a synthetic room, each with how
heavy it is). Several sources can be joined into one (matched in loudness and
crossfaded). Looped sounds also crossfade their end into their start and wrap
the reverb tail around onto it, so they're seamless and never tail off. Loops are
written as `.wav`: ffmpeg's vorbis encoder smears the first and last few
samples of a file, which clicks at the seam.
Sources only used
reverbed are kept in `./misc/sound-originals` (MPF loads everything under
`sounds/`). Re-run `bin/reverb` after changing that file.

Red Line uses them: its breathing (`red_line_breathing`, very heavy reverb), a
heartbeat (`red_line_heartbeat`, synthesized by `bin/heartbeat`: slowed down, 42 bpm with tight lub-dub pairs, medium
reverb)
with the crowd (`red_line_at_the_track`: Green Flag's 4 `at_the_track` sounds
as one 76s loop, heavy reverb), both looped, in place of Green Flag's dry crowd,
and no music (`./modes/red_line/config/track_player.yaml` silences the music
track and brings it back after).

Attract Light Show
------------------

It's Python now, worked out as the machine starts: see [Between Games](modes/between-games.md).

Flowchart
---------

This is a rough idea of how things work together.

```mermaid
graph TD
  ATTRACT[/"Attract Mode"/] == press start ==> PIT[/"PIT Mode"/]
  PIT == fuel up ==> GREEN_FLAG[/"Green Flag Mode"/]
  GREEN_FLAG == make 3 laps ==> RANDOM1{"Random<br>Event"}
  GREEN_FLAG ==> IS_LAP_EVIL{"Is Lap<br>the root of<br>all Evil?"}
  GREEN_FLAG == 10 laps,<br>multiball target ==> GL_MODE[/"Grooveline Mode"/]
  GREEN_FLAG == 100 spins,<br>multiball target ==> LUX_MODE[/"Lap of Luxury Mode"/]
  GREEN_FLAG == grand prix sequence ==> GP_MODE[/"Grand Prix Mode"/]
  RANDOM1 == fuel ==>
    IS_NEED_PIT{"Fuel, Lube or Tires need attention?"}
  RANDOM1 == tires ==> IS_NEED_PIT
  RANDOM1 == lube ==> IS_NEED_PIT
  RANDOM1 == bad luck ==> BALL_DRAINS((("Ball Drains")))
  IS_NEED_PIT == yes ==> IS_BACKFIRE_QUALIFIED{"Backfire Qualified?"}
  IS_BACKFIRE_QUALIFIED == yes ==> BACKFIRE_MODE[/"Backfire<br>Mode"/]
  IS_BACKFIRE_QUALIFIED == no ==> PIT
  IS_LAP_EVIL == yes ==> PURE_EVIL[/"Pure Evil<br>Shows its Face"/]
  IS_LAP_EVIL == no ==> GREEN_FLAG
  PURE_EVIL == makes driver unhappy ==> IS_DISQUALIFIER_HIT{"Disqualifier Hit?"}
  IS_DISQUALIFIER_HIT{"Disqualifier Hit?"} == yes ==> GREEN_FLAG
  IS_DISQUALIFIER_HIT{"Disqualifier Hit?"} == no ==> PURE_EVIL
  BACKFIRE_MODE ==> IS_BACKFIRE_COMPLETED{"Backfire Completed?"}
  IS_BACKFIRE_COMPLETED == yes ==> GREEN_FLAG
  IS_BACKFIRE_COMPLETED == no ==> PIT
  IS_NEED_PIT == no ==> GREEN_FLAG
  GL_MODE ==> GL_MULTI("Grooveline Multiball")
  LUX_MODE ==> LUX_MULTI("Lap of Luxury Multiball")
  GP_MODE ==> GP_MULTI("Grand Prix Multiball")
  GL_MULTI ==>
      IS_RF_MODE_READY{"Red Line Mode Ready?"}
  LUX_MULTI ==> IS_RF_MODE_READY
  GP_MULTI ==> IS_RF_MODE_READY
  IS_RF_MODE_READY == yes ==> RF_MODE[/"Red Line<br>(Wizard) Mode"/]
  IS_RF_MODE_READY == no ==> GREEN_FLAG
  RF_MODE ==> RF_MULTI("Red Line Multiball")
```
