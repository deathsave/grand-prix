Pure Evil Mode
==============

A random problem the player needs to deal with: `modes/pure_evil/mode.py`.

![Pure Evil Mode](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/pure-evil.jpeg)

![Pure Evil on the display](../images/screens/pure-evil.jpg)

Activation
----------

As each ball starts, `evil_lap` picks an `evil_number`: a lap between the player's count now and 10
times the ball (or 10 more laps, once past that). The lap that reaches it starts the mode, once a
ball, and never during Red Line.

Function
--------

- The drop target comes up. Its switch (`s_disqualifier`) is active while it's down, so a second
  later the mode checks. Still down? It tries again, up to 3 times, a second apart.
- Every second costs 1% of the score, for up to 40 seconds.
- 666 wanders across the other three [score displays](../media/displays.md#the-score-displays).
- Only the siren plays, with the music turned down. A taunt comes 5 seconds in, then every 10.

Deactivation
------------

1. Hitting the drop target (`s_disqualifier`). It posts `pure_evil_beaten`, and
   [wear and tear](green-flag.md) takes a level of fuel, lube or tires for it.
1. 40 seconds, or 10 (a quarter) if the target never came up: there's nothing to hit. The log says
   so ("Still down after 3 reset attempt(s)").
1. The ball ending.

The target is a self-dropping vukery drop target, `disqualifier` in `config/playfield.yaml`: it
comes up as Pure Evil enters (`c_disqualifier_up`), and goes down as it leaves and as the ball ends
(`c_disqualifier_down`). Each time, the switch is read a second later, and a coil
that didn't work fires again, up to 3 times ("Still up after 3 knockdown attempt(s)" in the log).
The tries go on between balls.
