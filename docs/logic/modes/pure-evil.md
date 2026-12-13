Pure Evil Mode
==============

    Updated 12/12/26.

A random problem the player needs to deal with: `modes/pure_evil/mode.py`.

![Pure Evil Mode](https://github.com/deathsave/grand-prix/raw/main/misc/images/art/pure-evil.jpeg)

Activation
----------

As each ball starts, the pit picks an `evil_number`: a lap between the player's count now and 10
times the ball (or 10 more laps, once past that). The lap that reaches it starts the mode, once a
ball, and never during Red Line.

Function
--------

- The drop target comes up.
- Every second costs 1% of the score, for up to 40 seconds.
- Only the siren plays, with the music turned down. A taunt comes 5 seconds in, then every 10.

Deactivation
------------

1. Hitting the drop target (`s_disqualifier`).
1. 40 seconds.
1. The ball ending.
