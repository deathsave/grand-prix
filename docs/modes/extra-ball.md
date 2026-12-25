Extra ball and saves
====================

Extra ball
----------

The bonus target doubles as an awareness bonus once "P R I X" is fully lit. It's
`modes/awareness/mode.py`.

![The extra ball, lit](../images/screens/extra-ball-lit.jpg)

![The extra ball, collected](../images/screens/extra-ball.jpg)

1. Under green, the **Advance Awareness Bonus** target (`s_target_bonus`) lights P-R-I-X.
1. With all four lit, each more hit puts a letter out.
1. Hit it 4 times without falling into the Oil Slick (`s_hole_prix`) beside it, and the extra ball
   is lit. The hole, or Grand Prix Multiball starting, lights all four letters again.
1. Roll through the right inlane (`s_inlane2`) to collect it. "Extra Ball!" blinks on gold for 3
   seconds, like a jackpot.

There's one a game.

Outlane save
------------

Completing GRAND lights the heart on the driver's chest (`modes/outlane_save/mode.py`), and so does the
Racing Gods' Heart of a Champion. While it's lit, a ball down an outlane kicks out another one right away, and
its drain doesn't count. It stays lit, across balls, until it's used.

A drain down the middle doesn't use it, and neither does an outlane while a ball save would give the
ball back anyway. Only the right outlane works on the machine for now: see
[Switches](../machine/switches.md#the-left-lanes).

Ball saves
----------

| When | How long |
|---|---|
| A ball starts | 10 seconds from the first thing it hits |
| Safety Car, from the Racing Gods | 15 seconds |
| Grooveline and Lap of Luxury | 10 seconds |
| Grand Prix | 20 seconds |
| Red Line | 60 seconds |
