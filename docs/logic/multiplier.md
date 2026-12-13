Multiplier
==========

    Updated 12/12/26.

A player variable, `multiplier` (1, 2 or 5), run by the mode in `modes/multiplier/mode.py`. It
lasts 30 seconds, and each change starts them again. Leaving Green Flag puts it back to 1X.

What raises it
--------------

- **Two quick laps**, within 15 seconds of each other: 2X (`quick_lap` in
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

The multiplier inserts are lit by `modes/progress_lights/mode.py`.
