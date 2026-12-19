Under Red (Red Flag) Mode
=========================

![The red flag](../images/screens/red-flag.jpg)

A multi-car wreck: `modes/under_red/mode.py`. The Racing Gods call it 5% of the time, though never
during a multiball.

- Green Flag stops, so the switches score like the pit (10).
- Filling up doesn't get you out, and neither does Backfire Pops, which can't start.
- The Pot Hole (`s_hole_grand`) does: Green Flag starts again, with its countdown.
- **The restart is a hurry-up**, since a red flag is rare: 100,000 on the slide, counting down to
  10,000 over 20 seconds (`WORTH`, `LEAST`, `LASTS`). The Pot Hole pays what's left
  (`red_flag_restart`, with a `compliment`). After that the value is gone from the slide, and the
  Pot Hole restarts the race for nothing.
- So does a drain. The next ball starts in the pit.

The pit inserts chase red toward the Pot Hole (`pit_chase`) and GRAND 1 and 2 alternate
(`grand_flash`, both in `modes/under_red/shows.py`), faster as the restart's worth drops: every
0.35 s, then 0.2 s from 7 seconds in, then 0.1 s from 14 (`FLASHES`), and back to 0.35 s once
it's run out. There's a wreck, then "Red flag!", and a reminder every 20 seconds.
