Awareness Bonus (Extra Ball)
============================

    Updated 12/13/26.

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
