Pure Evil Mode
==============

A random problem the player needs to deal with: `modes/pure_evil/mode.py`.

![Pure Evil Mode](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/pure-evil.jpeg)

![Pure Evil on the display](../images/screens/pure-evil.jpg)

Activation
----------

As each ball starts, the pit picks an `evil_number`: a lap between the player's count now and 10
times the ball (or 10 more laps, once past that). The lap that reaches it starts the mode, once a
ball, and never during Red Line.

Function
--------

- The drop target comes up. Its switch (`s_disqualifier`) is closed while it's down, so a second
  later the mode checks. Still down? It tries again, up to 3 times, a second apart.
- Every second costs 1% of the score, for up to 40 seconds.
- 666 wanders across the other three [score displays](../media/displays.md#the-score-displays).
- Only the siren plays, with the music turned down. A taunt comes 5 seconds in, then every 10.

Deactivation
------------

1. Hitting the drop target (`s_disqualifier`).
1. 40 seconds, or 10 (a quarter) if the target never came up: there's nothing to hit. The log says
   so ("The drop target didn't come up in 3 tries").
1. The ball ending.

Whichever it was, the target doesn't stay up: after the time runs out, `c_disqualifier_down` knocks it
down, and the ball ending does too. Both post `drop_target_down`, and the always-on `drop_target`
mode (`modes/drop_target/mode.py`) fires the coil, then looks at the switch a second later: still up,
it fires again, up to 3 times ("The drop target didn't go down in 3 tries" in the log). It runs
between balls, so the ball ending doesn't cut its tries short.
