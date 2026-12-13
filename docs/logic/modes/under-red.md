Under Red (Red Flag) Mode
=========================

    Updated 12/13/26.

![The red flag](../../images/screens/red-flag.jpg)

A multi-car wreck: `modes/under_red/mode.py`. The Racing Gods call it 5% of the time, though never
during a multiball.

- Green Flag stops, so the switches score like the pit (10).
- Filling up doesn't get you out, and neither does Backfire Pops, which can't start.
- The Pot Hole (`s_hole_grand`) does: Green Flag starts again, with its countdown.
- So does a drain. The next ball starts in the pit.

The pit inserts chase red toward the Pot Hole (`pit_chase`) and GRAND 1 and 2 alternate
(`grand_flash`, both in `modes/under_red/shows.py`). There's a wreck, then "Red flag!", and a reminder every 20 seconds.
