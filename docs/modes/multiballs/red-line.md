Red Line (Wizard) Mode
======================

`modes/red_line/mode.py`. Any hole starts it once Grooveline, Lap of Luxury and Grand Prix have all
been played, with none of them running. The multiball lamp blinks while it's ready. It has 3 balls,
with 60 seconds of ball save.

Leaving it puts Grooveline and Grand Prix back to not played, so those two earn another go. Lap of
Luxury stays played. Pure Evil stays out.

![Red Line](../../images/screens/red-line.jpg)

Shots
-----

1. **Rev up:** every switch lights one more of the 10 Rev Match lights, the tach. It loses one every
   10 seconds.
1. **The red line** (all 10): the tach stays full and blinks, "SHIFT!" shows and the drums play.
   Every other switch scores like the pit until the shift.
1. **Shift** in the Backfire Hole: a jackpot of 250,000 × the gear × the multiplier. Then it's the
   next gear, on the signal lights, and the tach is empty.
1. **5th gear:** the Grooveline lane, the Pot Hole and the Oil Slick, in any order, are the
   **Checkered Flag** (2,000,000). Then it's 1st gear again.

Each shift counts in `shift_count`.

At the red line its picture turns to the tach in the red, with SHIFT! over it, until it shifts.

![At the red line](../../images/screens/red-line-shift.jpg)

Sound
-----

No music: breathing, a heartbeat (in the shaker too) and the crowd, all looped (`red_line_heart`). The breathing gets a
little louder with each switch that lights the tach (or makes one of the final run's shots), and
settles down after the shift. Green Flag's own
switch sounds stay quiet while it runs.
