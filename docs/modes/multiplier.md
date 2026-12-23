Multiplier
==========

A player variable, `multiplier` (1, 2 or 5), run by the mode in `modes/multiplier/mode.py`. It
lasts 30 seconds, and each change starts them again. Leaving Green Flag puts it back to 1X.

What raises it
--------------

- **Two good laps in a row**, each under 10 seconds: 2X (`good_lap` in
  `modes/green_flag/mode.py`).
- **5 swerves during a multiball:** 2X.
- **Slipstream**, from the Racing Gods: 2X, or 30 more seconds of what's already there.
- **A step up** (1X to 2X, 2X to 5X) for completing Backfire Pops and for each super jackpot: Lap of
  Luxury's, Grand Prix's and Red Line's Checkered Flag.

Grooveline's super jackpot steps it up too, then holds it: `is_grooveline_boosted` stops the 30
seconds, and leaving Green Flag doesn't reset it. It goes back to 1X as Grooveline ends.

What it multiplies
------------------

- The switches, laps and Backfire Pops.
- The regular jackpots, and not the super jackpots.
- Spins toward a Luxury insert: each counts that many times.
- At 2X, a lap counts twice, for the laps and for Grooveline.

Going up
--------

Each time it goes up (to 2X or 5X), whatever raised it:

- **The apron:** its picture (`multiplier-2x` or `multiplier-5x`, a race car with the X painted on)
  with `MULTIPLIER!` blinking across the top, for 3 seconds: the scenes `multiplier_2x` and
  `multiplier_5x`, overlays, so they go over whatever's there.
- **The inserts:** they climb to the one now lit, each with a chime, higher each time (two for
  2X, all three for 5X), then it flashes (`multiplier_climb`).
- **The callout:** `multiplier_2x` or `multiplier_5x`.

One that comes with a super jackpot waits for the super jackpot's own chimes and callout
(`super_jackpot_callout_stopped`), so the two don't play over each other. Already at 5X, a step
up changes nothing, and says nothing.

The multiplier inserts are lit by `modes/progress_lights/mode.py`; the climb plays over them.
